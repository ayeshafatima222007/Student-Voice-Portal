const API_URL = "http://127.0.0.1:8000/api";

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
    throw new Error(errorText(data.detail) || "Something went wrong with the API.");
  }
  return data;
}

const api = {
  get(path) { return apiRequest(path); },
  post(path, body) { return apiRequest(path, { method: "POST", body: JSON.stringify(body) }); },
  patch(path, body) { return apiRequest(path, { method: "PATCH", body: JSON.stringify(body) }); }
};
