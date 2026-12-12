let users = [];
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

function staffList() {
  const nonStudent = users.filter(u => !["STUDENT", "ADMIN"].includes(u.role.toUpperCase()));
  return nonStudent.length ? nonStudent : users.filter(u => u.role.toUpperCase() !== "STUDENT");
}

function staffOptions(selectedId) {
  return staffList()
    .map(s => `<option value="${s.id}" ${s.id === selectedId ? "selected" : ""}>${escapeHtml(s.name)} (${escapeHtml(s.role)})</option>`)
    .join("");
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
      <div class="meta">Category: ${escapeHtml(item.category_name || "Uncategorized")} · Submitted by: ${escapeHtml(item.student_name || "Anonymous")} · Assigned to: ${escapeHtml(item.assignee_name || "Nobody")} · Created: ${escapeHtml(item.created_at || "")}</div>
      <div class="card-actions">
        <select id="assign-staff-${item.id}">${staffOptions(item.assignee_id)}</select>
        <button class="secondary" onclick="assignToStaff(${item.id})">Assign Staff</button>
        <button class="primary" onclick="directDecision(${item.id}, 'APPROVED')">Approve</button>
        <button class="danger" onclick="directDecision(${item.id}, 'REJECTED')">Reject</button>
      </div>
    </article>
  `).join("");
}

async function assignToStaff(complaintId) {
  try {
    const assigneeId = Number(document.getElementById("assign-staff-" + complaintId).value);
    const staffUser = users.find(u => u.id === assigneeId);
    await api.patch(`/complaints/${complaintId}/assign`, {
      assigned_role: staffUser.role.toUpperCase(),
      assignee_id: assigneeId
    });
    await loadAdminData();
    showMessage(`Assigned complaint to ${staffUser.name}.`);
  } catch (err) {
    showMessage(err.message, true);
  }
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

async function loadAdminData() {
  try {
    [users, categories, complaints] = await Promise.all([
      api.get("/users/"),
      api.get("/complaints/categories"),
      api.get("/complaints/")
    ]);
    renderCategoryFilter();
    renderComplaints();
  } catch (err) {
    showMessage(err.message, true);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("filter-category").addEventListener("change", renderComplaints);
  loadAdminData();
});
