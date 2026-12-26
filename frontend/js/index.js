let categories = [];
let complaints = [];
 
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
  // only students use this page, everyone else goes to the account page
  if (user.role !== "STUDENT") {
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

// show the signed-in student's complaints as cards
function renderMyComplaints() {
  const box = document.getElementById("my-complaints");
 
  if (!complaints.length) {
    box.innerHTML = '<p class="empty">No complaints submitted yet.</p>';
    return;
  }
 
  box.innerHTML = complaints.map(item => {
    return `<article class="complaint-card">
      <h3>${escapeHtml(item.ref_id)} <span class="status ${escapeHtml(item.status)}">${escapeHtml(item.status)}</span></h3>
      <p>${escapeHtml(item.description)}</p>
      <div class="meta">Category: ${escapeHtml(item.category_name || "Uncategorized")} · Taken by: ${escapeHtml(item.assignee_name || "Nobody yet")} · Created: ${escapeHtml(formatDate(item.created_at))}</div>
      ${item.resolution_note ? `<div class="meta">Resolution note: ${escapeHtml(item.resolution_note)}</div>` : ""}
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
    // show how many complaints are in each status (0 when there are none)
    const counts = summary.by_status;
    document.getElementById("status-counts").textContent =
      `Pending ${counts.PENDING || 0} · In Review ${counts.IN_REVIEW || 0} · Resolved ${counts.RESOLVED || 0} · Rejected ${counts.REJECTED || 0}`;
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
    localStorage.removeItem("token");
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
    await loadStudentData();
    showMessage(`Complaint submitted. Ref ID: ${created.ref_id}`);
  } catch (err) {
    showMessage(err.message, true);
  } finally {
    button.disabled = false;
  }
}
 
// start the page
document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("complaint-category").addEventListener("change", showCategoryHelp);
  document.getElementById("logout-button").addEventListener("click", handleLogout);
  document.getElementById("complaint-form").addEventListener("submit", handleComplaintSubmit);
  loadCategories();
  checkSavedToken();
});
 