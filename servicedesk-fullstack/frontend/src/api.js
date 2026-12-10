const BASE = import.meta.env.VITE_API_URL || "/api";

export const getToken = () => localStorage.getItem("token");
export const setToken = (t) => (t ? localStorage.setItem("token", t) : localStorage.removeItem("token"));

async function request(path, { method = "GET", body, form } = {}) {
  const headers = {};
  if (getToken()) headers.Authorization = `Token ${getToken()}`;
  let payload;
  if (form) payload = form;
  else if (body !== undefined) {
    headers["Content-Type"] = "application/json";
    payload = JSON.stringify(body);
  }
  const res = await fetch(BASE + path, { method, headers, body: payload });
  if (res.status === 401 && getToken()) {
    setToken(null);
    window.location.assign("/login");
  }
  if (!res.ok) {
    let data = {};
    try { data = await res.json(); } catch { /* non-JSON error */ }
    const msg = data.detail || Object.entries(data).map(([k, v]) => `${k}: ${[].concat(v).join(" ")}`).join(" ");
    throw new Error(msg || res.statusText);
  }
  return res;
}

export const api = {
  get: async (p) => (await request(p)).json(),
  post: async (p, body) => { const r = await request(p, { method: "POST", body }); return r.status === 204 ? null : r.json(); },
  postForm: async (p, form) => (await request(p, { method: "POST", form })).json(),
  download: async (p, filename) => {
    const blob = await (await request(p)).blob();
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = filename;
    a.click();
    URL.revokeObjectURL(a.href);
  },
};

export const fmt = (d) =>
  d ? new Date(d).toLocaleString([], { day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit" }) : "–";
