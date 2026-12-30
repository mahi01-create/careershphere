/* =============================================
   CAREERSPHERE - script.js
============================================= */
'use strict';

const State = {
  user: null, token: null,
  init() {
    try {
      const saved = localStorage.getItem('cgs_user');
      const token = localStorage.getItem('cgs_token');
      if (saved && token) { this.user = JSON.parse(saved); this.token = token; }
    } catch (_) {}
  },
  save(user, token) {
    this.user = user; this.token = token;
    localStorage.setItem('cgs_user', JSON.stringify(user));
    localStorage.setItem('cgs_token', token);
  },
  clear() {
    this.user = null; this.token = null;
    localStorage.removeItem('cgs_user');
    localStorage.removeItem('cgs_token');
  },
  isLoggedIn() { return !!this.token; }
};

/* Apply saved/preferred theme as early as possible to avoid flash */
(function initThemeEarly() {
  try {
    const saved = localStorage.getItem('cs_theme');
    const prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
    document.documentElement.setAttribute('data-theme', saved || (prefersDark ? 'dark' : 'light'));
  } catch (_) {}
})();

function toggleTheme() {
  const current = document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
  const next = current === 'dark' ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', next);
  try { localStorage.setItem('cs_theme', next); } catch (_) {}
  document.querySelectorAll('.theme-toggle i').forEach(icon => {
    icon.className = next === 'dark' ? 'fas fa-sun' : 'fas fa-moon';
  });
}

async function api(endpoint, body = {}, method = 'POST') {
  const opts = { method, headers: { 'Content-Type': 'application/json' } };
  if (State.token) opts.headers['Authorization'] = `Bearer ${State.token}`;
  if (method !== 'GET') opts.body = JSON.stringify(body);
  try {
    const res = await fetch(endpoint, opts);
    const isAuthEndpoint = endpoint === '/login' || endpoint === '/register';
    if (res.status === 401 && !isAuthEndpoint && State.token) {
      State.clear();
      window.location.href = '/login.html?expired=1';
      return { ok: false, error: 'Session expired.' };
    }
    let data;
    try { data = await res.json(); } catch (_) { data = {}; }
    if (!res.ok) throw new Error(data.detail || data.message || `Server error (${res.status})`);
    return { ok: true, data };
  } catch (err) {
    return { ok: false, error: err instanceof TypeError ? 'Cannot reach server.' : err.message };
  }
}

function buildNavbar() {
  const loggedIn = State.isLoggedIn();
  const user = State.user;
  const page = window.location.pathname.split('/').pop() || 'index.html';
  const guestLinks = `
    <a href="/index.html"   class="nav-link ${page==='index.html'  ?'active':''}">Home</a>
    <a href="/modules.html" class="nav-link ${page==='modules.html'?'active':''}">Modules</a>
    <a href="/about.html"   class="nav-link ${page==='about.html'  ?'active':''}">About</a>
    <a href="/contact.html" class="nav-link ${page==='contact.html'?'active':''}">Contact</a>`;
  const authLinks = `
    <a href="/dashboard.html" class="nav-link ${page==='dashboard.html'?'active':''}">Dashboard</a>
    <a href="/modules.html"   class="nav-link ${page==='modules.html'  ?'active':''}">Modules</a>
    <a href="/reports.html"   class="nav-link ${page==='reports.html'  ?'active':''}">Reports</a>
    <a href="/profile.html"   class="nav-link ${page==='profile.html'  ?'active':''}">Profile</a>`;
  const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
  const themeBtn = `<button type="button" onclick="toggleTheme()" class="theme-toggle" title="Toggle dark/light mode" aria-label="Toggle theme"><i class="fas fa-${isDark ? 'sun' : 'moon'}"></i></button>`;
  const guestActions = `
    ${themeBtn}
    <a href="/login.html"    class="btn btn-outline btn-sm">Login</a>
    <a href="/register.html" class="btn btn-primary btn-sm">Register</a>`;
  const authActions = `
    ${themeBtn}
    <span style="font-size:.85rem;color:var(--gray-500);margin-right:4px">Hi, ${escapeHtml(user?.name?.split(' ')[0] || 'Student')}</span>
    <button onclick="logout()" class="btn btn-outline btn-sm">Logout</button>`;
  const mobileActions = loggedIn
    ? `<button onclick="logout()" class="btn btn-outline btn-sm btn-full">Logout</button>`
    : `<a href="/login.html"    class="btn btn-outline btn-sm btn-full">Login</a>
       <a href="/register.html" class="btn btn-primary btn-sm btn-full">Register</a>`;
  return `
  <nav class="navbar">
    <div class="container navbar-inner">
      <a href="/index.html" class="navbar-brand">
        <div class="brand-icon"><i class="fas fa-graduation-cap"></i></div>
        Career<span>Sphere</span>
      </a>
      <div class="navbar-nav">${loggedIn ? authLinks : guestLinks}</div>
      <div class="navbar-actions">${loggedIn ? authActions : guestActions}</div>
      <button class="hamburger" id="hamburger" aria-label="Menu">
        <span></span><span></span><span></span>
      </button>
    </div>
    <div class="mobile-nav" id="mobile-nav">
      ${loggedIn ? authLinks : guestLinks}
      <div style="margin-top:8px;display:flex;flex-direction:column;gap:8px">${mobileActions}</div>
    </div>
  </nav>`;
}

function buildFooter() {
  return `
  <footer>
    <div class="container">
      <div class="footer-top">
        <div class="footer-brand">
          <div class="brand-name">
            <div style="width:32px;height:32px;background:var(--blue-mid);border-radius:8px;display:flex;align-items:center;justify-content:center;color:#fff;font-size:.9rem">
              <i class="fas fa-graduation-cap"></i>
            </div>
            CareerSphere
          </div>
          <p>Empowering students across India to make informed decisions about their education and career path through AI-powered guidance.</p>
        </div>
        <div class="footer-col">
          <h4>Navigation</h4>
          <a href="/index.html">Home</a>
          <a href="/about.html">About</a>
          <a href="/contact.html">Contact</a>
          <a href="/modules.html">Modules</a>
          <a href="/login.html">Login</a>
        </div>
        <div class="footer-col">
          <h4>Modules</h4>
          <a href="/career-recommendation.html">Career Recommendation</a>
          <a href="/stream-selector.html">Stream Selector</a>
          <a href="/degree-finder.html">Degree Finder</a>
          <a href="/chatbot.html">AI Chatbot</a>
        </div>
      </div>
      <div class="footer-bottom">
        <span>© 2025 CareerSphere. All rights reserved.</span>
        <div class="footer-socials">
          <a href="#"><i class="fab fa-twitter"></i></a>
          <a href="#"><i class="fab fa-linkedin-in"></i></a>
          <a href="#"><i class="fab fa-instagram"></i></a>
          <a href="#"><i class="fab fa-github"></i></a>
        </div>
      </div>
    </div>
  </footer>`;
}

