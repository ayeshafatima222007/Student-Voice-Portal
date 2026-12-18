let users = [];
let assignedComplaints = [];
let resolutionHistory = [];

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

function currentStaffId() {
  return Number(document.getElementById("staff-select").value);
}

function renderStaffDropdown() {
  const staff = users.filter(u => !["STUDENT", "ADMIN"].includes(u.role.toUpperCase()));
  const list = staff.length ? staff : users.filter(u => u.role.toUpperCase() !== "STUDENT");
  document.getElementById("staff-select").innerHTML = list
    .map(u => `<option value="${u.id}">${escapeHtml(u.name)} (${escapeHtml(u.role)})</option>`)
    .join("");
}

function renderAssignedComplaints() {
  const box = document.getElementById("assigned-complaints");
  if (!assignedComplaints.length) {
    box.innerHTML = '<p class="empty">No complaints assigned to this staff member.</p>';
    return;
  }

  const search = document.getElementById("filter-search").value.trim().toLowerCase();
  const status = document.getElementById("filter-status").value;
  const filtered = assignedComplaints.filter(item =>
    (!status || item.status === status) &&
    `${item.ref_id} ${item.description}`.toLowerCase().includes(search)
  );
  if (!filtered.length) {
    box.innerHTML = '<p class="empty">No complaints match your search.</p>';
    return;
  }

  box.innerHTML = filtered.map(item => {
    return `<article class="complaint-card">
      <h3>${escapeHtml(item.ref_id)} <span class="status ${escapeHtml(item.status)}">${escapeHtml(item.status)}</span></h3>
      <p>${escapeHtml(item.description)}</p>
      <div class="meta">Category: ${escapeHtml(item.category_name || "Uncategorized")} · Submitted by: ${escapeHtml(item.student_name || "Anonymous")} · Created: ${escapeHtml(item.created_at || "")}</div>
      ${renderHistory(item.id)}
      ${["RESOLVED", "REJECTED"].includes(item.status) ? "" : `
      ${item.status === "IN_REVIEW" ? "" : `<div class="card-actions"><button class="secondary" onclick="startReview(${item.id})">Start Review</button></div>`}
      <div class="inline-form">
        <input id="res-note-${item.id}" placeholder="Resolution note (required)">
        <select id="res-status-${item.id}">
          <option value="RESOLVED">RESOLVED</option>
          <option value="REJECTED">REJECTED</option>
        </select>
        <button class="primary" onclick="saveResolution(${item.id})">Save Status</button>
      </div>`}
    </article>`;
  }).join("");
}

// past decisions saved for one complaint
function renderHistory(complaintId) {
  return resolutionHistory
    .filter(h => h.complaint_id === complaintId)
    .map(h => `<div class="meta">${escapeHtml(h.resolution_status)} on ${escapeHtml(h.created_at || "")}: ${escapeHtml(h.resolution_note)}</div>`)
    .join("");
}

async function startReview(complaintId) {
  try {
    await api.patch(`/complaints/${complaintId}/status`, { status: "IN_REVIEW" });
    await loadStaffData();
    showMessage("Complaint is now in review.");
  } catch (err) {
    showMessage(err.message, true);
  }
}

async function saveResolution(complaintId) {
  try {
    const resNote = document.getElementById("res-note-" + complaintId).value.trim();
    const resStatus = document.getElementById("res-status-" + complaintId).value;

    if (!resNote) {
      showMessage("Please enter a resolution note.", true);
      return;
    }

    await api.post(`/resolutions/${complaintId}`, {
      resolver_id: currentStaffId(),
      resolution_status: resStatus,
      resolution_note: resNote
    });

    await loadStaffData();
    showMessage(`Complaint marked as ${resStatus}.`);
  } catch (err) {
    showMessage(err.message, true);
  }
}

async function loadStaffData() {
  try {
    const staffId = currentStaffId();
    [assignedComplaints, resolutionHistory] = await Promise.all([
      api.get(`/complaints/?assignee_id=${staffId}`),
      api.get("/resolutions/")
    ]);
    renderAssignedComplaints();
  } catch (err) {
    showMessage(err.message, true);
  }
}


async function init() {
  users = await api.get("/users/");
  renderStaffDropdown();
  document.getElementById("staff-select").addEventListener("change", loadStaffData);
  document.getElementById("filter-search").addEventListener("input", renderAssignedComplaints);
  document.getElementById("filter-status").addEventListener("change", renderAssignedComplaints);
  await loadStaffData();
}

document.addEventListener("DOMContentLoaded", init);
