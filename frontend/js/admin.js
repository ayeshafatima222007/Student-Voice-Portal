let categories = [];
let complaints = [];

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

// a closed complaint cannot be changed any more
function isClosed(status) {
  return status === "RESOLVED" || status === "REJECTED";
}

function formatDate(value) {
  if (!value) {
    return "";
  }
  return new Date(value).toLocaleString();
}

function renderCategoryFilter() {
  const select = document.getElementById("filter-category");
  const current = select.value;
  select.innerHTML = `<option value="">All Categories</option>` +
    categories.map(c => `<option value="${c.id}">${escapeHtml(c.name)}</option>`).join("");
  if (current) {
    select.value = current;
  }
}

function renderComplaints() {
  const box = document.getElementById("admin-complaints");
  const selectedCategory = document.getElementById("filter-category").value;
  const filtered = selectedCategory
    ? complaints.filter(c => String(c.category_id) === selectedCategory)
    : complaints;

  if (!filtered.length) {
    box.innerHTML = '<p class="empty">No complaints found for this filter.</p>';
    return;
  }

  box.innerHTML = filtered.map(item => `
    <article class="complaint-card">
      <h3>${escapeHtml(item.ref_id)} <span class="status ${escapeHtml(item.status)}">${escapeHtml(item.status)}</span></h3>
      <p>${escapeHtml(item.description)}</p>
      <div class="meta">Category: ${escapeHtml(item.category_name || "Uncategorized")} · Submitted by: ${escapeHtml(item.student_name || "Unknown")} · Created: ${escapeHtml(formatDate(item.created_at))}</div>
      ${isClosed(item.status) ? "" : `<div class="card-actions">
        <button class="danger" onclick="directDecision(${item.id}, 'REJECTED')">Reject</button>
      </div>`}
    </article>
  `).join("");
}

async function directDecision(complaintId, status) {
  try {
    await api.patch(`/complaints/${complaintId}/status`, { status });
    await loadAdminData();
    showMessage(`Complaint marked as ${status}.`);
  } catch (err) {
    showMessage(err.message, true);
  }
}

async function checkAdmin() {
  // no token means nobody is signed in
  if (!localStorage.getItem("token")) {
    window.location.href = "login.html";
    return false;
  }
  try {
    const user = await api.get("/auth/me");
    if (user.role !== "ADMIN") {
      window.location.href = "login.html";
      return false;
    }
    return true;
  } catch (err) {
    // the token is old or wrong
    localStorage.removeItem("token");
    window.location.href = "login.html";
    return false;
  }
}

async function loadAdminData() {
  try {
    [categories, complaints] = await Promise.all([
      api.get("/complaints/categories"),
      api.get("/complaints/")
    ]);
    renderCategoryFilter();
    renderComplaints();
  } catch (err) {
    showMessage(err.message, true);
  }
}

document.addEventListener("DOMContentLoaded", async () => {
  if (!(await checkAdmin())) {
    return;
  }
  document.getElementById("filter-category").addEventListener("change", renderComplaints);
  loadAdminData();
});