document.addEventListener('DOMContentLoaded', () => {
  State.init();
  const navPlaceholder = document.getElementById('navbar-placeholder');
  if (navPlaceholder) navPlaceholder.outerHTML = buildNavbar();
  const ftPlaceholder = document.getElementById('footer-placeholder');
  if (ftPlaceholder) ftPlaceholder.outerHTML = buildFooter();
  const hamburger = document.getElementById('hamburger');
  const mobileNav = document.getElementById('mobile-nav');
  if (hamburger && mobileNav) {
    hamburger.addEventListener('click', () => {
      hamburger.classList.toggle('open');
      mobileNav.classList.toggle('open');
    });
  }
  const loader = document.getElementById('page-loader');
  if (loader) {
    loader.classList.add('hidden');
    setTimeout(() => loader.remove(), 300);
  }
  const page = window.location.pathname.split('/').pop() || 'index.html';
  initUiEnhancements(page);
  const initFns = {
    'login.html': initLogin,
    'register.html': initRegister,
    'dashboard.html': initDashboard,
    'profile.html': initProfile,
    'career-recommendation.html': initCareerRec,
    'stream-selector.html': initStreamSelector,
    'degree-finder.html': initDegreeFinder,
    'chatbot.html': initChatbot,
    'contact.html': initContact,
  };
  if (initFns[page]) initFns[page]();
});

function initUiEnhancements(page) {
  // Scroll progress bar
  const bar = document.createElement('div');
  bar.id = 'scroll-progress';
  document.body.appendChild(bar);

  // Back-to-top button
  const topBtn = document.createElement('button');
  topBtn.id = 'back-to-top';
  topBtn.type = 'button';
  topBtn.title = 'Back to top';
  topBtn.setAttribute('aria-label', 'Back to top');
  topBtn.innerHTML = '<i class="fas fa-arrow-up"></i>';
  topBtn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
  document.body.appendChild(topBtn);

  // Floating AI Assistant button (everywhere except chatbot page)
  if (page !== 'chatbot.html') {
    const fab = document.createElement('a');
    fab.href = '/chatbot.html';
    fab.className = 'chat-fab';
    fab.setAttribute('aria-label', 'Open AI Career Assistant');
    fab.innerHTML = '<i class="fas fa-robot"></i><span>Ask AI</span>';
    document.body.appendChild(fab);
  }

  // Passive scroll handler for progress bar & back-to-top
  let ticking = false;
  const onScroll = () => {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(() => {
      const scrollTop = window.scrollY || document.documentElement.scrollTop;
      const docHeight = Math.max(document.documentElement.scrollHeight - window.innerHeight, 1);
      bar.style.width = `${Math.min(100, (scrollTop / docHeight) * 100)}%`;
      topBtn.classList.toggle('show', scrollTop > 320);
      ticking = false;
    });
  };
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // Lightweight scroll-reveal animation
  const targets = document.querySelectorAll('.feature-card, .module-card, .mod-card, .stat-card, .dash-card, .info-card, .contact-info-card, .contact-form-card');
  if (targets.length && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.08, rootMargin: '0px 0px -24px 0px' });
    targets.forEach((el, idx) => {
      el.classList.add('reveal');
      el.style.transitionDelay = `${Math.min(idx % 6, 4) * 45}ms`;
      io.observe(el);
    });
  }
}

function escapeHtml(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function requireAuth(redirectTo = '/login.html') {
  if (!State.isLoggedIn()) {
    const dest = window.location.pathname + window.location.search;
    if (dest && dest !== '/login.html') sessionStorage.setItem('cgs_redirect', dest);
    window.location.href = redirectTo;
    return false;
  }
  return true;
}

function logout() { State.clear(); window.location.href = '/index.html'; }

function showAlert(id, msg, type = 'info') {
  const el = document.getElementById(id);
  if (!el) return;
  el.className = `alert alert-${type} show`;
  el.innerHTML = `<i class="fas fa-${type==='success'?'check-circle':type==='danger'?'exclamation-circle':'info-circle'}"></i> ${escapeHtml(msg)}`;
  if (type === 'success') setTimeout(() => el.classList.remove('show'), 4000);
}

function setLoading(btn, loading, text = '') {
  if (!btn) return;
  if (loading && !btn.dataset.original) btn.dataset.original = btn.innerHTML;
  btn.disabled = loading;
  btn.innerHTML = loading
    ? `<span class="spinner"></span> ${escapeHtml(text || 'Please wait...')}`
    : (btn.dataset.original || text || 'Submit');
  if (!loading) btn.dataset.original = '';
}

function setText(id, val) { const el = document.getElementById(id); if (el) el.textContent = val; }
function fillInput(id, val) { const el = document.getElementById(id); if (el) el.value = val; }
function formatDate(str) {
  if (!str) return '';
  try { return new Date(str).toLocaleDateString('en-IN', { day:'numeric', month:'short', year:'numeric' }); }
  catch { return str; }
}

/* LOGIN */
function initLogin() {
  if (State.isLoggedIn()) { window.location.href = '/dashboard.html'; return; }
  const params = new URLSearchParams(window.location.search);
  if (params.get('expired') === '1') showAlert('login-alert', 'Your session has expired. Please sign in again.', 'info');
  const form = document.getElementById('login-form');
  if (!form) return;
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = form.querySelector('[type=submit]');
    const email = form.email.value.trim();
    const pwd = form.password.value;
    if (!email || !pwd) { showAlert('login-alert', 'Please enter your email and password.', 'danger'); return; }
    setLoading(btn, true, 'Signing in...');
    const result = await api('/login', { email, password: pwd });
    setLoading(btn, false);
    if (result.ok) {
      const d = result.data;
      State.save(d.user || { name: d.name || email, email }, d.access_token || d.token);
      const dest = sessionStorage.getItem('cgs_redirect') || '/dashboard.html';
      sessionStorage.removeItem('cgs_redirect');
      window.location.href = dest;
    } else {
      showAlert('login-alert', result.error || 'Invalid credentials. Please try again.', 'danger');
    }
  });
}

