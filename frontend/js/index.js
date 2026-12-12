let users = [];
let categories = [];
let complaints = [];
let resolutions = [];

function showMessage(msg, isError = false) {
  const el = document.getElementById("global-message");
  el.textContent = msg;
  el.className = isError ? "message error" : "message";
}

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, ch => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[ch]);
}

function toggleAnonymous() {
  const anon = document.getElementById("is-anonymous").checked;
  document.getElementById("student-select-box").style.display = anon ? "none" : "block";
}

function renderDropdowns() {
  const students = users.filter(u => u.role.toUpperCase() === "STUDENT");
  const studentOptions = students
    .map(s => `<option value="${s.id}">${escapeHtml(s.name)} (${escapeHtml(s.reg_no || s.id)})</option>`)
    .join("");
  const currentView = document.getElementById("view-student").value;
  document.getElementById("student-user").innerHTML = studentOptions;
  document.getElementById("view-student").innerHTML = studentOptions;
  if (currentView) {
    document.getElementById("view-student").value = currentView;
  }

  document.getElementById("complaint-category").innerHTML = categories
    .map(c => `<option value="${c.id}">${escapeHtml(c.name)}</option>`)
    .join("");
}

function renderMyComplaints() {
  const studentId = Number(document.getElementById("view-student").value);
  const mine = complaints.filter(c => !c.is_anonymous && c.user_id === studentId);
  const box = document.getElementById("my-complaints");

  if (!mine.length) {
    box.innerHTML = '<p class="empty">No complaints submitted for this student.</p>';
    return;
  }

  box.innerHTML = mine.map(item => {
    const latestRes = resolutions.find(r => r.complaint_id === item.id);
    return `<article class="complaint-card">
      <h3>${escapeHtml(item.ref_id)} <span class="status ${escapeHtml(item.status)}">${escapeHtml(item.status)}</span></h3>
      <p>${escapeHtml(item.description)}</p>
      <div class="meta">Category: ${escapeHtml(item.category_name || "Uncategorized")} · Assigned to: ${escapeHtml(item.assignee_name || "Not assigned")} · Created: ${escapeHtml(item.created_at || "")}</div>
      ${latestRes ? `<div class="meta">Resolution (${escapeHtml(latestRes.resolution_status)}): ${escapeHtml(latestRes.resolution_note)}</div>` : ""}
    </article>`;
  }).join("");
}

async function loadPageData() {
  try {
    [users, categories, complaints, resolutions] = await Promise.all([
      api.get("/users/"),
      api.get("/complaints/categories"),
      api.get("/complaints/"),
      api.get("/resolutions/")
    ]);
    renderDropdowns();
    renderMyComplaints();
  } catch (err) {
    showMessage(err.message, true);
  }
}

async function handleComplaintSubmit(e) {
  e.preventDefault();
  try {
    const isAnonymous = document.getElementById("is-anonymous").checked;
    const userId = isAnonymous ? null : Number(document.getElementById("student-user").value);
    const categoryId = Number(document.getElementById("complaint-category").value) || null;
    const description = document.getElementById("description").value.trim();

    const created = await api.post("/complaints/", {
      user_id: userId,
      category_id: categoryId,
      is_anonymous: isAnonymous,
      description
    });

    if (!isAnonymous && userId) {
      document.getElementById("view-student").value = String(userId);
    }
    e.target.reset();
    toggleAnonymous();
    await loadPageData();
    showMessage(`Complaint submitted. Ref ID: ${created.ref_id}`);
  } catch (err) {
    showMessage(err.message, true);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("is-anonymous").addEventListener("change", toggleAnonymous);
  document.getElementById("view-student").addEventListener("change", renderMyComplaints);
  document.getElementById("complaint-form").addEventListener("submit", handleComplaintSubmit);
  loadPageData();
});
