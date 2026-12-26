// Member 5 (Luqman): the reports page for the super admin.
// 1. The super admin picks a date range and a category.
// 2. We ask the API for the complaints and show them in a table.
// 3. The page can be printed, or downloaded as a CSV file that opens in Excel.

const STATUS_NAMES = { PENDING: "Pending", IN_REVIEW: "In Review", RESOLVED: "Resolved", REJECTED: "Rejected" };

// the last report that was shown, used by the download button
let lastReport = null;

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

// a date as YYYY-MM-DD, the format the date boxes and the API use
function toDateText(d) {
  const month = String(d.getMonth() + 1).padStart(2, "0");
  const day = String(d.getDate()).padStart(2, "0");
  return `${d.getFullYear()}-${month}-${day}`;
}

// fill the category dropdown
async function loadCategories() {
  const categories = await api.get("/complaints/categories");
  document.getElementById("report-category").innerHTML += categories
    .map(c => `<option value="${c.id}">${escapeHtml(c.name)}</option>`)
    .join("");
}

// draw the report: a title, a short summary and one table row for each complaint
function renderReport(report) {
  const category = report.category_name || "All categories";
  document.getElementById("report-title").textContent =
    `Complaints from ${report.start} to ${report.end} · ${category}`;

  const counts = Object.keys(STATUS_NAMES).map(s => `${STATUS_NAMES[s]}: ${report.by_status[s]}`).join(" · ");
  document.getElementById("report-summary").textContent = `Total: ${report.total} · ${counts}`;

  const rows = report.complaints.map(c => `<tr>
    <td>${escapeHtml(c.ref_id)}</td>
    <td>${escapeHtml(formatDate(c.created_at))}</td>
    <td>${escapeHtml(c.category_name || "No category")}</td>
    <td>${escapeHtml(c.student_name || "Deleted student")}</td>
    <td>${escapeHtml(c.description)}</td>
    <td>${STATUS_NAMES[c.status] || escapeHtml(c.status)}</td>
    <td>${escapeHtml(c.assignee_name || "")}</td>
    <td>${escapeHtml(c.resolution_note || "")}</td>
  </tr>`).join("");

  document.getElementById("report-table").innerHTML = `
    <table class="data-table report-table">
      <tr><th>Ref ID</th><th>Sent on</th><th>Category</th><th>Student</th><th>Complaint</th><th>Status</th><th>Handled by</th><th>Resolution note</th></tr>
      ${rows || '<tr><td colspan="8">No complaints in this time.</td></tr>'}
    </table>`;
  document.getElementById("report-result").hidden = false;
}

// ask the API for the report
async function showReport(e) {
  e.preventDefault();
  const start = document.getElementById("start-date").value;
  const end = document.getElementById("end-date").value;
  const category = document.getElementById("report-category").value;
  if (start > end) {
    showMessage("The start date must be before the end date.", true);
    return;
  }
  let address = `/reports?start=${start}&end=${end}`;
  if (category) {
    address += `&category_id=${category}`;
  }
  try {
    lastReport = await api.get(address);
    showMessage("");
    renderReport(lastReport);
  } catch (err) {
    showMessage(err.message, true);
  }
}

// one CSV cell: wrap it in quotes and double any quote inside.
// A cell that starts with = + - or @ could run as a formula in Excel, so we put ' in front of it.
function csvCell(value) {
  let text = String(value ?? "");
  if (/^[=+\-@\t\r]/.test(text)) {
    text = "'" + text;
  }
  return '"' + text.replace(/"/g, '""') + '"';
}

// build the CSV file from the last report and download it
function downloadCsv() {
  if (!lastReport) {
    return;
  }
  const header = ["Ref ID", "Sent on", "Category", "Student", "Complaint", "Status", "Handled by", "Resolution note"];
  const lines = [header.map(csvCell).join(",")];
  for (const c of lastReport.complaints) {
    lines.push([
      c.ref_id,
      formatDate(c.created_at),
      c.category_name || "No category",
      c.student_name || "Deleted student",
      c.description,
      STATUS_NAMES[c.status] || c.status,
      c.assignee_name || "",
      c.resolution_note || ""
    ].map(csvCell).join(","));
  }
  // "\ufeff" at the start tells Excel the file is UTF-8, so Urdu text shows correctly
  const file = new Blob(["\ufeff" + lines.join("\r\n")], { type: "text/csv;charset=utf-8" });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(file);
  link.download = `complaints-${lastReport.start}-to-${lastReport.end}.csv`;
  link.click();
  URL.revokeObjectURL(link.href);
}

// only the signed-in super admin may use this page
async function startPage() {
  try {
    const user = await api.get("/auth/me");
    if (user.role !== "ADMIN") {
      showMessage("Only the super admin can make reports.", true);
      return;
    }
    await loadCategories();
    // start with this month: from the 1st until today
    const today = new Date();
    document.getElementById("start-date").value = toDateText(new Date(today.getFullYear(), today.getMonth(), 1));
    document.getElementById("end-date").value = toDateText(today);
    document.getElementById("admin-view").hidden = false;
    document.getElementById("report-form").addEventListener("submit", showReport);
  } catch (err) {
    showMessage(err.message + " Open 'Change password' and sign in as the super admin.", true);
  }
}

document.addEventListener("DOMContentLoaded", startPage);