/* REGISTER */
function initRegister() {
  if (State.isLoggedIn()) { window.location.href = '/dashboard.html'; return; }
  const form = document.getElementById('register-form');
  if (!form) return;
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = form.querySelector('[type=submit]');
    const name = form.full_name?.value.trim() || form.name?.value.trim();
    const email = form.email.value.trim();
    const pwd = form.password.value;
    const cpwd = form.confirm_password?.value || form.cpassword?.value;
    if (!name || !email || !pwd) { showAlert('reg-alert', 'Please fill in all required fields.', 'danger'); return; }
    if (pwd.length < 6) { showAlert('reg-alert', 'Password must be at least 6 characters.', 'danger'); return; }
    if (cpwd && pwd !== cpwd) { showAlert('reg-alert', 'Passwords do not match.', 'danger'); return; }
    setLoading(btn, true, 'Creating account...');
    const result = await api('/register', { name, email, password: pwd });
    setLoading(btn, false);
    if (result.ok) {
      showAlert('reg-alert', 'Account created! Redirecting to login...', 'success');
      setTimeout(() => window.location.href = '/login.html', 1400);
    } else {
      showAlert('reg-alert', result.error || 'Registration failed. Please try again.', 'danger');
    }
  });
}

/* DASHBOARD */
async function initDashboard() {
  if (!requireAuth()) return;
  const nameEl = document.getElementById('dash-user-name');
  if (nameEl) nameEl.textContent = State.user?.name || 'Student';
  const result = await api('/dashboard', { user_id: State.user?.id, email: State.user?.email });
  if (result.ok) {
    const d = result.data;
    setText('dash-modules-used', d.modules_used ?? 0);
    setText('dash-reports-count', d.reports_count ?? 0);
    setText('dash-career-recs', d.career_recommendations ?? 0);
    setText('dash-streak', d.streak ?? 0);
    const actEl = document.getElementById('recent-activity');
    if (actEl && d.recent_activity?.length) {
      actEl.innerHTML = d.recent_activity.map(a => `
        <div class="activity-item">
          <div class="activity-dot"></div>
          <div>
            <div class="activity-text">${escapeHtml(a.action || a.text || a)}</div>
            <div class="activity-time">${escapeHtml(a.time || '')}</div>
          </div>
        </div>`).join('');
    }
  }
}

/* PROFILE */
function initProfile() {
  if (!requireAuth()) return;
  const user = State.user || {};
  fillInput('profile-name', user.name || '');
  fillInput('profile-email', user.email || '');
  fillInput('interests', user.interests || '');
  fillInput('grade', localStorage.getItem('cs_grade') || '');
  const avatarEl = document.getElementById('profile-avatar-text');
  if (avatarEl) avatarEl.textContent = (user.name || 'S')[0].toUpperCase();
  const displayName = document.getElementById('profile-display-name');
  if (displayName) displayName.textContent = user.name || 'Student';
  const displayEmail = document.getElementById('profile-display-email');
  if (displayEmail) displayEmail.textContent = user.email || '';

  const form = document.getElementById('profile-form');
  if (form) {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const btn = form.querySelector('[type=submit]');
      const name = form.profile_name?.value.trim() || '';
      const interests = form.interests?.value.trim() || '';
      const grade = form.grade?.value || '';
      setLoading(btn, true, 'Saving...');
      const res = await api('/profile', { name, interests }, 'PUT');
      setLoading(btn, false);
      if (res.ok) {
        const updated = res.data.user || { ...State.user, name, interests };
        State.save(updated, State.token);
        if (grade) localStorage.setItem('cs_grade', grade);
        if (avatarEl) avatarEl.textContent = (updated.name || 'S')[0].toUpperCase();
        if (displayName) displayName.textContent = updated.name || 'Student';
        showAlert('profile-alert', 'Profile updated successfully!', 'success');
      } else {
        showAlert('profile-alert', res.error || 'Failed to update profile.', 'danger');
      }
    });
  }

  const pwdForm = document.getElementById('password-form');
  if (pwdForm) {
    pwdForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const btn = pwdForm.querySelector('[type=submit]');
      const current_password = pwdForm.current_password?.value || '';
      const new_password = pwdForm.new_password?.value || '';
      const confirm_password = pwdForm.confirm_password?.value || '';
      if (!current_password || !new_password) {
        showAlert('profile-alert', 'Please enter current and new password.', 'danger');
        return;
      }
      if (new_password !== confirm_password) {
        showAlert('profile-alert', 'New passwords do not match.', 'danger');
        return;
      }
      setLoading(btn, true, 'Updating...');
      const res = await api('/change-password', { current_password, new_password }, 'POST');
      setLoading(btn, false);
      if (res.ok) {
        pwdForm.reset();
        showAlert('profile-alert', 'Password updated successfully!', 'success');
      } else {
        showAlert('profile-alert', res.error || 'Could not update password.', 'danger');
      }
    });
  }
}

