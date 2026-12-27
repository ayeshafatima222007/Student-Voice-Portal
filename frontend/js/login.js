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
  document.getElementById("user-nav").hidden = true;
  document.getElementById("login-panel").hidden = false;
  document.getElementById("account-panel").hidden = true;
  document.getElementById("password-panel").hidden = true;
}

// show the change password form and who is signed in
function showSignedIn(user) {
  currentUser = user;
  document.getElementById("user-name").textContent = user.name;
  document.getElementById("user-details").textContent = `${user.role} · ${user.email}`;
  // students see the short menu at the top, all admins see the side menu
  // with a temporary password there is no menu, because it must be changed first
  if (user.role !== "STUDENT" && !user.must_change_password) {
    document.getElementById("user-bar").hidden = true;
    drawAdminMenu(user.role);
  }
  document.getElementById("user-nav").hidden = user.role !== "STUDENT" || user.must_change_password;
  document.getElementById("login-panel").hidden = true;
  document.getElementById("account-panel").hidden = false;
  document.getElementById("first-time-note").hidden = !user.must_change_password;
  document.getElementById("password-panel").hidden = false;
}

// sign in and save the token
async function handleLogin(e) {
  e.preventDefault();
  // turn the button off while waiting: a second sign-in would stop the token of the first one
  const button = e.target.querySelector("button[type=submit]");
  button.disabled = true;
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
      button.disabled = false;
      showSignedIn(user);
    }
    else
    {
      goHome(user);
    }
  } catch (err) {
    button.disabled = false;
    showMessage(err.message, true);
  }
}

// save the new password
async function handlePasswordChange(e) {
  e.preventDefault();
  const wasTemporary = currentUser.must_change_password;
  // turn the button off while waiting: after the first click the old password is not right any more
  const button = e.target.querySelector("button[type=submit]");
  button.disabled = true;
  try {
    const user = await api.post("/auth/change-password", {
      email: currentUser.email,
      old_password: document.getElementById("old-password").value,
      new_password: document.getElementById("new-password").value
    });
    // the old token stopped working, so save the new one
    localStorage.setItem("token", user.auth_token);
    e.target.reset();
    // after the first sign-in, go on to the dashboard
    if (wasTemporary) {
      goHome(user);
      return;
    }
    button.disabled = false;
    showSignedIn(user);
    showMessage("Password changed.");
  } catch (err) {
    button.disabled = false;
    // the API says "Wrong email or password.", but this form has no email
    showMessage(err.status === 401 ? "Your current password is wrong." : err.message, true);
  }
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

// "Change password" links open login.html#password, everything else opens login.html
// a signed-in person goes to their dashboard, unless they want to change their password
// or still have to change a temporary one
function openRightPage(user) {
  const wantsPassword = window.location.hash === "#password";
  if (wantsPassword || user.must_change_password || !HOME_PAGES[user.role]) {
    showSignedIn(user);
  } else {
    goHome(user);
  }
}

// if a token is saved, check that it still works
async function checkSavedToken() {
  if (!localStorage.getItem("token")) {
    showSignedOut();
    return;
  }
  try {
    openRightPage(await apiRequest("/auth/me", { headers: tokenHeader() }));
  } catch (err) {
    showSignedOut();
    // the server is off or has a problem: keep the token, so the person is still signed in later
    if (!err.status || err.status >= 500) {
      showMessage(err.message, true);
      return;
    }
    localStorage.removeItem("token");
    showMessage(err.status === 401 ? "Your session has ended. Please sign in again." : err.message, true);
  }
}

// start the page
document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("login-form").addEventListener("submit", handleLogin);
  document.getElementById("password-form").addEventListener("submit", handlePasswordChange);
  document.getElementById("logout-button").addEventListener("click", handleLogout);
  checkSavedToken();
});