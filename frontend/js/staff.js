let users = [];
let assignedComplaints = [];
let staffMeetings = [];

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

function setupTabs() {
  document.querySelectorAll(".tab").forEach(btn => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab").forEach(b => b.classList.remove("active"));
      document.querySelectorAll(".tab-panel").forEach(p => p.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById(btn.dataset.tab + "-tab").classList.add("active");
    });
  });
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

  box.innerHTML = assignedComplaints.map(item => {
    const relatedMeetings = staffMeetings.filter(m => m.complaint_id === item.id);
    const defaultNotes = relatedMeetings.find(m => m.notes)?.notes || "";

    return `<article class="complaint-card">
      <h3>${escapeHtml(item.ref_id)} <span class="status ${escapeHtml(item.status)}">${escapeHtml(item.status)}</span></h3>
      <p>${escapeHtml(item.description)}</p>
      <div class="meta">Category: ${escapeHtml(item.category_name || "Uncategorized")} · Submitted by: ${escapeHtml(item.student_name || "Anonymous")} · Created: ${escapeHtml(item.created_at || "")}</div>
      <div class="inline-form">
        <input id="meeting-note-${item.id}" placeholder="Meeting notes" value="${escapeHtml(defaultNotes)}">
        <input id="res-note-${item.id}" placeholder="Resolution note (required)">
        <select id="res-status-${item.id}">
          <option value="RESOLVED">RESOLVED</option>
          <option value="REJECTED">REJECTED</option>
        </select>
        <select id="res-meeting-${item.id}">
          <option value="">No meeting</option>
          ${relatedMeetings.map(m => `<option value="${m.id}">Meeting #${m.id} (${escapeHtml(m.starts_at)})</option>`).join("")}
        </select>
        <button class="primary" onclick="saveResolution(${item.id})">Save Status</button>
      </div>
    </article>`;
  }).join("");
}

function renderMeetings() {
  const box = document.getElementById("meetings-list");
  if (!staffMeetings.length) {
    box.innerHTML = '<p class="empty">No meetings scheduled for this staff member.</p>';
    return;
  }

  const sorted = [...staffMeetings].sort((a, b) => new Date(a.starts_at) - new Date(b.starts_at));
  box.innerHTML = sorted.map(m => `
    <article class="complaint-card">
      <h3>Meeting #${m.id} · Complaint #${m.complaint_id}</h3>
      <div class="meta">Starts: ${escapeHtml(m.starts_at)} · Ends: ${escapeHtml(m.ends_at)}</div>
      <div class="inline-form">
        <input id="mnotes-${m.id}" placeholder="Add or update meeting notes..." value="${escapeHtml(m.notes || "")}">
        <button class="secondary" onclick="saveMeetingNotes(${m.id})">Save Notes</button>
      </div>
    </article>
  `).join("");
}

async function saveMeetingNotes(meetingId) {
  try {
    const notes = document.getElementById("mnotes-" + meetingId).value.trim();
    if (!notes) {
      showMessage("Enter meeting notes first.", true);
      return;
    }
    await api.patch(`/meetings/${meetingId}/notes`, { notes });
    await loadStaffData();
    showMessage("Meeting notes saved.");
  } catch (err) {
    showMessage(err.message, true);
  }
}

async function saveResolution(complaintId) {
  try {
    const meetingNotes = document.getElementById("meeting-note-" + complaintId).value.trim();
    const resNote = document.getElementById("res-note-" + complaintId).value.trim();
    const resStatus = document.getElementById("res-status-" + complaintId).value;
    const meetingVal = document.getElementById("res-meeting-" + complaintId).value;

    if (!resNote) {
      showMessage("Please enter a resolution note.", true);
      return;
    }

    if (meetingVal && meetingNotes) {
      await api.patch(`/meetings/${Number(meetingVal)}/notes`, { notes: meetingNotes });
    }

    await api.post(`/resolutions/${complaintId}`, {
      resolver_id: currentStaffId(),
      resolution_status: resStatus,
      resolution_note: meetingNotes ? `${resNote} | Meeting Notes: ${meetingNotes}` : resNote,
      meeting_id: meetingVal ? Number(meetingVal) : null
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
    [assignedComplaints, staffMeetings] = await Promise.all([
      api.get(`/complaints/?assignee_id=${staffId}`),
      api.get(`/meetings/?assignee_id=${staffId}`)
    ]);
    renderAssignedComplaints();
    renderMeetings();
  } catch (err) {
    showMessage(err.message, true);
  }
}

async function init() {
  setupTabs();
  users = await api.get("/users/");
  renderStaffDropdown();
  document.getElementById("staff-select").addEventListener("change", loadStaffData);
  await loadStaffData();
}

document.addEventListener("DOMContentLoaded", init);
