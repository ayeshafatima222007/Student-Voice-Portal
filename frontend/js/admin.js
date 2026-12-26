// This file runs the super admin page: Overview or Discipline complaints, and the Overview numbers.
// overview.js draws the greeting, the number cards and the circle.
// admin-menu.js draws the side menu.
// my-complaints.js is loaded before it: it checks that the person is the super admin,
// shows the Discipline complaints, and gives us showMessage(), escapeHtml() and STATUS_NAMES.

const ROLE_NAMES = {
  ADMIN: "Super admin (Discipline)",
  FOCAL: "Focal person (Scholarship)",
  GENERAL: "General admin (General)",
  EXAM: "Exam admin (Exam)"
};

// one table row: the name with a bar, the four status counts and the total
function countRow(name, counts, total, allTotal) {
  return `<tr>
    <td>${escapeHtml(name)}<div class="admin-line"><div style="width:${percent(total, allTotal)}%"></div></div></td>
    <td>${counts.PENDING}</td>
    <td>${counts.IN_REVIEW}</td>
    <td>${counts.RESOLVED}</td>
    <td>${counts.REJECTED}</td>
    <td><strong>${total}</strong></td>
  </tr>`;
}

// complaints by category and status
function renderCounts(data) {
  const rows = data.by_category.map(item => countRow(item.name, item.counts, item.total, data.total)).join("");
  document.getElementById("complaint-counts").innerHTML = `
    <table class="data-table">
      <tr><th>Category</th><th>Pending</th><th>In Review</th><th>Resolved</th><th>Rejected</th><th>Total</th></tr>
      ${rows}
    </table>`;
}

// every role with the people who hold it
function renderRoleHolders(people) {
  document.getElementById("role-holders").innerHTML = Object.keys(ROLE_NAMES).map(role => {
    const names = people
      .filter(person => person.role === role)
      .map(person => escapeHtml(person.name) + (person.is_active ? "" : " (suspended)"));
    return `<p><span>${ROLE_NAMES[role]}</span>${names.join(", ") || "Nobody yet"}</p>`;
  }).join("");
}

// get the numbers from the API
async function loadDashboard() {
  try {
    const data = await api.get("/dashboard");
    renderNumberCards(data, "All complaints");
    renderCounts(data);
    renderCircle(data);
    renderRoleHolders(data.role_holders);
  } catch (err) {
    showMessage(err.message, true);
  }
}

// load again every 5 seconds, so the counts change after Take, Resolve or Reject,
// but only while the tab is open in front of the person
function reloadIfVisible() {
  if (document.visibilityState === "visible") {
    loadDashboard();
  }
}

document.addEventListener("DOMContentLoaded", () => {
  // signed out: my-complaints.js sends the person to the sign-in page, so we ask for nothing
  if (!localStorage.getItem("token")) {
    return;
  }
  window.addEventListener("hashchange", () => showSection("discipline", "Discipline complaints"));
  showSection("discipline", "Discipline complaints");
  showGreeting();
  loadDashboard();
  setInterval(reloadIfVisible, 5000);
  document.addEventListener("visibilitychange", reloadIfVisible);
});
