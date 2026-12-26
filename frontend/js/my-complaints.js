    let complaints = [];
let me = null;
// draw 50 cards at a time, so a list of thousands of complaints stays quick
const PAGE_SIZE = 50;
let shownCount = PAGE_SIZE;

// how each status is written on the page
const STATUS_NAMES = {
  PENDING: "Pending",
  IN_REVIEW: "In Review",
  RESOLVED: "Resolved",
  REJECTED: "Rejected"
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
 
// show the date in a friendly way
function formatDate(value) {
  return value ? new Date(value).toLocaleString() : "";
}
 
// the buttons depend on the status and on who took the complaint
function renderActions(item) {
  if (item.status === "PENDING") {
    return `<div class="card-actions">
      <button class="primary" onclick="takeComplaint(${item.id})">Take</button>
    </div>`;
  }
  if (item.status === "IN_REVIEW" && item.assignee_id === me.id) {
    return `<div class="card-actions">
      <input id="note-${item.id}" placeholder="Resolution note">
      <button class="primary" onclick="resolveComplaint(${item.id})">Resolve</button>
      <button class="danger" onclick="rejectComplaint(${item.id})">Reject</button>
    </div>`;
  }
  return "";
}
 
// the four number cards above the list (only pages with the new look have them).
// The card of the chosen status is marked
function renderFilterCards(chosenStatus) {
  document.querySelectorAll("[data-status]").forEach(card => {
    const status = card.dataset.status;
    card.querySelector("strong").textContent = complaints.filter(item => item.status === status).length;
    card.setAttribute("aria-pressed", status === chosenStatus);
  });
}

// a click on a card shows only that status, and a second click shows all again
function clickFilterCard(card) {
  const filter = document.getElementById("status-filter");
  filter.value = filter.value === card.dataset.status ? "" : card.dataset.status;
  newSearch();
}

// show the complaints that match the search box and the status filter
function renderComplaints() {
  const box = document.getElementById("complaints-list");
  const search = document.getElementById("search-box").value.trim().toLowerCase();
  const status = document.getElementById("status-filter").value;
  renderFilterCards(status);
 
  const filtered = complaints.filter(item => {
    const text = `${item.ref_id} ${item.student_name || ""} ${item.description}`.toLowerCase();
    return text.includes(search) && (status === "" || item.status === status);
  });
 
  if (!filtered.length) {
    box.innerHTML = '<p class="empty">No complaints found.</p>';
    return;
  }
 
  const shown = filtered.slice(0, shownCount);
  const more = filtered.length > shown.length
    ? `<p class="meta">Showing ${shown.length} of ${filtered.length} complaints.</p>
       <button type="button" class="secondary" onclick="showMore()">Show ${Math.min(PAGE_SIZE, filtered.length - shown.length)} more</button>`
    : "";
  box.innerHTML = shown.map(item => `
    <article class="complaint-card">
      <h3>${escapeHtml(item.ref_id)} <span class="status ${escapeHtml(item.status)}">${escapeHtml(STATUS_NAMES[item.status] || item.status)}</span></h3>
      <p>${escapeHtml(item.description)}</p>
      <div class="meta">Category: ${escapeHtml(item.category_name)} · Submitted by: ${escapeHtml(item.student_name || "Unknown")} · Taken by: ${escapeHtml(item.assignee_name || "Nobody yet")} · Created: ${escapeHtml(formatDate(item.created_at))}</div>
      ${item.resolution_note ? `<div class="app-note"><strong>Resolution note:</strong> ${escapeHtml(item.resolution_note)}</div>` : ""}
      ${renderActions(item)}
    </article>
  `).join("") + more;
}

function showMore() {
  shownCount += PAGE_SIZE;
  renderComplaints();
}

// a new search or filter starts again from the first 50
function newSearch() {
  shownCount = PAGE_SIZE;
  renderComplaints();
}
 
// get the list from the API (the backend sends only my category)
async function loadComplaints() {
  complaints = await api.get("/complaints/");
  renderComplaints();
}
 
// send one action, then show the new list
async function sendAction(path, body, successText) {
  let text = successText;
  let failed = false;
  try {
    await api.post(path, body);
  } catch (err) {
    text = err.message;
    failed = true;
  }
  try {
    await loadComplaints();
  } catch (err) {
    text = err.message;
    failed = true;
  }
  showMessage(text, failed);
}
 
// take a pending complaint
function takeComplaint(id) {
  sendAction(`/complaints/${id}/take`, {}, "You took this complaint.");
}
 
// resolve needs a note
function resolveComplaint(id) {
  const note = document.getElementById(`note-${id}`).value.trim();
  if (note.length < 3) {
    showMessage("Write a resolution note first (at least 3 letters).", true);
    return;
  }
  sendAction(`/complaints/${id}/resolve`, { resolution_note: note }, "Complaint resolved.");
}
 
// reject needs no reason, but it cannot be undone
function rejectComplaint(id) {
  if (!confirm("Reject this complaint? This cannot be undone.")) {
    return;
  }
  sendAction(`/complaints/${id}/reject`, {}, "Complaint rejected.");
}
 
// sign out, and forget the token even if the API call fails
async function handleLogout() {
  try {
    await api.post("/auth/logout");
  } catch (err) {
    // nothing to do, the token is removed below anyway
  }
  localStorage.removeItem("token");
  window.location.href = "login.html";
}

// admin.html is for the super admin, my-complaints.html is for the sub admins
async function startPage() {
  const isAdminPage = window.location.pathname.endsWith("/admin.html");
  const allowedRoles = isAdminPage ? ["ADMIN"] : ["FOCAL", "GENERAL", "EXAM"];
  try {
    me = await api.get("/auth/me");
  } catch (err) {
    window.location.href = "login.html";
    return;
  }
  if (!allowedRoles.includes(me.role)) {
    window.location.href = "login.html";
    return;
  }
  // only pages with the new look have a place for the name
  document.querySelectorAll("[data-my-name]").forEach(place => {
    place.textContent = me.name;
  });
  try {
    await loadComplaints();
  } catch (err) {
    showMessage(err.message, true);
  }
}
 
document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("search-box").addEventListener("input", newSearch);
  document.getElementById("status-filter").addEventListener("change", newSearch);
  document.querySelectorAll("[data-status]").forEach(card => {
    card.addEventListener("click", () => clickFilterCard(card));
  });
  const logoutButton = document.getElementById("logout-button");
  if (logoutButton) {
    logoutButton.addEventListener("click", handleLogout);
  }
  startPage();
});
 