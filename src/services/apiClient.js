const baseUrl = (import.meta.env?.VITE_API_BASE_URL || '/api').replace(/\/$/, '');

function cookie(name) {
  return document.cookie.split('; ').find((part) => part.startsWith(`${name}=`))?.slice(name.length + 1) || '';
}

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

export async function ensureCsrf() {
  if (!cookie('pm_csrf')) await fetch(`${baseUrl}/auth/csrf`, { credentials: 'same-origin' });
  return cookie('pm_csrf');
}

export async function request(path, options = {}) {
  const method = options.method || 'GET';
  const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) };
  if (!['GET', 'HEAD'].includes(method.toUpperCase())) {
    headers['X-CSRF-Token'] = await ensureCsrf();
  }
  const response = await fetch(`${baseUrl}${path}`, { ...options, method, headers, credentials: 'same-origin' });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new ApiError(data.error || `Request failed (${response.status})`, response.status);
  return data;
}

export const apiConfig = { baseUrl, mode: import.meta.env?.VITE_DATA_MODE || 'api' };

export async function currentUser() {
  try { return (await request('/auth/me')).user; }
  catch (err) { if (err.status === 401) return null; throw err; }
}

export async function login(email, password) {
  return (await request('/auth/login', { method: 'POST', body: JSON.stringify({ email, password }) })).user;
}

export async function register(payload) {
  return (await request('/auth/register', { method: 'POST', body: JSON.stringify(payload) })).user;
}

export async function logout() {
  await request('/auth/logout', { method: 'POST', body: '{}' }).catch(() => {});
}
