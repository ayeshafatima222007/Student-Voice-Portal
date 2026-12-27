// The top bar and the side menu of the super admin and the sub admins.
// To change the menu, change it here once and every page gets it.
// A page needs <header id="admin-bar"> and <aside id="admin-nav">, and this file after api.js.

// every link of the super admin: the page, its icon and its words
const ADMIN_MENU = [
  { title: "Complaints", links: [
    { page: "admin.html#overview", id: "overview-tab", icon: "icon-overview", text: "Overview" },
    { page: "admin.html#discipline", id: "discipline-tab", icon: "icon-complaint", text: "Discipline complaints" },
    { page: "analytics.html", icon: "icon-chart", text: "Analytics" },
    { page: "reports.html", icon: "icon-report", text: "Reports" },
    { page: "notifications.html", icon: "icon-bell", text: "Notifications" }
  ] },
  { title: "People", links: [
    { page: "users.html", icon: "icon-people", text: "Users" },
    { page: "accounts.html", icon: "icon-student", text: "Student accounts" },
    { page: "subadmins.html", icon: "icon-staff", text: "Sub admin accounts" }
  ] },
  { title: "Settings", links: [
    { page: "categories.html", icon: "icon-category", text: "Categories" },
    { page: "login.html#password", icon: "icon-lock", text: "Change password" }
  ] }
];

// the category of each sub admin, and how each role is written under the name
const SUB_ADMIN_CATEGORIES = { FOCAL: "Scholarship", GENERAL: "General", EXAM: "Exam" };
const MENU_ROLE_NAMES = { ADMIN: "Super admin", FOCAL: "Focal person", GENERAL: "General admin", EXAM: "Exam admin" };

// a sub admin has a shorter menu, with the name of their own category
function getMenu(role) {
  if (role === "ADMIN") {
    return ADMIN_MENU;
  }
  return [
    { title: "Complaints", links: [
      { page: "my-complaints.html#overview", id: "overview-tab", icon: "icon-overview", text: "Overview" },
      { page: "my-complaints.html#complaints", id: "complaints-tab", icon: "icon-complaint", text: SUB_ADMIN_CATEGORIES[role] + " complaints" },
      { page: "notifications.html", icon: "icon-bell", text: "Notifications" }
    ] },
    { title: "Settings", links: [
      { page: "login.html#password", icon: "icon-lock", text: "Change password" }
    ] }
  ];
}

// the drawings of the icons. A page shows one with <svg><use href="#icon-bell"/></svg>
const ADMIN_ICONS = `
  <svg class="admin-icon-list" aria-hidden="true">
    <symbol id="icon-list" viewBox="0 0 24 24"><path d="M9 6h11M9 12h11M9 18h11M4.500 6h.01M4.500 12h.01M4.500 18h.01"/></symbol>
    <symbol id="icon-menu" viewBox="0 0 24 24"><path d="M4 7h16M4 12h16M4 17h16"/></symbol>
    <symbol id="icon-overview" viewBox="0 0 24 24"><path d="M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z"/></symbol>
    <symbol id="icon-complaint" viewBox="0 0 24 24"><path d="M6 3h9l4 4v14H6zM9 11h7M9 15h7"/></symbol>
    <symbol id="icon-chart" viewBox="0 0 24 24"><path d="M4 20h16M7 16v-5M12 16V5M17 16V9"/></symbol>
    <symbol id="icon-report" viewBox="0 0 24 24"><path d="M12 4v11M8 11l4 4 4-4M5 20h14"/></symbol>
    <symbol id="icon-bell" viewBox="0 0 24 24"><path d="M6 17V11a6 6 0 0 1 12 0v6l1 1H5zM10 21h4"/></symbol>
    <symbol id="icon-people" viewBox="0 0 24 24"><path d="M9 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7zM3 20c0-4 3-6 6-6s6 2 6 6M16 4.5a3.5 3.5 0 0 1 0 6M18 14.5c2 .8 3 2.800 3 5.500"/></symbol>
    <symbol id="icon-student" viewBox="0 0 24 24"><path d="M2 9l10-5 10 5-10 5zM6 11.500V16c2 2.500 10 2.500 12 0v-4.500"/></symbol>
    <symbol id="icon-staff" viewBox="0 0 24 24"><path d="M12 11a3.500 3.500 0 1 0 0-7 3.500 3.500 0 0 0 0 7zM5 20c0-4 3-6 7-6s7 2 7 6"/></symbol>
    <symbol id="icon-category" viewBox="0 0 24 24"><path d="M4 4h8l8 8-8 8-8-8zM8 8h.01"/></symbol>
    <symbol id="icon-lock" viewBox="0 0 24 24"><path d="M5 11h14v9H5zM8 11V8a4 4 0 0 1 8 0v3"/></symbol>
    <symbol id="icon-clock" viewBox="0 0 24 24"><path d="M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 7v5l3 2"/></symbol>
    <symbol id="icon-search" viewBox="0 0 24 24"><path d="M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14zM16 16l4 4"/></symbol>
    <symbol id="icon-tick" viewBox="0 0 24 24"><path d="M5 12.500l4.500 4.500L19 7.500"/></symbol>
    <symbol id="icon-cross" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></symbol>
  </svg>`;

// one link of the side menu. The page that is open now is marked
function menuLink(link) {
  const isOpen = window.location.pathname.endsWith("/" + link.page.split("#")[0]);
  const id = link.id ? `id="${link.id}"` : "";
  const unread = link.page === "notifications.html" ? "&nbsp;<span data-unread></span>" : "";
  return `<a ${id} href="${link.page}" class="${isOpen ? "active" : ""}">
    <svg><use href="#${link.icon}"/></svg>${link.text}${unread}</a>`;
}

