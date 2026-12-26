let students = [];
let editingId = null;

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

// the header that tells the API who is signed in
function tokenHeader() {
  return { token: localStorage.getItem("token") || "" };
}

// show every student as a card
function renderStudents() {
  const box = document.getElementById("students-list");
  if (!students.length) {
    box.innerHTML = '<p class="empty">No students yet.</p>';
    return;
  }
  box.innerHTML = students.map(s => `
    <article class="complaint-card">
      <h3>${escapeHtml(s.name)}</h3>
      <div class="meta">ID: ${s.id} · Reg no: ${escapeHtml(s.reg_no || "-")} · Email: ${escapeHtml(s.email || "No login yet")}</div>
      <div class="card-actions">
        <button class="secondary" onclick="openEdit(${s.id})">Edit</button>
      </div>
    </article>
  `).join("");
}

// get the student list from the API
async function loadStudents() {
  students = await apiRequest("/accounts/students", { headers: tokenHeader() });
  renderStudents();
}

// create a new student account
async function handleAdd(e) {
  e.preventDefault();
  try {
    const created = await apiRequest("/accounts/students", {
      method: "POST",
      headers: tokenHeader(),
      body: JSON.stringify({
        name: document.getElementById("add-name").value.trim(),
        reg_no: document.getElementById("add-regno").value.trim(),
        email: document.getElementById("add-email").value.trim(),
        password: document.getElementById("add-password").value
      })
    });
    e.target.reset();
    await loadStudents();
    openTab("list-section");
    showMessage(`Account created for ${created.name}.`);
  } catch (err) {
    showMessage(err.message, true);
  }
}

// fill the edit box with the chosen student
function openEdit(id) {
  const student = students.find(s => s.id === id);
  editingId = id;
  document.getElementById("edit-name").value = student.name;
  document.getElementById("edit-regno").value = student.reg_no || "";
  document.getElementById("edit-panel").hidden = false;
  document.getElementById("edit-panel").scrollIntoView();
}

// hide the edit box
function closeEdit() {
  editingId = null;
  document.getElementById("edit-panel").hidden = true;
}

// save the edited name and registration number
async function handleEdit(e) {
  e.preventDefault();
  try {
    await apiRequest(`/accounts/students/${editingId}`, {
      method: "PATCH",
      headers: tokenHeader(),
      body: JSON.stringify({
        name: document.getElementById("edit-name").value.trim(),
        reg_no: document.getElementById("edit-regno").value.trim()
      })
    });
    closeEdit();
    await loadStudents();
    showMessage("Changes saved.");
  } catch (err) {
    showMessage(err.message, true);
  }
}

// only a signed-in admin may use this page
async function startPage() {
  try {
    const user = await apiRequest("/auth/me", { headers: tokenHeader() });
    if (user.role !== "ADMIN") {
      showMessage("Only the admin can manage student accounts.", true);
      return;
    }
    document.getElementById("admin-view").hidden = false;
    await loadStudents();
  } catch (err) {
    showMessage(err.message + " Open 'Change password' and sign in as the admin.", true);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("add-form").addEventListener("submit", handleAdd);
  document.getElementById("edit-form").addEventListener("submit", handleEdit);
  document.getElementById("cancel-edit").addEventListener("click", closeEdit);
  startPage();
});