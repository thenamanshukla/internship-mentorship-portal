/* ============================================================
   main.js, shared across pages.
   Handles: nav auth state, internship rendering, toasts, mobile menu.
   Data comes from the Flask backend via api.js. If the backend is
   unreachable, a small sample set is shown so the UI still renders.
============================================================ */

/* No sample data. Empty database shows an empty state. */
const SAMPLE_INTERNSHIPS = [];

const ICONS = {
  pin: '<svg class="icon-sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>',
};

function formatStipend(s) {
  if (!s) return 'Unpaid';
  const str = String(s).trim();
  if (/^[₹$€£]/.test(str) || /\/(mo|month|yr|week)/i.test(str)) return str;
  if (/^\d+$/.test(str)) return '$' + Number(str).toLocaleString();
  return str;
}

function initials(text) {
  return (text || '?')
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map(w => w[0])
    .join('')
    .toUpperCase();
}

/* ── Toast ── */
function toast(message, type = '') {
  let el = document.getElementById('toast');
  if (!el) {
    el = document.createElement('div');
    el.id = 'toast';
    el.className = 'toast';
    document.body.appendChild(el);
  }
  el.className = 'toast ' + type;
  el.textContent = message;
  requestAnimationFrame(() => el.classList.add('show'));
  clearTimeout(el._t);
  el._t = setTimeout(() => el.classList.remove('show'), 3200);
}

/* ── Render internship cards ── */
function internshipCard(job) {
  const skills = job.skills || [];
  const skillTags = skills.map(s => `<span class="tag tag-green">${s}</span>`).join('');
  const durationTag = job.duration ? `<span class="tag tag-amber">${job.duration}</span>` : '';
  const location = job.location || (job.deadline ? `Apply by ${job.deadline}` : 'Location TBD');
  return `
    <div class="intern-card">
      <div class="intern-card-top">
        <div class="company-logo-box">${initials(job.company_name)}</div>
        <div class="intern-stipend">${formatStipend(job.stipend)}</div>
      </div>
      <div class="intern-title">${job.title}</div>
      <div class="intern-company">${job.company_name}${job.role ? ', ' + job.role : ''}</div>
      <div class="intern-tags">${skillTags}${durationTag}</div>
      <div class="intern-footer">
        <span class="intern-location">${ICONS.pin} ${location}</span>
        <button class="intern-apply" data-id="${job.internship_id}">Apply</button>
      </div>
    </div>`;
}

function renderInternships(list, containerId) {
  const container = document.getElementById(containerId);
  if (!container) return;
  if (!list.length) {
    container.innerHTML = '<div class="empty-state">No internships posted yet. Check back soon.</div>';
    return;
  }
  container.innerHTML = list.map(internshipCard).join('');
  container.querySelectorAll('.intern-apply').forEach(btn => {
    btn.addEventListener('click', () => applyToInternship(parseInt(btn.dataset.id, 10), btn));
  });
}

async function applyToInternship(id, btn) {
  if (!api.isLoggedIn()) {
    window.location.href = 'login.html';
    return;
  }
  const user = api.currentUser();
  if (user && user.role !== 'student') {
    toast('Only student accounts can apply to internships.', 'error');
    return;
  }
  if (btn) { btn.disabled = true; btn.textContent = 'Applying...'; }
  try {
    const res = await api.apply(id);
    if (res.success) {
      if (btn) btn.textContent = 'Applied';
      toast('Application submitted. Track it in your dashboard.', 'success');
    } else {
      if (btn) { btn.disabled = false; btn.textContent = 'Apply'; }
      toast(res.message || 'Could not apply.', 'error');
    }
  } catch (err) {
    if (btn) { btn.disabled = false; btn.textContent = 'Apply'; }
    toast(err.message, 'error');
  }
}

/* Load internships from backend, fall back to samples. */
async function loadInternships(containerId, limit) {
  const container = document.getElementById(containerId);
  if (!container) return;
  container.innerHTML = '<div class="empty-state">Loading internships…</div>';
  let list;
  try {
    list = await api.internships();
    if (!Array.isArray(list)) list = [];
  } catch {
    list = [];
  }
  window._allInternships = list;
  renderInternships(limit ? list.slice(0, limit) : list, containerId);
}

/* ── Stat numbers (static, no animation) ── */
function animateCounters() {
  document.querySelectorAll('.stat-num[data-target]').forEach(el => {
    const target = parseInt(el.getAttribute('data-target'), 10) || 0;
    el.textContent = target.toLocaleString() + (target >= 100 ? '+' : '');
  });
}

/* ── Navbar auth state ── */
function updateNavForAuth() {
  const user = api.currentUser();
  if (!user) return;
  const loginBtn = document.querySelector('[data-nav="login"]');
  const signupBtn = document.querySelector('[data-nav="register"]');
  if (loginBtn) {
    loginBtn.textContent = 'Dashboard';
    loginBtn.setAttribute('href', 'dashboard.html');
  }
  if (signupBtn) {
    signupBtn.textContent = (user.name || 'Account').split(' ')[0];
    signupBtn.setAttribute('href', 'dashboard.html');
  }
}

function toggleMenu() {
  const menu = document.getElementById('mobileMenu');
  if (menu) menu.classList.toggle('open');
}

document.addEventListener('DOMContentLoaded', () => {
  animateCounters();
  updateNavForAuth();
  if (document.getElementById('featuredInternships')) loadInternships('featuredInternships', 6);

  const hamburger = document.querySelector('.hamburger');
  if (hamburger) hamburger.addEventListener('click', toggleMenu);
});
