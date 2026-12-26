// The parts of the Overview that the super admin (admin.html) and the sub admins (my-complaints.html) share:
// the greeting, the four number cards and the circle.
// my-complaints.js is loaded before it and gives us STATUS_NAMES.

// the icon and the colour of each status
const STATUS_ICONS = { PENDING: "icon-clock", IN_REVIEW: "icon-search", RESOLVED: "icon-tick", REJECTED: "icon-cross" };
const STATUS_COLOURS = { PENDING: "#e0a030", IN_REVIEW: "#1f4fa3", RESOLVED: "#2e8b57", REJECTED: "#d0432f" };

// the address decides what is open: admin.html#discipline shows the complaints, anything else
// shows the overview. "name" is the word after the #, "title" is written in the top bar
function showSection(name, title) {
  const isList = window.location.hash === "#" + name;
  document.getElementById("overview-section").hidden = isList;
  document.getElementById(name + "-section").hidden = !isList;
  document.getElementById("overview-tab").classList.toggle("active", !isList);
  document.getElementById(name + "-tab").classList.toggle("active", isList);
  document.getElementById("page-name").textContent = isList ? title : "Overview";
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

// one number card for each status. The label is the words before the total
function renderNumberCards(data, label) {
  document.getElementById("total-line").textContent = `${label}: ${data.total}`;
  document.getElementById("status-counts").innerHTML = Object.keys(STATUS_NAMES).map(status => `
    <div class="admin-card ${status}">
      <svg><use href="#${STATUS_ICONS[status]}"/></svg>
      <span><strong>${data.by_status[status]}</strong>${STATUS_NAMES[status]}</span>
    </div>`).join("");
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
