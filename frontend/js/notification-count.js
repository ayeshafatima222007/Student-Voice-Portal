// Member 5 (Luqman): shows the number of unread notifications next to the
// "Notifications" link in the menu, for example "Notifications (3)".
// Every page with that link loads this file after api.js.

async function showUnreadCount() {
  const places = document.querySelectorAll("[data-unread]");
  if (places.length === 0 || !localStorage.getItem("token")) {
    return;
  }
  try {
    const data = await api.get("/notifications");
    places.forEach(place => {
      place.textContent = data.unread > 0 ? `(${data.unread})` : "";
    });
  } catch (err) {
    // not signed in: the page itself already says so
  }
}

document.addEventListener("DOMContentLoaded", () => {
  showUnreadCount();
  // check again every 30 seconds, but only while the tab is open in front of the person
  setInterval(() => {
    if (document.visibilityState === "visible") {
      showUnreadCount();
    }
  }, 30000);
});
