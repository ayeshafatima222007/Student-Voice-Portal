let categories = [];
let complaints = [];
let resolutions = [];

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

// show the sign-in panel and hide everything else
function showSignedOut() {
  document.getElementById("signed-in-view").hidden = true;
  document.getElementById("login-panel").hidden = false;
}

// show the student's name, the form and their complaints
async function showSignedIn(user) {
  // only students use this page, everyone else goes to the account page
  if (user.role !== "STUDENT") {
    window.location.href = "login.html";
    return;
  }
  document.getElementById("student-name").textContent = user.name;
  document.getElementById("login-panel").hidden = true;
  document.getElementById("signed-in-view").hidden = false;
  await loadStudentData();
}

// fill the category dropdown
function renderCategories() {
  document.getElementById("complaint-category").innerHTML = categories
    .map(c => `<option value="${c.id}">${escapeHtml(c.name)}</option>`)
    .join("");
}

// show the signed-in student's complaints as cards
function renderMyComplaints() {
  const box = document.getElementById("my-complaints");

  if (!complaints.length) {
    box.innerHTML = '<p class="empty">No complaints submitted yet.</p>';
    return;
  }

  box.innerHTML = complaints.map(item => {
    const latestRes = resolutions.find(r => r.complaint_id === item.id);
    return `<article class="complaint-card">
      <h3>${escapeHtml(item.ref_id)} <span class="status ${escapeHtml(item.status)}">${escapeHtml(item.status)}</span></h3>
      <p>${escapeHtml(item.description)}</p>
      <div class="meta">Category: ${escapeHtml(item.category_name || "Uncategorized")} · Assigned to: ${escapeHtml(item.assignee_name || "Not assigned")} · Created: ${escapeHtml(item.created_at || "")}</div>
      ${latestRes ? `<div class="meta">Resolution (${escapeHtml(latestRes.resolution_status)}): ${escapeHtml(latestRes.resolution_note)}</div>` : ""}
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
    const [myComplaints, summary, allResolutions] = await Promise.all([
      api.get("/my/complaints"),
      api.get("/my/summary"),
      api.get("/resolutions/")
    ]);
    complaints = myComplaints;
    resolutions = allResolutions;
    document.getElementById("limit-line").textContent = `Complaints left today: ${summary.remaining} of ${summary.limit}`;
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

// sign in and save the token
async function handleLogin(e) {
  e.preventDefault();
  try {
    const data = await api.post("/auth/login", {
      email: document.getElementById("login-email").value.trim(),
      password: document.getElementById("login-password").value
    });
    localStorage.setItem("token", data.auth_token);
    e.target.reset();
    showMessage("");
    await showSignedIn(data);
  } catch (err) {
    showMessage(err.message, true);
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
  resolutions = [];
  document.getElementById("my-complaints").innerHTML = "";
  document.getElementById("limit-line").textContent = "";
  document.getElementById("complaint-form").reset();

  showSignedOut();
  showMessage("Signed out.");
}

// send the complaint (the API finds the student from the token)
async function handleComplaintSubmit(e) {
  e.preventDefault();
  try {
    const created = await api.post("/complaints/", {
      category_id: Number(document.getElementById("complaint-category").value) || null,
      description: document.getElementById("description").value.trim()
    });

    e.target.reset();
    await loadStudentData();
    showMessage(`Complaint submitted. Ref ID: ${created.ref_id}`);
  } catch (err) {
    showMessage(err.message, true);
  }
}

// start the page
document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("login-form").addEventListener("submit", handleLogin);
  document.getElementById("logout-button").addEventListener("click", handleLogout);
  document.getElementById("complaint-form").addEventListener("submit", handleComplaintSubmit);
  loadCategories();
  checkSavedToken();
});
