// Member 5 (Luqman): the notifications page. Every signed-in person sees only their own.

// the page each role goes back to (the same list as in login.js)
const HOME_PAGES = {
  STUDENT: "index.html",
  FOCAL: "my-complaints.html",
  GENERAL: "my-complaints.html",
  EXAM: "my-complaints.html"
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

// show a date in a friendly way
function formatDate(value) {
  return value ? new Date(value).toLocaleString() : "";
}

// draw the list. Unread ones are highlighted and have a "Mark as read" button.
function renderNotifications(data) {
  document.getElementById("unread-line").textContent =
    data.unread === 0 ? "No unread notifications" : `${data.unread} unread`;
  document.getElementById("read-all-button").hidden = data.unread === 0;

  const box = document.getElementById("notifications-list");
  if (data.notifications.length === 0) {
    box.innerHTML = `<p class="empty">You have no notifications yet.</p>`;
    return;
  }
  box.innerHTML = data.notifications.map(n => `
    <article class="complaint-card notification ${n.is_read ? "" : "unread"}">
      <p>${escapeHtml(n.message)}</p>
      <div class="meta">${escapeHtml(formatDate(n.created_at))} · ${n.is_read ? "Read" : "Unread"}</div>
      ${n.is_read ? "" : `<button type="button" class="secondary" onclick="markRead(${n.id})">Mark as read</button>`}
    </article>
  `).join("");
}

// get the notifications from the API
async function loadNotifications() {
  const data = await api.get("/notifications");
  renderNotifications(data);
  // the number in the menu changes too
  showUnreadCount();
}

// mark one as read, then load the list again
async function markRead(id) {
  try {
    await api.patch(`/notifications/${id}/read`, {});
    await loadNotifications();
  } catch (err) {
    showMessage(err.message, true);
  }
}

// mark all as read, then load the list again
async function markAllRead() {
  try {
    const answer = await api.patch("/notifications/read-all", {});
    showMessage(answer.message);
    await loadNotifications();
  } catch (err) {
    showMessage(err.message, true);
  }
}

// any signed-in person may use this page; the menu depends on their role
async function startPage() {
  try {
    const user = await api.get("/auth/me");
    if (user.role === "ADMIN") {
      document.getElementById("user-bar").hidden = true;
      drawAdminMenu();
    } else {
      document.getElementById("home-link").href = HOME_PAGES[user.role] || "login.html";
      document.getElementById("user-nav").hidden = false;
    }
    await loadNotifications();
    document.getElementById("notifications-view").hidden = false;
  } catch (err) {
    showMessage(err.message + " Open 'Change password' and sign in.", true);
  }
}

document.addEventListener("DOMContentLoaded", startPage);
