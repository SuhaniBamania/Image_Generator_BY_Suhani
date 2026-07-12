const API_BASE = process.env.REACT_APP_API_BASE || "http://localhost:5000/api";

async function handleResponse(res) {
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      message = data.error || message;
    } catch (_) {
      // ignore JSON parse failure, use default message
    }
    throw new Error(message);
  }
  return res.json();
}

export async function fetchStyles() {
  const res = await fetch(`${API_BASE}/styles`);
  return handleResponse(res);
}

export async function generateImage(payload) {
  const res = await fetch(`${API_BASE}/generate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return handleResponse(res);
}

export async function fetchGallery(limit = 50) {
  const res = await fetch(`${API_BASE}/gallery?limit=${limit}`);
  return handleResponse(res);
}

export function imageUrl(path) {
  const base = API_BASE.replace(/\/api$/, "");
  return `${base}${path}`;
}

export async function deleteImage(imageId) {
  const res = await fetch(`${API_BASE}/image/${imageId}`, { method: "DELETE" });
  return handleResponse(res);
}
