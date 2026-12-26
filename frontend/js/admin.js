// This file runs the super admin page: the side menu, and the Overview numbers.
// my-complaints.js is loaded before it: it checks that the person is the super admin,
// shows the Discipline complaints, and gives us showMessage(), escapeHtml() and STATUS_NAMES.

const ROLE_NAMES = {
  ADMIN: "Super admin (Discipline)",
  FOCAL: "Focal person (Scholarship)",
  GENERAL: "General admin (General)",
  EXAM: "Exam admin (Exam)"
};

// the icon and the colour of each status
const STATUS_ICONS = { PENDING: "icon-clock", IN_REVIEW: "icon-search", RESOLVED: "icon-tick", REJECTED: "icon-cross" };
const STATUS_COLOURS = { PENDING: "#e0a030", IN_REVIEW: "#1f4fa3", RESOLVED: "#2e8b57", REJECTED: "#d0432f" };

// the address decides what is open: admin.html#discipline shows the complaints,
// anything else shows the overview
function showSection() {
  const isDiscipline = window.location.hash === "#discipline";
  document.getElementById("overview-section").hidden = isDiscipline;
  document.getElementById("discipline-section").hidden = !isDiscipline;
  document.getElementById("overview-tab").classList.toggle("active", !isDiscipline);
  document.getElementById("discipline-tab").classList.toggle("active", isDiscipline);
  document.getElementById("page-name").textContent = isDiscipline ? "Discipline complaints" : "Overview";
  // on a phone the open menu closes after a choice
  if (window.innerWidth <= 900) {
    document.body.classList.remove("menu-changed");
  }
  window.scrollTo(0, 0);
}

// "Good morning", "Good afternoon" or "Good evening", with today's date
function showGreeting() {
  const now = new Date();
  let text = "Good evening";
  if (now.getHours() < 12) {
    text = "Good morning";
  } else if (now.getHours() < 17) {
    text = "Good afternoon";
  }
  document.getElementById("greeting").textContent = text + ",";
  document.getElementById("today").textContent =
    now.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long" });
}

// 6 of 18 is 33. When there are no complaints it is 0
function percent(number, total) {
  return total === 0 ? 0 : Math.round(number * 100 / total);
}

// one number card for each status, for all categories together
function renderNumberCards(data) {
  document.getElementById("total-line").textContent = `All complaints: ${data.total}`;
  document.getElementById("status-counts").innerHTML = Object.keys(STATUS_NAMES).map(status => `
    <div class="admin-card ${status}">
      <svg><use href="#${STATUS_ICONS[status]}"/></svg>
      <span><strong>${data.by_status[status]}</strong>${STATUS_NAMES[status]}</span>
    </div>`).join("");
}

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

// the circle: every status gets a slice as big as its share
function renderCircle(data) {
  const slices = [];
  let start = 0;
  Object.keys(STATUS_NAMES).forEach(status => {
    const end = start + (data.total === 0 ? 0 : data.by_status[status] * 100 / data.total);
    slices.push(`${STATUS_COLOURS[status]} ${start}% ${end}%`);
    start = end;
  });
  const background = data.total === 0 ? "#dae4f2" : `conic-gradient(${slices.join(", ")})`;
  const list = Object.keys(STATUS_NAMES).map(status =>
    `<li class="${status}">${STATUS_NAMES[status]} <strong>${percent(data.by_status[status], data.total)}%</strong></li>`
  ).join("");
  document.getElementById("status-circle").innerHTML = `
    <div class="admin-circle" style="background:${background}">
      <div><strong>${percent(data.by_status.RESOLVED, data.total)}%</strong>resolved</div>
    </div>
    <ul>${list}</ul>`;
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
    renderNumberCards(data);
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
  // laptop: the button hides the menu. Phone: the button shows it. style.css does the rest
  document.getElementById("menu-button").addEventListener("click", () => {
    document.body.classList.toggle("menu-changed");
  });
  window.addEventListener("hashchange", showSection);
  showSection();
  showGreeting();
  loadDashboard();
  setInterval(reloadIfVisible, 5000);
  document.addEventListener("visibilitychange", reloadIfVisible);
});
