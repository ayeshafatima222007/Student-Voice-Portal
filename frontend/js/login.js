// the page each role should open after signing in
const HOME_PAGES = {
  STUDENT: "index.html",
  ADMIN: "admin.html",
  FOCAL: "my-complaints.html",
  GENERAL: "my-complaints.html",
  EXAM: "my-complaints.html"
};

// open the page for this person's role
function goHome(user) {
  window.location.href = HOME_PAGES[user.role] || "login.html";
}

let currentUser = null;

// show a message at the top of the page
function showMessage(msg, isError = false) {
  const el = document.getElementById("global-message");
  el.textContent = msg;
  el.className = isError ? "message error" : "message";
}

// the header that tells the API who is signed in
function tokenHeader() {
  return { token: localStorage.getItem("token") || "" };
}

// show only the sign-in box
function showSignedOut() {
  currentUser = null;
  document.getElementById("admin-nav").hidden = true;
  document.getElementById("login-panel").hidden = false;
  document.getElementById("account-panel").hidden = true;
  document.getElementById("password-panel").hidden = true;
}

// show the signed-in person, and ask for a new password if needed
function showSignedIn(user) {
  currentUser = user;
  document.getElementById("user-name").textContent = user.name;
  document.getElementById("user-details").textContent = `${user.role} · ${user.email}`;
    document.getElementById("home-link").href = HOME_PAGES[user.role] || "login.html";
  document.getElementById("accounts-link").hidden = user.role !== "ADMIN";
    document.getElementById("subadmins-link").hidden = user.role !== "ADMIN";
  // the super admin sees the same links here as on every other admin page
  document.getElementById("admin-nav").hidden = user.role !== "ADMIN" || user.must_change_password;
  document.getElementById("login-panel").hidden = true;
  document.getElementById("account-panel").hidden = false;
  document.getElementById("first-time-note").hidden = !user.must_change_password;
  document.getElementById("password-panel").hidden = !user.must_change_password;
}

// sign in and save the token
async function handleLogin(e) {
  e.preventDefault();
  try {
    const user = await api.post("/auth/login", {
      email: document.getElementById("login-email").value.trim(),
      password: document.getElementById("login-password").value
    });
        localStorage.setItem("token", user.auth_token);
    e.target.reset();
    showMessage("");
    if (user.must_change_password) 
    {
      showSignedIn(user);
    }
    else
    {
      goHome(user);
    }
  } catch (err) {
    showMessage(err.message, true);
  }
}

// save the new password
async function handlePasswordChange(e) {
  e.preventDefault();
  try {
    const user = await api.post("/auth/change-password", {
      email: currentUser.email,
      old_password: document.getElementById("old-password").value,
      new_password: document.getElementById("new-password").value
    });
    // the old token stopped working, so save the new one
    localStorage.setItem("token", user.auth_token);
    e.target.reset();
    showSignedIn(user);
    showMessage("Password changed.");
  } catch (err) {
    showMessage(err.message, true);
  }
}

// open the change password box
function openPasswordPanel() {
  document.getElementById("password-panel").hidden = false;
}

// close the box without changing anything
function closePasswordPanel() {
  document.getElementById("password-form").reset();
  document.getElementById("password-panel").hidden = true;
}

// sign out and forget the token
async function handleLogout() {
  try {
    await apiRequest("/auth/logout", { method: "POST", headers: tokenHeader() });
  } catch (err) {
    // the token is removed below anyway
  }
  localStorage.removeItem("token");
  document.getElementById("password-form").reset();
  showSignedOut();
  showMessage("Signed out.");
}

// if a token is saved, check that it still works
async function checkSavedToken() {
  if (!localStorage.getItem("token")) {
    showSignedOut();
    return;
  }
  try {
    showSignedIn(await apiRequest("/auth/me", { headers: tokenHeader() }));
  } catch (err) {
    localStorage.removeItem("token");
    showSignedOut();
  }
}

// start the page
document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("login-form").addEventListener("submit", handleLogin);
  document.getElementById("password-form").addEventListener("submit", handlePasswordChange);
  document.getElementById("change-button").addEventListener("click", openPasswordPanel);
  document.getElementById("later-button").addEventListener("click", closePasswordPanel);
  document.getElementById("logout-button").addEventListener("click", handleLogout);
  checkSavedToken();
});