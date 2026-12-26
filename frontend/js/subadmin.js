// This file runs the Overview of the sub admins (focal person, general admin, exam admin).
// my-complaints.js is loaded before it: it checks who is signed in and loads the complaints.
// admin-menu.js draws the side menu, and overview.js draws the greeting, the number cards and the circle.

// how many complaints each box of the overview shows
const OVERVIEW_LINES = 5;

// my-complaints.js calls this when it knows which sub admin is signed in
function startSubAdminPage() {
  const title = SUB_ADMIN_CATEGORIES[me.role] + " complaints";
  document.getElementById("list-title").textContent = title;
  drawAdminMenu(me.role);
  showGreeting();
  showSection("complaints", title);
  window.addEventListener("hashchange", () => {
    showSection("complaints", title);
    renderOverview();
  });
  // look for new complaints every 5 seconds
  setInterval(reloadOverview, 5000);
}

// one line of a box: the reference ID, the start of the text and the date
function overviewLine(item) {
  return `<button type="button" class="overview-line" onclick="openComplaint(${item.id})">
    <strong>${escapeHtml(item.ref_id)}</strong>
    <span>${escapeHtml(item.description)}</span>
    <small>${escapeHtml(new Date(item.created_at).toLocaleDateString("en-GB"))}</small>
  </button>`;
}

// fill one box with the oldest complaints first, because they have waited the longest
function renderBox(boxId, items, emptyText) {
  const oldestFirst = [...items].sort((a, b) => a.id - b.id);
  const more = items.length > OVERVIEW_LINES
    ? `<p class="meta">Showing the oldest ${OVERVIEW_LINES} of ${items.length}.</p>` : "";
  document.getElementById(boxId).innerHTML =
    (oldestFirst.slice(0, OVERVIEW_LINES).map(overviewLine).join("") || `<p class="meta">${emptyText}</p>`) + more;
}

// count the loaded complaints and draw the whole overview
function renderOverview() {
  const data = { total: complaints.length, by_status: {} };
  Object.keys(STATUS_NAMES).forEach(status => {
    data.by_status[status] = complaints.filter(item => item.status === status).length;
  });
  renderNumberCards(data, SUB_ADMIN_CATEGORIES[me.role] + " complaints");
  renderCircle(data);
  renderBox("waiting-list", complaints.filter(item => item.status === "PENDING"), "Nothing is waiting.");
  renderBox("mine-list", complaints.filter(item => item.status === "IN_REVIEW" && item.assignee_id === me.id),
    "You have no complaints in review.");
}

// a click on a line opens the complaints page and shows only that complaint
function openComplaint(id) {
  document.getElementById("search-box").value = complaints.find(item => item.id === id).ref_id;
  document.getElementById("status-filter").value = "";
  newSearch();
  window.location.hash = "complaints";
}

// only while the overview is open in front of the person,
// so a half-written resolution note on the complaints page is never lost
async function reloadOverview() {
  if (document.visibilityState !== "visible" || window.location.hash === "#complaints") {
    return;
  }
  try {
    const newList = await api.get("/complaints/");
    // the person may have opened the complaints page while we waited
    if (window.location.hash !== "#complaints") {
      complaints = newList;
      renderComplaints();
      renderOverview();
    }
  } catch (err) {
    showMessage(err.message, true);
  }
}