/* CAREER RECOMMENDATION */
function initCareerRec() {
  const form = document.getElementById('career-rec-form');
  const result = document.getElementById('career-result');
  if (!form) return;

  const careerFallback = {
    mathematics: [
      { title: 'Data Scientist', description: 'Analyse large datasets to find insights using Python, statistics, and machine learning.', skills: ['Python','Statistics','ML'], entrance_exams: ['JEE Main','CUET'] },
      { title: 'Actuary', description: 'Use maths and statistics to assess financial risks in insurance and finance sectors.', skills: ['Statistics','Risk Analysis','Excel'], entrance_exams: ['IAI Actuarial Exams'] },
      { title: 'Financial Analyst', description: 'Evaluate financial data to guide business investment decisions and corporate strategy.', skills: ['Accounting','Finance','Excel'], entrance_exams: ['CFA','CA Foundation'] },
      { title: 'Software Engineer', description: 'Design, build and maintain software applications across web, mobile and enterprise.', skills: ['Programming','DSA','Problem Solving'], entrance_exams: ['JEE Main','BITSAT'] }
    ],
    science: [
      { title: 'Medical Doctor (MBBS)', description: 'Diagnose and treat patients; specialise in surgery, medicine or other healthcare fields.', skills: ['Biology','Chemistry','Patient Care'], entrance_exams: ['NEET UG'] },
      { title: 'Research Scientist', description: 'Conduct experiments to advance knowledge in physics, chemistry, or biology.', skills: ['Research','Lab Work','Analysis'], entrance_exams: ['CUET','IIT JAM'] },
      { title: 'Biomedical Engineer', description: 'Combine engineering and medicine to design healthcare devices and equipment.', skills: ['Engineering','Biology','Electronics'], entrance_exams: ['JEE Main','NEET'] },
      { title: 'Pharmacist', description: 'Dispense medications and counsel patients on safe pharmaceutical use.', skills: ['Chemistry','Biology','Healthcare'], entrance_exams: ['GPAT','NEET'] }
    ],
    commerce: [
      { title: 'Chartered Accountant', description: 'Manage financial accounts, audit firms, and provide expert tax and financial advice.', skills: ['Accounting','Taxation','Finance'], entrance_exams: ['CA Foundation','CUET'] },
      { title: 'Business Analyst', description: 'Bridge IT and business by identifying needs and recommending data-driven solutions.', skills: ['Analysis','Communication','Excel'], entrance_exams: ['CAT','CUET'] },
      { title: 'Investment Banker', description: 'Help companies raise capital, manage mergers, and advise on financial transactions.', skills: ['Finance','Valuation','Excel'], entrance_exams: ['CAT','GMAT'] },
      { title: 'Marketing Manager', description: 'Plan and execute campaigns to promote products and grow brand awareness.', skills: ['Marketing','Creativity','Analytics'], entrance_exams: ['CAT','XAT'] }
    ],
    arts: [
      { title: 'Journalist', description: 'Research and report news stories across print, digital, radio, or television media.', skills: ['Writing','Communication','Research'], entrance_exams: ['CUET','IIMC Entrance'] },
      { title: 'Psychologist', description: 'Study human behaviour and mental processes to help people overcome emotional challenges.', skills: ['Empathy','Counseling','Analysis'], entrance_exams: ['CUET','University Exams'] },
      { title: 'Graphic Designer', description: 'Create visual content for brands, websites, advertisements, and digital platforms.', skills: ['Creativity','Photoshop','Illustration'], entrance_exams: ['NID DAT','NIFT'] },
      { title: 'Social Worker', description: 'Support individuals and communities to improve social functioning and well-being.', skills: ['Empathy','Communication','Counseling'], entrance_exams: ['CUET','University Exams'] }
    ],
    technology: [
      { title: 'AI / ML Engineer', description: 'Build artificial intelligence and machine learning systems for modern applications.', skills: ['Python','TensorFlow','Maths'], entrance_exams: ['JEE Main','BITSAT'] },
      { title: 'Cybersecurity Analyst', description: 'Protect computer systems and networks from cyber attacks and data breaches.', skills: ['Networking','Ethical Hacking','Security'], entrance_exams: ['JEE Main','CUET'] },
      { title: 'Web Developer', description: 'Design and build websites and web applications for businesses and individuals.', skills: ['HTML','CSS','JavaScript'], entrance_exams: ['JEE Main','CUET'] },
      { title: 'Cloud Architect', description: 'Design and manage cloud computing infrastructure for organisations.', skills: ['AWS','DevOps','Networking'], entrance_exams: ['JEE Main','GATE'] }
    ],
    biology: [
      { title: 'Doctor (MBBS)', description: 'Diagnose illnesses, prescribe treatments, and care for patients in hospitals.', skills: ['Medicine','Biology','Patient Care'], entrance_exams: ['NEET UG'] },
      { title: 'Biologist / Researcher', description: 'Study living organisms and their environment through scientific research.', skills: ['Lab Skills','Research','Analysis'], entrance_exams: ['CUET','IIT JAM'] },
      { title: 'Dietitian', description: 'Advise individuals on healthy eating and nutrition to improve health outcomes.', skills: ['Nutrition','Biology','Counseling'], entrance_exams: ['CUET','University Exams'] },
      { title: 'Dentist (BDS)', description: 'Diagnose and treat dental problems and promote oral health care.', skills: ['Biology','Surgery','Patient Care'], entrance_exams: ['NEET UG'] }
    ]
  };

  function getFallback(subjects, interests) {
    const key = ((subjects || '') + ' ' + (interests || '')).toLowerCase();
    if (key.includes('math')) return careerFallback.mathematics;
    if (key.includes('bio')) return careerFallback.biology;
    if (key.includes('tech') || key.includes('computer') || key.includes('it')) return careerFallback.technology;
    if (key.includes('commerce') || key.includes('account') || key.includes('business')) return careerFallback.commerce;
    if (key.includes('art') || key.includes('history') || key.includes('english')) return careerFallback.arts;
    if (key.includes('science') || key.includes('physics') || key.includes('chem')) return careerFallback.science;
    return [careerFallback.mathematics[0], careerFallback.science[0], careerFallback.technology[0], careerFallback.commerce[0]];
  }

  function renderCareers(careers) {
    if (!result) return;
    result.classList.add('show');
    result.innerHTML = `
      <h3><i class="fas fa-star" style="color:var(--amber)"></i> Recommended Careers for You</h3>
      ${careers.map(c => `
        <div class="career-result-item">
          <h4>${escapeHtml(c.title || c.name || '')}</h4>
          <p>${escapeHtml(c.description || c.desc || '')}</p>
          ${c.skills && c.skills.length
            ? '<div class="tags">' + c.skills.map(s => '<span class="tag">' + escapeHtml(s) + '</span>').join('') + '</div>'
            : ''}
          ${c.entrance_exams && c.entrance_exams.length
            ? '<p style="margin-top:8px;font-size:.8rem;color:var(--gray-400)"><i class="fas fa-file-alt"></i> Exams: ' + escapeHtml(c.entrance_exams.join(', ')) + '</p>'
            : ''}
        </div>`).join('')}`;
  }

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = form.querySelector('[type=submit]');
    const interests = form.interests?.value.trim();
    const skills = form.skills?.value.trim();
    const grade = form.grade?.value;
    const subjects = form.subjects?.value.trim();

    setLoading(btn, true, 'Analyzing...');
    const res = await api('/recommend-career', { interests, skills, grade, subjects });
    setLoading(btn, false);

    if (subjects) localStorage.setItem('cs_subject', subjects);
    if (interests) localStorage.setItem('cs_interests', interests);
    if (skills) localStorage.setItem('cs_skills', skills);
    if (grade) localStorage.setItem('cs_grade', grade);
    if (State.isLoggedIn()) {
      api('/reports/save', { subject: subjects || undefined, interests: interests || undefined, skills: skills || undefined, grade: grade || undefined });
    }

    if (res.ok) {
      const careers = res.data.careers || res.data.recommendations || [];
      renderCareers(careers.length ? careers : getFallback(subjects, interests));
    } else {
      renderCareers(getFallback(subjects, interests));
    }
  });
}

