// Member 5 (Luqman): fills the analytics page for the super admin.

const ROLE_NAMES = {
  ADMIN: "Super admin (Discipline)",
  FOCAL: "Focal person (Scholarship)",
  GENERAL: "General admin (General)",
  EXAM: "Exam admin (Exam)"
};

// show a message at the top of the page
function showMessage(msg, isError = false) {
  const el = document.getElementById("global-message");
  el.textContent = msg;
  el.className = isError ? "message error" : "message";
}

// make text safe to put inside HTML
function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, ch => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[ch]);
}

// turn a number of hours into easy text: "45 minutes", "5.2 hours" or "3.1 days"
function formatTime(hours) {
  if (hours === null) {
    return "None resolved yet";
  }
  if (hours < 1 / 60) {
    return "Under 1 minute";
  }
  if (hours < 1) {
    return Math.round(hours * 60) + " minutes";
  }
  if (hours < 24) {
    return hours.toFixed(1) + " hours";
  }
  return (hours / 24).toFixed(1) + " days";
}

// one small box with a big number, for example "Pending 4"
function statBox(label, value) {
  return `<div class="stat-box"><p class="meta">${label}</p><p class="stat-number">${value}</p></div>`;
}

// the boxes at the top: totals and the average time to resolve
function renderStatusBoxes(data) {
  document.getElementById("status-boxes").innerHTML =
    statBox("Total", data.total) +
    statBox("Pending", data.by_status.PENDING) +
    statBox("In Review", data.by_status.IN_REVIEW) +
    statBox("Resolved", data.by_status.RESOLVED) +
    statBox("Rejected", data.by_status.REJECTED) +
    statBox("Average time to resolve", formatTime(data.average_hours));
}

// one row for each category
function renderCategoryTable(categories) {
  const rows = categories.map(c => `<tr>
    <td>${escapeHtml(c.name)}</td>
    <td>${c.total}</td>
    <td>${c.resolved}</td>
    <td>${formatTime(c.average_hours)}</td>
  </tr>`).join("");
  document.getElementById("category-table").innerHTML = `
    <table class="data-table">
      <tr><th>Category</th><th>Complaints</th><th>Resolved</th><th>Average time to resolve</th></tr>
      ${rows}
    </table>`;
}

// one row for each person who handles complaints
function renderStaffTable(staff) {
  const rows = staff.map(p => `<tr>
    <td>${escapeHtml(p.name)}${p.is_active ? "" : " (suspended)"}</td>
    <td>${ROLE_NAMES[p.role] || escapeHtml(p.role)}</td>
    <td>${p.taken_now}</td>
    <td>${p.resolved}</td>
    <td>${p.rejected}</td>
    <td>${formatTime(p.average_hours)}</td>
  </tr>`).join("");
  document.getElementById("staff-table").innerHTML = `
    <table class="data-table">
      <tr><th>Name</th><th>Role</th><th>Working on now</th><th>Resolved</th><th>Rejected</th><th>Average time to resolve</th></tr>
      ${rows || '<tr><td colspan="6">Nobody yet</td></tr>'}
    </table>`;
}

// only the signed-in super admin may use this page
async function startPage() {
  try {
    const user = await api.get("/auth/me");
    if (user.role !== "ADMIN") {
      showMessage("Only the super admin can see analytics.", true);
      return;
    }
    const data = await api.get("/analytics");
    document.getElementById("admin-view").hidden = false;
    renderStatusBoxes(data);
    renderCategoryTable(data.by_category);
    renderStaffTable(data.staff_work);
  } catch (err) {
    showMessage(err.message + " Open 'Change password' and sign in as the super admin.", true);
  }
}

document.addEventListener("DOMContentLoaded", startPage);
