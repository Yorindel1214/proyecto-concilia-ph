// Cliente de la API de CONCILIA PH. El token JWT se guarda en localStorage.
const BASE = import.meta.env.VITE_API_URL || "";

const TOKEN_KEY = "concilia_token";
export const getToken = () => localStorage.getItem(TOKEN_KEY);
export const setToken = (t) => localStorage.setItem(TOKEN_KEY, t);
export const clearToken = () => localStorage.removeItem(TOKEN_KEY);

async function req(path, { method = "GET", body, form } = {}) {
  const headers = {};
  const token = getToken();
  if (token) headers["Authorization"] = `Bearer ${token}`;
  let payload;
  if (form) {
    payload = new URLSearchParams(form);
    headers["Content-Type"] = "application/x-www-form-urlencoded";
  } else if (body) {
    payload = JSON.stringify(body);
    headers["Content-Type"] = "application/json";
  }
  const resp = await fetch(`${BASE}/api${path}`, { method, headers, body: payload });
  if (!resp.ok) {
    let detail = `Error ${resp.status}`;
    try {
      const data = await resp.json();
      if (data.detail) detail = data.detail;
    } catch (_) {}
    const err = new Error(detail);
    err.status = resp.status;
    throw err;
  }
  if (resp.status === 204) return null;
  return resp.json();
}

export const api = {
  login: (email, password) =>
    req("/auth/login", { method: "POST", form: { username: email, password } }),
  me: () => req("/auth/me"),
  unidades: () => req("/datos-base/unidades"),
  inmobiliarias: () => req("/datos-base/inmobiliarias"),
  proveedores: () => req("/datos-base/proveedores"),
  ejecutarConciliacion: () => req("/conciliacion/ejecutar", { method: "POST" }),
  conciliacion: () => req("/conciliacion"),
  bandeja: () => req("/bandeja"),
  asignar: (movId, destino, recordar) =>
    req(`/bandeja/${movId}/asignar`, { method: "POST", body: { destino, recordar } }),
  cartera: () => req("/cartera"),
  estadoCuenta: (numero) => req(`/cartera/${numero}`),
  miCuenta: () => req("/cartera/mi-cuenta"),
};

export const fmt = (n) =>
  (n < 0 ? "-" : "") + "$" + Math.abs(n).toLocaleString("es-CO");
