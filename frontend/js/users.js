let users = [];
// draw 50 cards at a time, so thousands of students stay quick
const PAGE_SIZE = 50;
let shownCount = PAGE_SIZE;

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
  const names = { STUDENT: "Student", FOCAL: "Focal person", GENERAL: "General admin", EXAM: "Exam admin" };
  return names[role] || role;
}

// show the users that match the search box and the role filter
function renderUsers() {
  const box = document.getElementById("users-list");
  const search = document.getElementById("search-box").value.trim().toLowerCase();
  const role = document.getElementById("role-filter").value;

  const filtered = users.filter(u => {
    const text = `${u.name} ${u.email || ""} ${u.reg_no || ""}`.toLowerCase();
    return text.includes(search) && (role === "" || u.role === role);
  });

  if (!filtered.length) {
    box.innerHTML = '<p class="empty">No users found.</p>';
    return;
  }

  const shown = filtered.slice(0, shownCount);
  const more = filtered.length > shown.length
    ? `<p class="meta">Showing ${shown.length} of ${filtered.length} users.</p>
       <button type="button" class="secondary" onclick="showMore()">Show ${Math.min(PAGE_SIZE, filtered.length - shown.length)} more</button>`
    : "";
  box.innerHTML = shown.map(u => `
    <article class="complaint-card">
      <h3>${escapeHtml(u.name)} <span class="status ${u.is_active ? "ACTIVE" : "SUSPENDED"}">${u.is_active ? "Active" : "Suspended"}</span></h3>
      <div class="meta">Role: ${escapeHtml(roleName(u.role))} · Email: ${escapeHtml(u.email || "No login yet")}${u.reg_no ? ` · Reg no: ${escapeHtml(u.reg_no)}` : ""}</div>
      <div class="card-actions">
        ${u.is_active
          ? `<button class="secondary" onclick="suspendUser(${u.id})">Suspend</button>`
          : `<button class="primary" onclick="activateUser(${u.id})">Activate</button>`}
        ${u.email ? `<button class="secondary" onclick="resetPassword(${u.id})">Reset password</button>` : ""}
        <button class="danger" onclick="deleteUser(${u.id})">Delete</button>
      </div>
    </article>
  `).join("") + more;
}

function showMore() {
  shownCount += PAGE_SIZE;
  renderUsers();
}

// a new search or filter starts again from the first 50
function newSearch() {
  shownCount = PAGE_SIZE;
  renderUsers();
}

// get the list from the API
async function loadUsers() {
  users = await api.get("/accounts");
  renderUsers();
}

function findUser(id) {
  return users.find(u => u.id === id);
}

// a suspended person cannot sign in
async function suspendUser(id) {
  const user = findUser(id);
  if (!confirm(`Suspend ${user.name}? They will be signed out and cannot sign in. Complaints they took and did not close go back to the list.`)) {
    return;
  }
  try {
    await api.patch(`/accounts/${id}/suspend`, {});
    await loadUsers();
    showMessage(`${user.name} is suspended.`);
  } catch (err) {
    showMessage(err.message, true);
  }
}

// let a suspended person sign in again
async function activateUser(id) {
  const user = findUser(id);
  if (!confirm(`Activate ${user.name}? They can sign in again.`)) {
    return;
  }
  try {
    await api.patch(`/accounts/${id}/activate`, {});
    await loadUsers();
    showMessage(`${user.name} is active again.`);
  } catch (err) {
    showMessage(err.message, true);
  }
}

// delete the account, the complaint records stay
async function deleteUser(id) {
  const user = findUser(id);
  if (!confirm(`Delete ${user.name}? This cannot be undone. Their complaints are kept.`)) {
    return;
  }
  try {
    // api.js has no delete function, so we call apiRequest directly
    const answer = await apiRequest(`/accounts/${id}`, { method: "DELETE" });
    await loadUsers();
    showMessage(answer.message);
  } catch (err) {
    showMessage(err.message, true);
  }
}

// make a random password of 10 letters and digits (without 0, O, 1, l and I, which look alike)
function makeTempPassword() {
  const chars = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789";
  // try again until it has a letter and a number, which the API requires
  while (true) {
    const numbers = crypto.getRandomValues(new Uint32Array(10));
    const password = Array.from(numbers, n => chars[n % chars.length]).join("");
    if (/[A-Za-z]/.test(password) && /[0-9]/.test(password)) {
      return password;
    }
  }
}

// set a new temporary password and show it once (Uswa's request)
async function resetPassword(id) {
  const user = findUser(id);
  if (!confirm(`Reset the password of ${user.name}? The old password will stop working.`)) {
    return;
  }
  const tempPassword = makeTempPassword();
  try {
    const answer = await api.patch(`/accounts/${id}/reset-password`, { new_password: tempPassword });
    document.getElementById("password-name").textContent = user.name;
    document.getElementById("temp-password").textContent = tempPassword;
    document.getElementById("password-panel").hidden = false;
    showMessage(answer.message);
    window.scrollTo(0, 0);
  } catch (err) {
    showMessage(err.message, true);
  }
}

// remove the temporary password from the page
function hidePassword() {
  document.getElementById("temp-password").textContent = "";
  document.getElementById("password-panel").hidden = true;
}

// only the signed-in super admin may use this page
async function startPage() {
  try {
    const user = await api.get("/auth/me");
    if (user.role !== "ADMIN") {
      showMessage("Only the super admin can manage users.", true);
      return;
    }
    document.getElementById("admin-view").hidden = false;
    await loadUsers();
  } catch (err) {
    showMessage(err.message + " Open 'Change password' and sign in as the super admin.", true);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("search-box").addEventListener("input", newSearch);
  document.getElementById("role-filter").addEventListener("change", newSearch);
  document.getElementById("hide-password").addEventListener("click", hidePassword);
  startPage();
});