/* STREAM SELECTOR */
function initStreamSelector() {
  const questions = [
    { q: 'Which subject do you enjoy the most?', opts: ['Mathematics and Physics','Accounts and Economics','Biology and Life Sciences','History and Literature'] },
    { q: 'What type of work excites you?', opts: ['Building and Engineering','Managing businesses and finances','Helping and healing people','Creating and expressing ideas'] },
    { q: 'Which career appeals to you most?', opts: ['Engineer / Scientist','Doctor / Pharmacist','CA / Banker / Economist','Artist / Writer / Journalist'] },
    { q: 'How do you prefer to learn?', opts: ['Through experiments and logic','Through memorization and facts','Through numbers and data','Through creativity and stories'] },
    { q: 'Which board result are you planning around?', opts: ['After 10th (Stream selection)','After 12th Science','After 12th Commerce','After 12th Arts'] },
  ];
  const streamFallback = {
    Science:  { stream:'Science',  description:'Best for analytical minds. Opens doors to engineering, medicine, technology, and research.', subjects:['Physics','Chemistry','Mathematics','Biology','Computer Science'], career_opportunities:['Engineer','Doctor','Scientist','Pharmacist','Data Analyst'], confidence: 87 },
    Commerce: { stream:'Commerce', description:'Ideal for business-minded individuals. Leads to finance, accounting, and management.',       subjects:['Accountancy','Business Studies','Economics','Mathematics','Entrepreneurship'], career_opportunities:['CA','Business Analyst','Banker','MBA Graduate','Economist'], confidence: 84 },
    Arts:     { stream:'Arts',     description:'Best for creative minds. Opens paths in humanities, social sciences, and creative fields.',  subjects:['History','Political Science','Psychology','Sociology','Literature'], career_opportunities:['Lawyer','Psychologist','Journalist','Designer','Teacher'], confidence: 82 }
  };
  function getStream(answers) {
    let s=0,c=0,a=0;
    answers.forEach((v,i)=>{
      if(i===0){if(v===0||v===2)s++;else if(v===1)c++;else a++;}
      else if(i===1){if(v===0||v===2)s++;else if(v===1)c++;else a++;}
      else if(i===2){if(v===0||v===1)s++;else if(v===2)c++;else a++;}
      else if(i===3){if(v===0)s++;else if(v===2)c++;else a++;}
      else if(i===4){if(v===1)s++;else if(v===2)c++;else if(v===3)a++;}
    });
    if(c>=s&&c>=a) return 'Commerce';
    if(a>s&&a>c)   return 'Arts';
    return 'Science';
  }
  let current = 0; const answers = [];
  const qEl = document.getElementById('quiz-question');
  const optsEl = document.getElementById('quiz-options');
  const prevBtn = document.getElementById('quiz-prev');
  const nextBtn = document.getElementById('quiz-next');
  const progFill = document.getElementById('prog-fill');
  const progText = document.getElementById('prog-text');
  const resultEl = document.getElementById('stream-result');

  function renderQ() {
    const q = questions[current]; if (!q || !qEl) return;
    qEl.textContent = q.q;
    optsEl.innerHTML = q.opts.map((o,i)=>`
      <label class="quiz-option ${answers[current]===i?'selected':''}">
        <input type="radio" name="qopt" value="${i}" ${answers[current]===i?'checked':''}>${escapeHtml(o)}
      </label>`).join('');
    optsEl.querySelectorAll('.quiz-option').forEach(el => {
      el.addEventListener('click', () => {
        answers[current] = parseInt(el.querySelector('input').value, 10);
        optsEl.querySelectorAll('.quiz-option').forEach(x => x.classList.remove('selected'));
        el.classList.add('selected');
      });
    });
    const pct = Math.round((current / questions.length) * 100);
    if (progFill) progFill.style.width = pct + '%';
    if (progText) progText.textContent = `Question ${current + 1} of ${questions.length}`;
    const progPct = document.getElementById('prog-pct');
    if (progPct) progPct.textContent = pct + '%';
    if (prevBtn) prevBtn.disabled = current === 0;
    if (nextBtn) nextBtn.innerHTML = current === questions.length - 1 ? 'Get Result' : 'Next <i class="fas fa-chevron-right"></i>';
  }

  function showResult(d) {
    const stream = d.stream || d.recommended_stream || 'Science';
    localStorage.setItem('cs_stream', stream);
    localStorage.setItem('cs_quiz_answers', JSON.stringify(answers));
    if (State.isLoggedIn()) {
      api('/reports/save', { stream, confidence: d.confidence || 85 });
    }
    const quizContainer = document.getElementById('quiz-container');
    if (quizContainer) quizContainer.style.display = 'none';
    if (resultEl) resultEl.classList.add('show');
    const streamEl = document.getElementById('stream-name');
    const descEl = document.getElementById('stream-desc');
    const subEl = document.getElementById('stream-subjects');
    const carEl = document.getElementById('stream-careers');
    if (streamEl) streamEl.textContent = stream;
    if (descEl) descEl.textContent = d.description || d.reason || 'This stream aligns best with your interests.';
    if (subEl && d.subjects?.length) subEl.innerHTML = d.subjects.map(s => `<li>${escapeHtml(s)}</li>`).join('');
    if (carEl && d.career_opportunities?.length) carEl.innerHTML = d.career_opportunities.map(c => `<span class="tag">${escapeHtml(c)}</span>`).join('');
  }

  if (nextBtn) nextBtn.addEventListener('click', async () => {
    if (answers[current] === undefined) { showToast('Please select an answer.', 'danger'); return; }
    if (current < questions.length - 1) { current++; renderQ(); }
    else {
      nextBtn.disabled = true;
      nextBtn.innerHTML = '<span class="spinner"></span> Analyzing...';
      const res = await api('/select-stream', { answers });
      nextBtn.disabled = false; nextBtn.textContent = 'Get Result';
      if (res.ok && res.data?.stream) showResult(res.data);
      else showResult(streamFallback[getStream(answers)]);
    }
  });
  if (prevBtn) prevBtn.addEventListener('click', () => { if (current > 0) { current--; renderQ(); } });
  renderQ();
}

