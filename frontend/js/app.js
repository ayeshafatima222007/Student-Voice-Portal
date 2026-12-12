// This file controls the pages and connects the HTML forms to the API.
let users = [];
let complaints = [];
let meetings = [];
let history = [];

function currentUser() {
  return users.find(user => user.id === Number(document.getElementById("current-user").value));
}
function staffUsers() {
  return users.filter(user => user.role.toUpperCase() !== "STUDENT");
}
function showMessage(message, isError = false) {
  const box = document.getElementById("global-message");
  box.textContent = message;
  box.className = isError ? "message error" : "message";
}
function userName(id) {
  const user = users.find(item => item.id === id);
  return user ? user.name : "Unknown";
}
function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, ch => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[ch]);
}

async function loadData() {
  try {
    [users, complaints, meetings, history] = await Promise.all([
      api.get("/users/"), api.get("/complaints/"), api.get("/meetings/"), api.get("/resolutions/")
    ]);
    fillUserDropdown();
    renderEverything();
  } catch (error) {
    showMessage(error.message + " Check that FastAPI and MySQL are running.", true);
  }
}

function fillUserDropdown() {
  const current = document.getElementById("current-user");
  current.innerHTML = users.map(user =>
    `<option value="${user.id}">${escapeHtml(user.name)} (${escapeHtml(user.role)})</option>`
  ).join("");
  current.addEventListener("change", renderMyComplaints);

  const staffOptions = staffUsers().map(user =>
    `<option value="${user.id}">${escapeHtml(user.name)} - ${escapeHtml(user.role)}</option>`
  ).join("");
  document.getElementById("meeting-assignee").innerHTML = staffOptions;
}

function setupTabs() {
  document.querySelectorAll(".tab").forEach(button => {
    button.addEventListener("click", () => {
      document.querySelectorAll(".tab").forEach(item => item.classList.remove("active"));
      document.querySelectorAll(".page").forEach(item => item.classList.remove("active"));
      button.classList.add("active");
      document.getElementById(button.dataset.page + "-page").classList.add("active");
      renderEverything();
    });
  });
}

function renderMyComplaints() {
  const student = currentUser();
  const mine = complaints.filter(item => item.user_id === student?.id);
  document.getElementById("my-complaints").innerHTML = mine.length
    ? mine.map(complaintCard).join("")
    : '<p class="empty">You have not submitted any complaints.</p>';
}

function complaintCard(item) {
  return `<article class="complaint-card">
    <h3>${escapeHtml(item.ref_id)} <span class="status ${escapeHtml(item.status)}">${escapeHtml(item.status)}</span></h3>
    <p>${escapeHtml(item.description)}</p>
    <div class="meta">Student: ${escapeHtml(item.student_name || "Anonymous")} · Assigned role: ${escapeHtml(item.assigned_role || "Not assigned")} · Staff: ${escapeHtml(item.assignee_name || "Not assigned")}</div>
  </article>`;
}

function renderManageComplaints() {
  const isAdmin = currentUser()?.role.toUpperCase() === "ADMIN";
  const isStaff = currentUser()?.role.toUpperCase() !== "STUDENT";
  document.getElementById("all-complaints").innerHTML = complaints.length
    ? complaints.map(item => `
      <article class="complaint-card">
        <h3>${escapeHtml(item.ref_id)} <span class="status ${escapeHtml(item.status)}">${escapeHtml(item.status)}</span></h3>
        <p>${escapeHtml(item.description)}</p>
        <div class="meta">Submitted by ${escapeHtml(item.student_name || "Anonymous")} · Assigned to ${escapeHtml(item.assignee_name || "Nobody")} (${escapeHtml(item.assigned_role || "Unassigned")})</div>
        ${isAdmin ? assignmentControls(item) : ""}
        ${isStaff ? resolutionControls(item) : ""}
      </article>
    `).join("")
    : '<p class="empty">No complaints found.</p>';
}

function assignmentControls(item) {
  const roles = [...new Set(staffUsers().map(user => user.role.toUpperCase()))];
  return `<div class="inline-form">
    <select id="role-${item.id}" onchange="updateStaffOptions(${item.id})">
      ${roles.map(role => `<option ${role === item.assigned_role ? "selected" : ""}>${escapeHtml(role)}</option>`).join("")}
    </select>
    <select id="staff-${item.id}">${staffOptionsForRole(item.assigned_role || roles[0])}</select>
    <button class="secondary" onclick="assignComplaint(${item.id})">Assign</button>
  </div>`;
}
function staffOptionsForRole(role) {
  return staffUsers().filter(user => user.role.toUpperCase() === String(role).toUpperCase())
    .map(user => `<option value="${user.id}">${escapeHtml(user.name)}</option>`).join("");
}
function updateStaffOptions(id) {
  const role = document.getElementById("role-" + id).value;
  document.getElementById("staff-" + id).innerHTML = staffOptionsForRole(role);
}

