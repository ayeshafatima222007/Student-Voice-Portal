let categories = [];
let complaints = [];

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
 
// nobody is signed in, so go to the sign-in page
function showSignedOut() {
  window.location.href = "login.html";
}
 
// show the student's name, the form and their complaints
async function showSignedIn(user) {
  // only students use this page, everyone else goes to their own page.
  // A temporary password must be changed first, and login.html has the form for it
  if (user.role !== "STUDENT" || user.must_change_password) {
    window.location.href = "login.html";
    return;
  }
  document.getElementById("student-name").textContent = user.name;
  document.getElementById("signed-in-view").hidden = false;
  await loadStudentData();
}
 
// fill the category dropdown
function renderCategories() {
  document.getElementById("complaint-category").innerHTML = categories
    .map(c => `<option value="${c.id}">${escapeHtml(c.name)}</option>`)
    .join("");
  showCategoryHelp();
}

// under the dropdown, say what the chosen category is for
function showCategoryHelp() {
  const chosen = categories.find(c => String(c.id) === document.getElementById("complaint-category").value);
  document.getElementById("category-help").textContent = chosen && chosen.description ? chosen.description : "";
}
 
// show the date in a friendly way
function formatDate(value) {
  return value ? new Date(value).toLocaleString() : "";
}

// show one tab: "list" is My complaints, "add" is Add a complaint
function showTab(name) {
  const isAdd = name === "add";
  const addTab = document.getElementById("add-tab");
  const listTab = document.getElementById("list-tab");
  document.getElementById("add-section").hidden = !isAdd;
  document.getElementById("list-section").hidden = isAdd;
  addTab.classList.toggle("active", isAdd);
  listTab.classList.toggle("active", !isAdd);
  // tells screen readers which tab is open
  addTab.setAttribute("aria-pressed", isAdd);
  listTab.setAttribute("aria-pressed", !isAdd);
}

// one number card for each status (0 when there are none)
function renderCounts(counts) {
  document.getElementById("status-counts").innerHTML = Object.keys(STATUS_NAMES)
    .map(status => `<div class="app-number ${status}"><strong>${counts[status] || 0}</strong>${STATUS_NAMES[status]}</div>`)
    .join("");
}

// the line that shows how far a complaint has come
function progressLine(status) {
  const isClosed = status === "RESOLVED" || status === "REJECTED";
  const isTaken = isClosed || status === "IN_REVIEW";
  let lastStep = '<li>Resolved</li>';
  if (status === "RESOLVED") {
    lastStep = '<li class="done">Resolved</li>';
  }
  if (status === "REJECTED") {
    lastStep = '<li class="done rejected">Rejected</li>';
  }
  return `<ol class="app-progress">
        <li class="done">Submitted</li>
        <li class="${isTaken ? "done" : ""}">In Review</li>
        ${lastStep}
      </ol>`;
}

// show the signed-in student's complaints as cards
function renderMyComplaints() {
  const box = document.getElementById("my-complaints");
 
  if (!complaints.length) {
    box.innerHTML = '<p class="empty">No complaints submitted yet.</p>';
    return;
  }
 
  box.innerHTML = complaints.map(item => {
    return `<article class="complaint-card">
      <h3>${escapeHtml(item.ref_id)} <span class="status ${escapeHtml(item.status)}">${escapeHtml(STATUS_NAMES[item.status] || item.status)}</span></h3>
      <p>${escapeHtml(item.description)}</p>
      ${progressLine(item.status)}
      <div class="meta">Category: ${escapeHtml(item.category_name || "Uncategorized")} · Taken by: ${escapeHtml(item.assignee_name || "Nobody yet")} · Created: ${escapeHtml(formatDate(item.created_at))}</div>
      ${item.resolution_note ? `<div class="app-note"><strong>Resolution note:</strong> ${escapeHtml(item.resolution_note)}</div>` : ""}
    </article>`;
  }).join("");
}
 
// load the categories (no sign-in needed)
async function loadCategories() {
  try {
    categories = await api.get("/complaints/categories");
    renderCategories();
  } catch (err) {
    showMessage(err.message, true);
  }
}
 
// load the student's complaints, daily limit and resolution notes
async function loadStudentData() {
  try {
    const [myComplaints, summary] = await Promise.all([
      api.get("/my/complaints"),
      api.get("/my/summary")
    ]);
    complaints = myComplaints;
    // show how many open complaints the student has (Pending or In Review)
    let limitText = `Open complaints: ${summary.used} of ${summary.limit}.`;
    if (summary.remaining === 0) {
      limitText += " You can submit a new complaint when one of them is resolved or rejected.";
    }
    document.getElementById("limit-line").textContent = limitText;
    renderCounts(summary.by_status);
    renderMyComplaints();
  } catch (err) {
    showMessage(err.message, true);
  }
}
 
// if a token is saved, check that it still works
async function checkSavedToken() {
  if (!localStorage.getItem("token")) {
    showSignedOut();
    return;
  }
 
  try {
    const user = await api.get("/auth/me");
    await showSignedIn(user);
  } catch (err) {
    // the server is off or has a problem: say so, and keep the person signed in
    if (!err.status || err.status >= 500) {
      showMessage(err.message, true);
      return;
    }
    // login.html checks the token again, says why it stopped working and removes it
    showSignedOut();
  }
}
 
// sign out, and forget the token even if the API call fails
async function handleLogout() {
  try {
    await api.post("/auth/logout");
  } catch (err) {
    // nothing to do, the token is removed below anyway
  }
  localStorage.removeItem("token");
 
  // clear this student's data so the next person cannot see it
  complaints = [];
  document.getElementById("my-complaints").innerHTML = "";
  document.getElementById("limit-line").textContent = "";
  document.getElementById("status-counts").textContent = "";
  document.getElementById("complaint-form").reset();
 
  showSignedOut();
  showMessage("Signed out.");
}
 
// send the complaint (the API finds the student from the token)
async function handleComplaintSubmit(e) {
  e.preventDefault();
  const description = document.getElementById("description").value.trim();
  if (description.length < 5) {
    showMessage("Write at least 5 letters about your complaint.", true);
    return;
  }
 
  // turn the button off while sending, so a double click sends only one complaint
  const button = e.target.querySelector("button[type=submit]");
  button.disabled = true;
  try {
    const created = await api.post("/complaints/", {
      category_id: Number(document.getElementById("complaint-category").value),
      description: description
    });
 
    e.target.reset();
    showCategoryHelp();
    await loadStudentData();
    // open the list, so the student sees the new complaint
    showTab("list");
    showMessage(`Complaint submitted. Ref ID: ${created.ref_id}`);
  } catch (err) {
    showMessage(err.message, true);
  } finally {
    button.disabled = false;
    // the message is at the top of the page, so go up to it
    window.scrollTo(0, 0);
  }
}
 
// start the page
document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("complaint-category").addEventListener("change", showCategoryHelp);
  document.getElementById("list-tab").addEventListener("click", () => showTab("list"));
  document.getElementById("add-tab").addEventListener("click", () => showTab("add"));
  document.getElementById("logout-button").addEventListener("click", handleLogout);
  document.getElementById("complaint-form").addEventListener("submit", handleComplaintSubmit);
  loadCategories();
  checkSavedToken();
});
 