/* DEGREE FINDER */
async function initDegreeFinder() {
  const searchInput = document.getElementById('degree-search');
  const submitBtn = document.getElementById('degree-search-btn');
  const grid = document.getElementById('degree-grid');
  const fallbackDegrees = [
    {name:'B.Tech (Computer Science)',description:'Bachelor of Technology in Computer Science — software development, algorithms, and computing systems.',duration:'4 Years',fee_range:'₹4–15 Lakhs',entrance_exams:['JEE Main','JEE Advanced','BITSAT']},
    {name:'MBBS',description:'Bachelor of Medicine and Surgery — primary medical degree for becoming a doctor.',duration:'5.5 Years',fee_range:'₹5–80 Lakhs',entrance_exams:['NEET UG']},
    {name:'B.Com (Hons)',description:'Bachelor of Commerce — in-depth knowledge of accounting, finance, and business.',duration:'3 Years',fee_range:'₹1–5 Lakhs',entrance_exams:['CUET','University Exams']},
    {name:'BBA',description:'Bachelor of Business Administration — prepares students for management and entrepreneurship.',duration:'3 Years',fee_range:'₹2–10 Lakhs',entrance_exams:['CUET','IPMAT']},
    {name:'B.Sc. (Physics)',description:'Bachelor of Science in Physics — fundamental principles of matter, energy, and the universe.',duration:'3 Years',fee_range:'₹1–4 Lakhs',entrance_exams:['CUET','University Exams']},
    {name:'B.A. (Psychology)',description:'Bachelor of Arts in Psychology — human behavior, mental processes, and therapy.',duration:'3 Years',fee_range:'₹1–5 Lakhs',entrance_exams:['CUET','University Exams']},
    {name:'LLB',description:'Bachelor of Laws — professional degree required to practice law in India.',duration:'3 Years',fee_range:'₹2–8 Lakhs',entrance_exams:['CLAT','AILET']},
    {name:'B.Arch',description:'Bachelor of Architecture — building design, urban planning, and architectural theory.',duration:'5 Years',fee_range:'₹3–12 Lakhs',entrance_exams:['NATA','JEE Main Paper 2']},
    {name:'BCA',description:'Bachelor of Computer Applications — programming, software development, and IT solutions.',duration:'3 Years',fee_range:'₹1–5 Lakhs',entrance_exams:['CUET','University Exams']},
    {name:'B.Sc. (Nursing)',description:'Bachelor of Science in Nursing — professional nursing and patient care.',duration:'4 Years',fee_range:'₹2–8 Lakhs',entrance_exams:['NEET','State Nursing Entrance']},
    {name:'B.Des (Design)',description:'Bachelor of Design — UI/UX, product design, fashion, and visual communication.',duration:'4 Years',fee_range:'₹3–15 Lakhs',entrance_exams:['NID DAT','NIFT','CEED']},
    {name:'B.Pharm',description:'Bachelor of Pharmacy — pharmaceutical sciences and drug development.',duration:'4 Years',fee_range:'₹2–8 Lakhs',entrance_exams:['GPAT','NEET']}
  ];

  function getSavedBookmarks() {
    try { return JSON.parse(localStorage.getItem('cs_bookmarks') || '[]'); } catch (_) { return []; }
  }

  function renderDegrees(degrees) {
    if (!grid) return;
    if (!degrees.length) {
      grid.innerHTML = `<div style="text-align:center;padding:48px;color:var(--gray-400);grid-column:1/-1"><i class="fas fa-search" style="font-size:2rem;display:block;margin-bottom:12px;opacity:.4"></i><p>No degrees found. Try a different search.</p></div>`;
      return;
    }
    const savedNames = new Set(getSavedBookmarks().map(b => b.name || b));
    grid.innerHTML = degrees.map((d, idx) => {
      const name = d.name || d.degree || d.title || 'Degree';
      const isSaved = savedNames.has(name);
      return `
      <div class="degree-card">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px">
          <div class="degree-card-name">${escapeHtml(name)}</div>
          <button class="btn btn-sm ${isSaved ? 'btn-primary' : 'btn-outline'} bookmark-btn" data-idx="${idx}" title="${isSaved ? 'Remove bookmark' : 'Bookmark degree'}" style="padding:4px 9px;font-size:.75rem">
            <i class="fa${isSaved ? 's' : 'r'} fa-bookmark"></i>
          </button>
        </div>
        <div class="degree-card-desc">${escapeHtml(d.description || d.desc || '')}</div>
        <div class="degree-meta">
          ${d.duration ? `<div class="degree-meta-item"><i class="far fa-clock"></i> ${escapeHtml(d.duration)}</div>` : ''}
          ${d.fee_range || d.fees ? `<div class="degree-meta-item"><i class="fas fa-rupee-sign"></i> ${escapeHtml(d.fee_range || d.fees)}</div>` : ''}
          ${d.entrance_exams?.length ? `<div class="degree-meta-item"><i class="fas fa-file-alt"></i> ${escapeHtml(d.entrance_exams.join(', '))}</div>` : ''}
        </div>
      </div>`;
    }).join('');

    grid.querySelectorAll('.bookmark-btn').forEach(btn => {
      btn.addEventListener('click', async () => {
        const d = degrees[parseInt(btn.dataset.idx, 10)];
        if (!d) return;
        const name = d.name || d.degree || d.title || 'Degree';
        const bookmarks = getSavedBookmarks();
        const existingIdx = bookmarks.findIndex(b => (b.name || b) === name);
        if (existingIdx >= 0) {
          bookmarks.splice(existingIdx, 1);
          showToast(`Removed bookmark: ${name}`, 'info');
        } else {
          bookmarks.push({
            name,
            duration: d.duration || '3–4 Years',
            fee_range: d.fee_range || d.fees || 'Varies',
            entrance_exams: d.entrance_exams || []
          });
          showToast(`Bookmarked: ${name}`, 'success');
        }
        localStorage.setItem('cs_bookmarks', JSON.stringify(bookmarks));
        if (State.isLoggedIn()) {
          await api('/reports/bookmark', {
            degree_name: name,
            duration: d.duration || null,
            fee_range: d.fee_range || d.fees || null,
            entrance_exams: d.entrance_exams || []
          });
        }
        renderDegrees(degrees);
      });
    });
  }

  function filterFallback(q) {
    if (!q) return fallbackDegrees;
    const l = q.toLowerCase();
    return fallbackDegrees.filter(d => d.name.toLowerCase().includes(l) || d.description.toLowerCase().includes(l) || d.entrance_exams.some(e => e.toLowerCase().includes(l)));
  }

  async function searchDegrees(q) {
    if (!grid) return;
    grid.innerHTML = `<div style="text-align:center;padding:40px;grid-column:1/-1"><span class="spinner" style="width:32px;height:32px;border-color:var(--blue-light);border-top-color:var(--blue-mid)"></span></div>`;
    const res = await api('/degree-finder', { query: q || '', subject: q || '' });
    if (res.ok) {
      const degrees = res.data.degrees || res.data.results || [];
      renderDegrees(degrees);
    } else {
      renderDegrees(filterFallback(q));
    }
  }

  searchDegrees('');
  let debounceTimer;
  const setActiveTag = (q) => {
    const ql = (q || '').toLowerCase();
    document.querySelectorAll('.tag').forEach(btn => {
      btn.classList.toggle('active-tag', ql && btn.textContent.trim().toLowerCase() === ql);
    });
  };
  const runSearch = (q) => { setActiveTag(q); searchDegrees(q); };
  if (submitBtn) submitBtn.addEventListener('click', () => runSearch(searchInput?.value.trim()));
  if (searchInput) {
    searchInput.addEventListener('keypress', e => { if (e.key === 'Enter') { clearTimeout(debounceTimer); runSearch(searchInput.value.trim()); } });
    searchInput.addEventListener('input', () => {
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(() => runSearch(searchInput.value.trim()), 260);
    });
  }
}

