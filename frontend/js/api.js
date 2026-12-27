const API_URL = "http://127.0.0.1:8000/api";

// The browser's Back button can show a page exactly as it was left, for example with the list
// of a person who has signed out. If someone signed in or out since then, load the page again.
const tokenAtStart = localStorage.getItem("token");
window.addEventListener("pageshow", (event) => {
  if (event.persisted && localStorage.getItem("token") !== tokenAtStart) {
    window.location.reload();
  }
});

// FastAPI sends a text for our own errors, and a list for a field that failed its check
function errorText(detail) {
  if (Array.isArray(detail)) {
    const first = detail[0] || {};
    return String(first.msg || "").replace(/^Value error, /, "");
  }
  return detail;
}

async function apiRequest(path, options = {}) {
  // send the saved token so the API knows who is signed in
  const token = localStorage.getItem("token");
  const tokenHeader = token ? { "token": token } : {};
  let response;
  try {
    response = await fetch(API_URL + path, {
      ...options,
      headers: { "Content-Type": "application/json", ...tokenHeader, ...options.headers }
    });
  } catch (err) {
    // the backend is off or the network is down
    throw new Error("Cannot reach the server. Check your connection and try again.");
  }
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const error = new Error(errorText(data.detail) || "Something went wrong with the API.");
    // the number of the answer, for example 401 when the person is not signed in.
    // It is empty when the server could not be reached
    error.status = response.status;
    throw error;
  }
  return data;
}

const api = {
  get(path) { return apiRequest(path); },
  post(path, body) { return apiRequest(path, { method: "POST", body: JSON.stringify(body) }); },
  patch(path, body) { return apiRequest(path, { method: "PATCH", body: JSON.stringify(body) }); }
};
