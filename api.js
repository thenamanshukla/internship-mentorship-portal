/* ============================================================
   api.js talks to the Flask backend (backend/app.py).
   Change API_BASE if you deploy the backend elsewhere.
============================================================ */

const API_BASE = 'http://localhost:5000';

function getToken() {
  return localStorage.getItem('ih_token');
}

function getUser() {
  try { return JSON.parse(localStorage.getItem('ih_user') || 'null'); }
  catch { return null; }
}

function setSession(token, user) {
  localStorage.setItem('ih_token', token);
  localStorage.setItem('ih_user', JSON.stringify(user));
}

function clearSession() {
  localStorage.removeItem('ih_token');
  localStorage.removeItem('ih_user');
}

async function request(path, { method = 'GET', body = null, auth = false } = {}) {
  const headers = { 'Content-Type': 'application/json' };
  if (auth) {
    const t = getToken();
    if (t) headers['Authorization'] = 'Bearer ' + t;
  }
  const res = await fetch(API_BASE + path, {
    method,
    headers,
    body: body ? JSON.stringify(body) : null,
  });
  let data = {};
  try { data = await res.json(); } catch { /* empty body */ }
  if (!res.ok) {
    const msg = (data && (data.error?.message || data.error || data.message)) || `Request failed (${res.status})`;
    throw new Error(msg);
  }
  return data;
}

const api = {
  isLoggedIn: () => !!getToken(),
  currentUser: getUser,
  logout: clearSession,

  async register({ name, email, password, role }) {
    return request('/register', { method: 'POST', body: { name, email, password, role } });
  },

  async login(email, password) {
    const data = await request('/login', { method: 'POST', body: { email, password } });
    if (data.success && data.token) setSession(data.token, data.user);
    return data;
  },

  async platformStats() {
    return request('/platform-stats');
  },

  async internships() {
    return request('/internships');
  },

  async createInternship(payload) {
    return request('/internships', { method: 'POST', body: payload, auth: true });
  },

  async apply(internshipId) {
    return request('/apply', { method: 'POST', body: { internship_id: internshipId }, auth: true });
  },

  async myApplications() {
    return request('/applications', { auth: true });
  },

  async student(id) {
    return request(`/students/${id}`, { auth: true });
  },

  async studentSkills(id) {
    return request(`/students/${id}/skills`, { auth: true });
  },
};
