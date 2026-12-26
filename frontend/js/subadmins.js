let subadmins = [];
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

// show the role in friendly words
function roleName(role) {
  const names = { FOCAL: "Focal person", GENERAL: "General admin", EXAM: "Exam admin" };
  return names[role] || role;
}

// show every sub admin as a card
function renderSubadmins() {
  const box = document.getElementById("subadmins-list");
  if (!subadmins.length) {
    box.innerHTML = '<p class="empty">No sub admins yet.</p>';
    return;
  }
  box.innerHTML = subadmins.map(s => `
    <article class="complaint-card">
      <h3>${escapeHtml(s.name)}</h3>
      <div class="meta">ID: ${s.id} · Role: ${escapeHtml(roleName(s.role))} · Email: ${escapeHtml(s.email || "-")}</div>
      <div class="card-actions">
        <button class="secondary" onclick="openEdit(${s.id})">Edit</button>
      </div>
    </article>
  `).join("");
}

// get the sub admin list from the API
async function loadSubadmins() {
  subadmins = await api.get("/accounts/subadmins");
  renderSubadmins();
}

// create a new sub admin account
async function handleAdd(e) {
  e.preventDefault();
  try {
    const created = await api.post("/accounts/subadmins", {
      name: document.getElementById("add-name").value.trim(),
      email: document.getElementById("add-email").value.trim(),
      password: document.getElementById("add-password").value,
      role: document.getElementById("add-role").value
    });
    e.target.reset();
    await loadSubadmins();
    openTab("list-section");
    showMessage(`Account created for ${created.name}.`);
  } catch (err) {
    showMessage(err.message, true);
  }
}

// fill the edit box with the chosen sub admin
function openEdit(id) {
  const person = subadmins.find(s => s.id === id);
  editingId = id;
  document.getElementById("edit-name").value = person.name;
  document.getElementById("edit-email").value = person.email || "";
  document.getElementById("edit-role").value = person.role;
  document.getElementById("edit-panel").hidden = false;
  document.getElementById("edit-panel").scrollIntoView();
}

// hide the edit box
function closeEdit() {
  editingId = null;
  document.getElementById("edit-panel").hidden = true;
}

// save the edited name, email and role
async function handleEdit(e) {
  e.preventDefault();
  try {
    await api.patch(`/accounts/subadmins/${editingId}`, {
      name: document.getElementById("edit-name").value.trim(),
      email: document.getElementById("edit-email").value.trim(),
      role: document.getElementById("edit-role").value
    });
    closeEdit();
    await loadSubadmins();
    showMessage("Changes saved.");
  } catch (err) {
    showMessage(err.message, true);
  }
}

// only the signed-in super admin may use this page
async function startPage() {
  try {
    const user = await api.get("/auth/me");
    if (user.role !== "ADMIN") {
      showMessage("Only the super admin can manage sub admin accounts.", true);
      return;
    }
    document.getElementById("admin-view").hidden = false;
    await loadSubadmins();
  } catch (err) {
    showMessage(err.message + " Open 'Change password' and sign in as the super admin.", true);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("add-form").addEventListener("submit", handleAdd);
  document.getElementById("edit-form").addEventListener("submit", handleEdit);
  document.getElementById("cancel-edit").addEventListener("click", closeEdit);
  startPage();
});