let categories = [];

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

// show every category with a box for its description
function renderCategories() {
  document.getElementById("categories-list").innerHTML = categories.map(c => `
    <article class="complaint-card category">
      <h3>${escapeHtml(c.name)}</h3>
      <form class="form" onsubmit="saveDescription(event, ${c.id})">
        <label>
          Description
          <textarea id="description-${c.id}" rows="2" required minlength="3" maxlength="500">${escapeHtml(c.description)}</textarea>
        </label>
        <button class="primary" type="submit">Save description</button>
      </form>
    </article>
  `).join("");
}

// get the categories from the API
async function loadCategories() {
  categories = await api.get("/complaints/categories");
  renderCategories();
}

// save the new description of one category
async function saveDescription(e, id) {
  e.preventDefault();
  const description = document.getElementById(`description-${id}`).value.trim();
  if (description.length < 3) {
    showMessage("Write at least 3 characters.", true);
    window.scrollTo(0, 0);
    return;
  }
  try {
    const saved = await api.patch(`/categories/${id}`, { description });
    document.getElementById(`description-${id}`).value = saved.description;
    showMessage(`Description of ${saved.name} saved.`);
  } catch (err) {
    showMessage(err.message, true);
  }
  window.scrollTo(0, 0);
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
      showMessage("Only the super admin can manage categories.", true);
      return;
    }
    document.getElementById("admin-view").hidden = false;
    await loadCategories();
  } catch (err) {
    // nobody is signed in, or the session has ended
    if (err.status === 401) {
      window.location.href = "login.html";
      return;
    }
    showMessage(err.message, true);
  }
}

document.addEventListener("DOMContentLoaded", startPage);
