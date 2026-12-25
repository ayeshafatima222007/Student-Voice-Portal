// This file fills the two tables at the top of admin.html.
// my-complaints.js is loaded before it: it checks that the person is the super admin,
// shows the Discipline complaints, and gives us showMessage() and escapeHtml().

const ROLE_NAMES = {
  ADMIN: "Super admin (Discipline)",
  FOCAL: "Focal person (Scholarship)",
  GENERAL: "General admin (General)",
  EXAM: "Exam admin (Exam)"
};

// one table row with the four status counts and the total
function countRow(name, counts, total, className = "") {
  return `<tr class="${className}">
    <td>${escapeHtml(name)}</td>
    <td>${counts.PENDING}</td>
    <td>${counts.IN_REVIEW}</td>
    <td>${counts.RESOLVED}</td>
    <td>${counts.REJECTED}</td>
    <td>${total}</td>
  </tr>`;
}

// complaints by category and status
function renderCounts(data) {
  const rows = data.by_category.map(item => countRow(item.name, item.counts, item.total)).join("");
  document.getElementById("complaint-counts").innerHTML = `
    <table class="data-table">
      <tr><th>Category</th><th>Pending</th><th>In Review</th><th>Resolved</th><th>Rejected</th><th>Total</th></tr>
      ${rows}
      ${countRow("All complaints", data.by_status, data.total, "total-row")}
    </table>`;
}

// every role with the people who hold it
function renderRoleHolders(people) {
  const rows = Object.keys(ROLE_NAMES).map(role => {
    const names = people
      .filter(person => person.role === role)
      .map(person => escapeHtml(person.name) + (person.is_active ? "" : " (suspended)"));
    return `<tr><td>${ROLE_NAMES[role]}</td><td>${names.join(", ") || "Nobody yet"}</td></tr>`;
  }).join("");
  document.getElementById("role-holders").innerHTML = `
    <table class="data-table">
      <tr><th>Role</th><th>People</th></tr>
      ${rows}
    </table>`;
}

// get the numbers from the API
async function loadDashboard() {
  try {
    const data = await api.get("/dashboard");
    renderCounts(data);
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
  loadDashboard();
  setInterval(reloadIfVisible, 5000);
  document.addEventListener("visibilitychange", reloadIfVisible);
});