// draw the top bar and the side menu for this role
function drawAdminMenu(role) {
  const groups = getMenu(role);
  document.body.classList.add("admin-page");

  const allLinks = groups.flatMap(group => group.links);
  const openLink = allLinks.find(link => window.location.pathname.endsWith("/" + link.page.split("#")[0]));
  const bar = document.getElementById("admin-bar");
  bar.innerHTML = `${ADMIN_ICONS}
    <button id="menu-button" type="button" aria-label="Show or hide the menu"><svg><use href="#icon-menu"/></svg></button>
    <a class="home-brand" href="home.html"><img src="images/logo.png" alt="">Student Voice Portal</a>
    <span id="page-name">${openLink ? openLink.text : ""}</span>
    <a class="admin-bell" href="notifications.html" aria-label="Notifications"><svg><use href="#icon-bell"/></svg><span data-unread></span></a>`;
  bar.hidden = false;

  const menu = document.getElementById("admin-nav");
  menu.innerHTML = `
    <nav>${groups.map(group => `<p>${group.title}</p>${group.links.map(menuLink).join("")}`).join("")}</nav>
    <div id="admin-me" class="admin-me" hidden>
      <strong data-my-name></strong>
      <span>${MENU_ROLE_NAMES[role]}</span>
      <button id="menu-logout-button" type="button">Sign out</button>
    </div>`;
  menu.hidden = false;

  // laptop: the button hides the menu. Phone: the button shows it. style.css does the rest
  document.getElementById("menu-button").addEventListener("click", () => {
    document.body.classList.toggle("menu-changed");
  });
  document.getElementById("menu-logout-button").addEventListener("click", signOutAdmin);
  showAdminName(role);

  // pages that draw the menu late (after asking who is signed in) need the unread number now
  if (document.readyState !== "loading") {
    showUnreadCount();
  }
}

// write the super admin's name in the menu, and in every place marked with data-my-name
async function showAdminName(role) {
  if (!localStorage.getItem("token")) {
    return;
  }
  try {
    const user = await api.get("/auth/me");
    if (user.role !== role) {
      return;
    }
    document.querySelectorAll("[data-my-name]").forEach(place => {
      place.textContent = user.name;
    });
    document.getElementById("admin-me").hidden = false;
  } catch (err) {
    // the page itself already says what is wrong
  }
}

// sign out, and forget the token even if the API call fails
async function signOutAdmin() {
  try {
    await api.post("/auth/logout");
  } catch (err) {
    // nothing to do, the token is removed below anyway
  }
  localStorage.removeItem("token");
  window.location.href = "login.html";
}

// some pages have two tabs. A button with data-tab="list-section" opens the part with that id
function openTab(sectionId) {
  document.querySelectorAll("[data-tab]").forEach(button => {
    const isOpen = button.dataset.tab === sectionId;
    document.getElementById(button.dataset.tab).hidden = !isOpen;
    button.classList.toggle("active", isOpen);
    button.setAttribute("aria-pressed", isOpen);
  });
  window.scrollTo(0, 0);
}

document.querySelectorAll("[data-tab]").forEach(button => {
  button.addEventListener("click", () => openTab(button.dataset.tab));
});

// ----- lists of people: Users, Student accounts and Sub admin accounts -----

// "Zainab Fatima" becomes "ZF"
function initials(name) {
  return name.trim().split(/\s+/).slice(0, 2).map(word => word[0]).join("").toUpperCase();
}

// one person. The same HTML is used for both views, style.css changes only the look.
// details is the small grey line, status can be empty, buttons is ready HTML
function personCard(person, details, status, buttons) {
  return `
    <article class="complaint-card person">
      <span class="person-circle" aria-hidden="true">${escapeHtml(initials(person.name))}</span>
      <div class="person-name">
        <h3>${escapeHtml(person.name)}</h3>
        <div class="meta">${escapeHtml(details)}</div>
      </div>
      <div class="person-email"><span>Email</span>${escapeHtml(person.email || "No login yet")}</div>
      <div class="person-status">${status}</div>
      <div class="card-actions">${buttons}</div>
    </article>`;
}

// "lines" shows one person in each line, "big" shows three cards in a row.
// The choice is saved, so it stays the same on the next page
function showView(view) {
  localStorage.setItem("people-view", view);
  document.querySelectorAll(".person-list").forEach(list => {
    list.classList.toggle("as-lines", view === "lines");
  });
  document.querySelectorAll("[data-view]").forEach(button => {
    button.setAttribute("aria-pressed", button.dataset.view === view);
  });
}

document.querySelectorAll("[data-view]").forEach(button => {
  button.addEventListener("click", () => showView(button.dataset.view));
});
if (document.querySelector(".person-list")) {
  showView(localStorage.getItem("people-view") || "big");
}

// notifications.html, login.html and my-complaints.html are for more than one role,
// so they first ask who is signed in and then call drawAdminMenu() themselves
// The other pages with the class "admin-page" are the super admin's. The menu is drawn at once,
// because the page's own script may need its links, but nobody sees it until the role is checked
if (document.body.classList.contains("admin-page")) {
  drawAdminMenu("ADMIN");
  checkMenuRole();
}

// show the super admin's menu only to the super admin. A sub admin gets their own menu,
// and everyone else gets none
async function checkMenuRole() {
  const parts = [document.getElementById("admin-bar"), document.getElementById("admin-nav")];
  parts.forEach(part => {
    part.style.visibility = "hidden";
  });
  try {
    const user = await api.get("/auth/me");
    if (SUB_ADMIN_CATEGORIES[user.role]) {
      drawAdminMenu(user.role);
    } else if (user.role !== "ADMIN") {
      return;
    }
    parts.forEach(part => {
      part.style.visibility = "";
    });
  } catch (err) {
    // the page itself already says what is wrong
  }
}