/* CHATBOT (Multi-answer + context-aware) */
let _chatLastTopic = null;

function initChatbot() {
  const messagesEl = document.getElementById('chat-messages');
  const inputEl = document.getElementById('chat-input');
  const sendBtn = document.getElementById('chat-send');
  const topicPill = document.getElementById('chat-topic-pill');
  if (!messagesEl) return;

  const formatTime = () => new Date().toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' });

  function updateTopicPill(topics) {
    if (!topicPill) return;
    if (topics && topics.length) {
      topicPill.textContent = topics.length > 1 ? `${topics.length} topics active` : `Topic: ${topics[0]}`;
      topicPill.style.display = 'inline-block';
    } else {
      topicPill.style.display = 'none';
    }
  }

  function appendUserMsg(text) {
    const row = document.createElement('div');
    row.className = 'msg-row user';
    const icon = document.createElement('div');
    icon.className = 'msg-icon user';
    icon.innerHTML = '<i class="fas fa-user"></i>';

    const wrap = document.createElement('div');
    wrap.className = 'msg-wrap';
    const bubble = document.createElement('div');
    bubble.className = 'msg-bubble msg-user';
    bubble.textContent = text;
    const meta = document.createElement('div');
    meta.className = 'msg-meta';
    meta.textContent = formatTime();

    wrap.appendChild(bubble);
    wrap.appendChild(meta);
    row.appendChild(icon);
    row.appendChild(wrap);
    messagesEl.appendChild(row);
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function appendBotMsg(payload) {
    const data = typeof payload === 'string' ? { answer: payload, answers: [], follow_ups: [], mode: 'greeting' } : payload;
    const cards = Array.isArray(data.answers) ? data.answers : [];
    const followUps = Array.isArray(data.follow_ups) ? data.follow_ups : [];
    const mode = data.mode || 'single';

    const row = document.createElement('div');
    row.className = 'msg-row bot';
    const icon = document.createElement('div');
    icon.className = 'msg-icon bot';
    icon.innerHTML = '<i class="fas fa-robot"></i>';

    const wrap = document.createElement('div');
    wrap.className = 'msg-wrap';

    if (cards.length > 0) {
      const rich = document.createElement('div');
      rich.className = 'msg-bubble msg-bot-rich';

      if (mode === 'compare' && cards.length >= 2) {
        rich.innerHTML += `<div class="chat-mode-banner compare"><i class="fas fa-balance-scale"></i> Side-by-side comparison (${cards.length} topics)</div>`;
      } else if (mode === 'multi' && cards.length >= 2) {
        rich.innerHTML += `<div class="chat-mode-banner"><i class="fas fa-layer-group"></i> Multi-answer (${cards.length} topics covered)</div>`;
      }

      const grid = document.createElement('div');
      grid.className = `chat-cards-grid ${mode === 'compare' ? 'compare' : (cards.length > 1 ? 'multi' : '')}`;

      cards.forEach(c => {
        const card = document.createElement('div');
        card.className = 'chat-topic-card';
        if (c.color) card.style.setProperty('--card-accent', c.color);
        const pills = [...(c.exams || []).slice(0, 3), ...(c.degrees || []).slice(0, 2)].slice(0, 4);
        card.innerHTML = `
          <div class="chat-topic-head">
            <div class="chat-topic-icon"><i class="fas ${escapeHtml(c.icon || 'fa-compass')}"></i></div>
            <div class="chat-topic-title">${escapeHtml(c.topic || '')}</div>
          </div>
          <div class="chat-topic-summary">${escapeHtml(c.summary || '')}</div>
          ${c.points?.length ? `<ul class="chat-topic-points">${c.points.map(p => `<li>${escapeHtml(p)}</li>`).join('')}</ul>` : ''}
          ${pills.length ? `<div class="chat-pill-row">${pills.map(p => `<span class="chat-exam-pill">${escapeHtml(p)}</span>`).join('')}</div>` : ''}
        `;
        grid.appendChild(card);
      });
      rich.appendChild(grid);
      wrap.appendChild(rich);
    } else {
      const bubble = document.createElement('div');
      bubble.className = 'msg-bubble msg-bot';
      bubble.textContent = data.answer || 'I can help you with that!';
      wrap.appendChild(bubble);
    }

    if (followUps.length > 0) {
      const fuRow = document.createElement('div');
      fuRow.className = 'chat-followups';
      followUps.forEach(f => {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'followup-chip';
        btn.textContent = f;
        btn.addEventListener('click', () => sendSuggestion(f));
        fuRow.appendChild(btn);
      });
      wrap.appendChild(fuRow);
    }

    const meta = document.createElement('div');
    meta.className = 'msg-meta';
    const timeSpan = document.createElement('span');
    timeSpan.textContent = formatTime();
    const copyBtn = document.createElement('button');
    copyBtn.type = 'button';
    copyBtn.className = 'msg-copy-btn';
    copyBtn.innerHTML = '<i class="far fa-copy"></i> Copy';
    copyBtn.addEventListener('click', () => {
      navigator.clipboard?.writeText(data.answer || '').then(() => {
        copyBtn.innerHTML = '<i class="fas fa-check"></i> Copied';
        setTimeout(() => { copyBtn.innerHTML = '<i class="far fa-copy"></i> Copy'; }, 1600);
      }).catch(() => {});
    });
    meta.appendChild(timeSpan);
    meta.appendChild(copyBtn);
    wrap.appendChild(meta);

    row.appendChild(icon);
    row.appendChild(wrap);
    messagesEl.appendChild(row);
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function showTyping() {
    const row = document.createElement('div');
    row.className = 'msg-row bot'; row.id = 'typing-row';
    row.innerHTML = `<div class="msg-icon bot"><i class="fas fa-robot"></i></div><div class="msg-bubble msg-bot"><div class="typing-indicator"><div class="typing-dot"></div><div class="typing-dot"></div><div class="typing-dot"></div></div></div>`;
    messagesEl.appendChild(row); messagesEl.scrollTop = messagesEl.scrollHeight;
    return row;
  }

  async function sendMessage() {
    const msg = inputEl?.value.trim(); if (!msg) return;
    inputEl.value = '';
    inputEl.style.height = 'auto';
    appendUserMsg(msg);
    const typingRow = showTyping();
    const res = await api('/career-chat', { question: msg, last_topic: _chatLastTopic });
    typingRow.remove();
    if (res.ok) {
      if (res.data.last_topic) _chatLastTopic = res.data.last_topic;
      updateTopicPill(res.data.detected_topics);
      appendBotMsg(res.data);
    } else {
      appendBotMsg('Sorry, I encountered an error. Please try again.');
    }
  }

  if (sendBtn) sendBtn.addEventListener('click', sendMessage);
  if (inputEl) {
    inputEl.addEventListener('keydown', e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage(); } });
    inputEl.addEventListener('input', () => { inputEl.style.height = 'auto'; inputEl.style.height = Math.min(inputEl.scrollHeight, 120) + 'px'; });
  }

  window._chatAppendGreeting = (text) => {
    _chatLastTopic = null;
    updateTopicPill([]);
    appendBotMsg({
      answer: text,
      answers: [],
      follow_ups: [
        'Tell me about AI, JEE, and CLAT',
        'Compare Science vs Commerce',
        'Which stream after 10th?',
        'Scholarships and study abroad',
      ],
      mode: 'greeting',
    });
  };

  window._chatAppendGreeting("Hello! I'm your CareerSphere AI Assistant. Ask me a single question, combine multiple topics at once, or compare two careers side-by-side!");
}

