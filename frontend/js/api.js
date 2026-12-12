const API_URL = "http://127.0.0.1:8000/api";

async function apiRequest(path, options = {}) {
  const response = await fetch(API_URL + path, {
    ...options,
    headers: { "Content-Type": "application/json", ...options.headers }
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail || "Something went wrong with the API.");
  }
  return data;
}

const api = {
  get(path) { return apiRequest(path); },
  post(path, body) { return apiRequest(path, { method: "POST", body: JSON.stringify(body) }); },
  patch(path, body) { return apiRequest(path, { method: "PATCH", body: JSON.stringify(body) }); }
};