function resolutionControls(item) {
  if (item.status === "RESOLVED" || item.status === "REJECTED") return "";
  const isAssignedStaff = item.assignee_id === currentUser()?.id;
  if (!isAssignedStaff && currentUser()?.role.toUpperCase() !== "ADMIN") return "";
  const relatedMeetings = meetings.filter(meeting => meeting.complaint_id === item.id);
  return `<div class="inline-form">
    <input id="note-${item.id}" placeholder="Resolution note (required)">
    <select id="resolve-meeting-${item.id}">
      <option value="">Resolve without meeting</option>
      ${relatedMeetings.map(meeting => `<option value="${meeting.id}">Meeting #${meeting.id} - ${meeting.starts_at}</option>`).join("")}
    </select>
    <button class="primary" onclick="resolveComplaint(${item.id})">Resolve</button>
  </div>`;
}

async function assignComplaint(id) {
  try {
    const role = document.getElementById("role-" + id).value;
    const assigneeId = Number(document.getElementById("staff-" + id).value);
    await api.patch(`/complaints/${id}/assign`, { assigned_role: role, assignee_id: assigneeId });
    await loadData();
    showMessage("Complaint assigned successfully.");
  } catch (error) { showMessage(error.message, true); }
}

async function resolveComplaint(id) {
  try {
    const note = document.getElementById("note-" + id).value.trim();
    if (!note) { showMessage("Please enter a resolution note.", true); return; }
    const meetingValue = document.getElementById("resolve-meeting-" + id).value;
    await api.post(`/resolutions/${id}`, {
      resolver_id: currentUser().id,
      resolution_note: note,
      meeting_id: meetingValue ? Number(meetingValue) : null
    });
    await loadData();
    showMessage("Complaint resolved and history saved.");
  } catch (error) { showMessage(error.message, true); }
}

async function submitComplaint(event) {
  event.preventDefault();
  try {
    const student = currentUser();
    if (!student || student.role.toUpperCase() !== "STUDENT") {
      showMessage("Please select a student user before submitting a complaint.", true);
      return;
    }
    const description = document.getElementById("description").value.trim();
    await api.post("/complaints/", { user_id: student.id, description });
    event.target.reset();
    await loadData();
    showMessage("Complaint submitted successfully.");
  } catch (error) { showMessage(error.message, true); }
}

async function createMeeting(event) {
  event.preventDefault();
  try {
    const starts = document.getElementById("starts-at").value;
    const ends = document.getElementById("ends-at").value;
    if (new Date(ends) <= new Date(starts)) {
      showMessage("Meeting end time must be after start time.", true);
      return;
    }
    await api.post("/meetings/", {
      complaint_id: Number(document.getElementById("meeting-complaint").value),
      assignee_id: Number(document.getElementById("meeting-assignee").value),
      starts_at: new Date(starts).toISOString(),
      ends_at: new Date(ends).toISOString()
    });
    event.target.reset();
    await loadData();
    showMessage("Meeting scheduled successfully.");
  } catch (error) { showMessage(error.message, true); }
}

function renderMeetings() {
  document.getElementById("meeting-complaint").innerHTML = complaints.map(item =>
    `<option value="${item.id}">${escapeHtml(item.ref_id)} - ${escapeHtml(item.description.slice(0, 45))}</option>`
  ).join("");
  document.getElementById("meetings-list").innerHTML = meetings.length
    ? meetings.map(meeting => `<div class="history-item"><strong>Meeting #${meeting.id}</strong><p>${escapeHtml(complaints.find(c => c.id === meeting.complaint_id)?.ref_id || "Complaint")} · ${escapeHtml(meeting.starts_at)} to ${escapeHtml(meeting.ends_at)} · ${escapeHtml(userName(meeting.assignee_id))}</p></div>`).join("")
    : '<p class="empty">No meetings scheduled.</p>';
}

function renderHistory() {
  document.getElementById("history-list").innerHTML = history.length
    ? history.map(record => `<div class="history-item">
      <strong>Complaint #${record.complaint_id} resolved</strong>
      <p>${escapeHtml(record.resolution_note)}</p>
      <div class="meta">Student: ${escapeHtml(userName(record.std_id))} · Resolved by: ${escapeHtml(userName(record.resolver_id))} · Meeting: ${record.meeting_id ?? "No meeting"} </div>
    </div>`).join("")
    : '<p class="empty">No resolved complaints yet.</p>';
}

function renderEverything() {
  renderMyComplaints();
  renderManageComplaints();
  renderMeetings();
  renderHistory();
}

document.addEventListener("DOMContentLoaded", () => {
  setupTabs();
  document.getElementById("complaint-form").addEventListener("submit", submitComplaint);
  document.getElementById("meeting-form").addEventListener("submit", createMeeting);
  loadData();
});