function clearChat() {
  const el = document.getElementById('chat-messages');
  if (!el) return;
  el.innerHTML = '';
  if (typeof window._chatAppendGreeting === 'function') {
    window._chatAppendGreeting('Chat cleared! Ask me anything — try combining topics or comparing careers.');
  }
}

/* CONTACT */
function initContact() {
  const form = document.getElementById('contact-form');
  if (!form) return;
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = form.querySelector('[type=submit]');
    const name = form.name?.value.trim();
    const email = form.email?.value.trim();
    const subject = form.subject?.value.trim();
    const message = form.message?.value.trim();
    if (!name || !email || !message) {
      showAlert('contact-alert', 'Please fill in your name, email, and message.', 'danger');
      return;
    }
    setLoading(btn, true, 'Sending...');
    const res = await api('/contact', { name, email, subject, message });
    setLoading(btn, false);
    if (res.ok) {
      showAlert('contact-alert', "Message sent successfully! We'll get back to you soon.", 'success');
      form.reset();
    } else {
      showAlert('contact-alert', res.error || 'Failed to send message. Please try again.', 'danger');
    }
  });
}

function showToast(msg, type = 'success', duration = 3000) {
  document.querySelector('.toast')?.remove();
  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;
  toast.innerHTML = `<i class="fas fa-${type==='success'?'check-circle':type==='danger'?'exclamation-circle':'info-circle'}"></i> ${escapeHtml(msg)}`;
  document.body.appendChild(toast);
  requestAnimationFrame(() => requestAnimationFrame(() => toast.classList.add('show')));
  setTimeout(() => { toast.classList.remove('show'); setTimeout(() => toast.remove(), 350); }, duration);
}

function sendSuggestion(text) {
  const inputEl = document.getElementById('chat-input');
  if (inputEl) { inputEl.value = text; inputEl.dispatchEvent(new Event('input')); document.getElementById('chat-send')?.click(); }
}
