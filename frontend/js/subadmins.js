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
  // personCard() is in admin-menu.js. This list has no status, so that part is empty
  box.innerHTML = subadmins.map(s => personCard(
    s,
    `ID: ${s.id} · ${roleName(s.role)}`,
    "",
    `<button class="secondary" onclick="openEdit(${s.id})">Edit</button>`
  )).join("");
}

// get the sub admin list from the API
async function loadSubadmins() {
  subadmins = await api.get("/accounts/subadmins");
  renderSubadmins();
}

// create a new sub admin account
async function handleAdd(e) {
  e.preventDefault();
  // turn the button off while waiting, so a double click makes only one account
  const button = e.target.querySelector("button[type=submit]");
  button.disabled = true;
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
  } finally {
    button.disabled = false;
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
    // a temporary password must be changed first, and login.html has the form for it
    if (user.must_change_password) {
      window.location.href = "login.html";
      return;
    }
    if (user.role !== "ADMIN") {
      showMessage("Only the super admin can manage sub admin accounts.", true);
      return;
    }
    document.getElementById("admin-view").hidden = false;
    await loadSubadmins();
  } catch (err) {
    // nobody is signed in, or the session has ended
    if (err.status === 401) {
      window.location.href = "login.html";
      return;
    }
    showMessage(err.message, true);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("add-form").addEventListener("submit", handleAdd);
  document.getElementById("edit-form").addEventListener("submit", handleEdit);
  document.getElementById("cancel-edit").addEventListener("click", closeEdit);
  startPage();
});