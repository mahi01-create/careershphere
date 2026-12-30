/* ============================================
   CAREERSPHERE - Report Page JavaScript
   ============================================ */
'use strict';

/* ── STATIC DATA FALLBACKS ── */
const STREAM_DATA = {
  Science: {
    name: 'Science (PCM)',
    desc: 'Your answers show strong analytical and mathematical ability. Science with Physics, Chemistry & Mathematics opens doors to engineering, technology, and research careers.',
    subjects: ['Physics','Chemistry','Mathematics','Computer Science','English'],
    confidence: 87,
    color: 'blue',
    exams: [
      { icon:'📝', name:'JEE Main',     date:'Jan & Apr 2027', use:'Engineering entry',   color:'#EFF6FF', nameColor:'#1D4ED8', metaColor:'#1e40af' },
      { icon:'🎯', name:'JEE Advanced', date:'May 2027',        use:'IIT admission',       color:'#F5F3FF', nameColor:'#5B21B6', metaColor:'#5B21B6' },
      { icon:'🏆', name:'BITSAT',       date:'May 2027',        use:'BITS Pilani entry',   color:'#ECFDF5', nameColor:'#065F46', metaColor:'#065F46' },
      { icon:'📚', name:'CUET',         date:'May 2027',        use:'Central universities',color:'#FFFBEB', nameColor:'#92400E', metaColor:'#92400E' }
    ],
    actions: {
      m3: ['Choose Science (PCM) stream for Class 11','Start JEE Foundation course in Maths & Physics','Learn Python basics (free on NPTEL)','Register for NTSE examination','Join a study group for competitive exams'],
      y1: ['Score 85%+ in Class 11 board exams','Enrol in JEE coaching (Allen / Vedantu / FIITJEE)','Complete 2 practice test series for JEE','Build a small project using Python or web','Appear for Olympiads — Math, Science, Informatics'],
      y5: ['Target IIT / NIT / BITS for B.Tech CSE','Score 90%+ in Class 12 boards + JEE rank under 5000','Specialise in AI/ML or Data Science in 2nd year','Do internships from 3rd year onwards','Target ₹15+ LPA placement or startup opportunity']
    }
  },
  Commerce: {
    name: 'Commerce',
    desc: 'Your answers show a strong inclination towards business, finance, and management. Commerce stream leads to careers in accounting, banking, entrepreneurship, and economics.',
    subjects: ['Accountancy','Business Studies','Economics','Mathematics','Entrepreneurship'],
    confidence: 84,
    color: 'commerce',
    exams: [
      { icon:'📝', name:'CA Foundation', date:'May & Nov 2027', use:'CA programme entry',  color:'#FFFBEB', nameColor:'#B45309', metaColor:'#92400E' },
      { icon:'🎯', name:'CUET',          date:'May 2027',        use:'University admission',color:'#EFF6FF', nameColor:'#1D4ED8', metaColor:'#1e40af' },
      { icon:'🏆', name:'IPMAT',         date:'May 2027',        use:'IIM Indore BBA',      color:'#ECFDF5', nameColor:'#065F46', metaColor:'#065F46' },
      { icon:'📚', name:'CAT',           date:'Nov 2029',        use:'MBA admission',       color:'#FDF4FF', nameColor:'#7C3AED', metaColor:'#4C1D95' }
    ],
    actions: {
      m3: ['Choose Commerce stream with Mathematics for Class 11','Start reading Economics and Accountancy textbooks early','Learn MS Excel and basic financial modelling','Register for CA Foundation by December','Join business quiz competitions in school'],
      y1: ['Score 85%+ in Class 11 board exams','Enrol in CA Foundation coaching','Complete basic accounting certification online','Read one business book per month','Start tracking stock markets — open a paper trading account'],
      y5: ['Target IIM / SRCC / St. Xaviers for BBA/B.Com','Qualify CA Foundation and Intermediate exams','Target CAT score 95%+ for MBA from IIM','Work in a CA firm or startup finance team','Build expertise in taxation, audit, or investment banking']
    }
  },
  Arts: {
    name: 'Arts',
    desc: 'Your answers show creative and analytical strengths. Arts stream is ideal for careers in law, psychology, journalism, design, social work, and the creative industries.',
    subjects: ['History','Political Science','Psychology','Sociology','Literature','Fine Arts'],
    confidence: 82,
    color: 'arts',
    exams: [
      { icon:'⚖️', name:'CLAT',   date:'Dec 2026',  use:'Law school entry',     color:'#FDF4FF', nameColor:'#7C3AED', metaColor:'#4C1D95' },
      { icon:'📝', name:'CUET',   date:'May 2027',   use:'University admission', color:'#EFF6FF', nameColor:'#1D4ED8', metaColor:'#1e40af' },
      { icon:'🎨', name:'NID DAT',date:'Jan 2027',   use:'Design schools',       color:'#FFF7ED', nameColor:'#C2410C', metaColor:'#9A3412' },
      { icon:'👗', name:'NIFT',   date:'Jan 2027',   use:'Fashion/Design entry', color:'#FDF2F8', nameColor:'#9D174D', metaColor:'#831843' }
    ],
    actions: {
      m3: ['Choose Arts stream with Psychology or Political Science','Start reading newspapers daily — The Hindu or Indian Express','Join your school\'s debate or drama club','Visit a law court or NGO to explore careers first-hand','Begin a journal or blog to improve writing skills'],
      y1: ['Score 85%+ in Class 11 board exams','Start CLAT preparation if interested in law','Study for CUET — target top colleges like LSR, Miranda House','Take free online courses in psychology or sociology','Build a portfolio — writing samples, artwork, or debate recordings'],
      y5: ['Target top Arts colleges — DU, JNU, Symbiosis, Christ University','Choose specialisation — law, psychology, journalism, or design','Complete internships in media, NGOs, or law firms','Pursue LLB / MA / MBA in your chosen field','Build a strong portfolio and professional network']
    }
  }
};

const CAREER_DATA = {
  Science: [
    { title:'Software Engineer',  desc:'Design and build software applications. Highest demand career in India with excellent growth trajectory.', degree:'B.Tech CSE / BCA', exams:['JEE Main','BITSAT'], salary:'₹6–35 LPA', salaryPct:80 },
    { title:'Data Scientist',     desc:'Analyse large datasets to extract insights using Python, ML and statistics. Fastest growing field globally.', degree:'B.Tech CSE / B.Sc. Statistics', exams:['JEE Main','CUET'], salary:'₹8–40 LPA', salaryPct:88 },
    { title:'AI / ML Engineer',   desc:'Build artificial intelligence systems. Future-proof career with global demand and top salaries worldwide.', degree:'B.Tech CSE (AI/ML)', exams:['JEE Main','JEE Advanced'], salary:'₹10–50 LPA', salaryPct:95 }
  ],
  Commerce: [
    { title:'Chartered Accountant', desc:'Manage financial accounts, audit firms, and provide tax advice. Highly respected profession with excellent pay.', degree:'B.Com + CA Programme', exams:['CA Foundation','CUET'], salary:'₹8–40 LPA', salaryPct:85 },
    { title:'Investment Banker',    desc:'Help companies raise capital and manage mergers. High pressure, extremely high reward career in finance.', degree:'BBA Finance / MBA', exams:['CAT','GMAT'], salary:'₹12–60 LPA', salaryPct:95 },
    { title:'Business Analyst',     desc:'Bridge IT and business by identifying needs and recommending data-driven solutions for companies.', degree:'BBA / MBA', exams:['CAT','CUET'], salary:'₹6–28 LPA', salaryPct:72 }
  ],
  Arts: [
    { title:'Lawyer',        desc:'Represent clients in courts, draft legal documents, and advise on legal matters across all areas of law.', degree:'BA LLB / BBA LLB', exams:['CLAT','AILET'], salary:'₹5–30 LPA', salaryPct:70 },
    { title:'Psychologist',  desc:'Study human behaviour and mental processes. Help people overcome emotional and psychological challenges.', degree:'BA/BSc Psychology', exams:['CUET','University Exams'], salary:'₹4–20 LPA', salaryPct:60 },
    { title:'Journalist',    desc:'Research and report news stories across print, digital, radio, or television media platforms.', degree:'BA Journalism / BMC', exams:['CUET','IIMC Entrance'], salary:'₹4–25 LPA', salaryPct:65 }
  ]
};

const SKILL_DATA = {
  Science:  [{ name:'Analytical',  pct:88, color:'#2563eb'},{ name:'Mathematical', pct:82, color:'#2563eb'},{ name:'Technical',   pct:75, color:'#7C3AED'},{ name:'Creative',    pct:60, color:'#D97706'},{ name:'Communication',pct:55,color:'#059669'}],
  Commerce: [{ name:'Analytical',  pct:80, color:'#D97706'},{ name:'Numerical',   pct:85, color:'#D97706'},{ name:'Communication',pct:78,color:'#059669'},{ name:'Leadership',  pct:70, color:'#2563eb'},{ name:'Creative',    pct:60, color:'#7C3AED'}],
  Arts:     [{ name:'Creative',    pct:90, color:'#7C3AED'},{ name:'Communication',pct:85,color:'#059669'},{ name:'Empathy',     pct:80, color:'#ec4899'},{ name:'Analytical',  pct:65, color:'#2563eb'},{ name:'Research',    pct:75, color:'#D97706'}]
};

const QUIZ_QUESTIONS = [
  'Which subject do you enjoy the most?',
  'What type of work excites you?',
  'Which career appeals to you most?',
  'How do you prefer to learn?',
  'Which board result are you planning around?'
];

/* ── MAIN INIT ── */
document.addEventListener('DOMContentLoaded', async () => {
  showState('loading');
  let user = {};
  let localAnswers = null;
  let localBookmarks = [];
  try { user = JSON.parse(localStorage.getItem('cgs_user') || '{}'); } catch (_) {}
  try { localAnswers = JSON.parse(localStorage.getItem('cs_quiz_answers') || 'null'); } catch (_) {}
  try { localBookmarks = JSON.parse(localStorage.getItem('cs_bookmarks') || '[]'); } catch (_) {}

  const token = localStorage.getItem('cgs_token');
  let reportData = null;

  if (token) {
    try {
      const res = await fetch('/reports', {
        headers: { 'Authorization': `Bearer ${token}`, 'Content-Type': 'application/json' }
      });
      if (res.ok) {
        const data = await res.json();
        reportData = data.report || data;
      }
    } catch (_) {}
  }

  const localStream = localStorage.getItem('cs_stream') || null;
  const localSubject = localStorage.getItem('cs_subject') || null;

  const stream = reportData?.stream || localStream;
  const hasAnyData = Boolean(
    stream ||
    localSubject ||
    localBookmarks.length ||
    reportData?.subject ||
    (reportData?.bookmarked_degrees && reportData.bookmarked_degrees.length) ||
    (reportData?.stats && (reportData.stats.quizzes_taken > 0 || reportData.stats.careers_explored > 0 || reportData.stats.bookmarks > 0))
  );

  if (!hasAnyData) {
    showState('empty');
    return;
  }

  const resolvedStream = stream || 'Science';
  renderReport({ user, reportData, stream: resolvedStream, answers: localAnswers, subject: localSubject, bookmarks: localBookmarks });
  showState('content');
});

/* ── RENDER REPORT ── */
function renderReport({ user, reportData, stream, answers, subject, bookmarks }) {
  const now = new Date();
  const reportId = reportData?.report_id || 'CS-' + Math.floor(10000 + Math.random() * 90000);
  const dateStr = now.toLocaleDateString('en-IN', { day:'numeric', month:'long', year:'numeric' });
  const year = `Academic Year ${now.getFullYear()}–${(now.getFullYear()+1).toString().slice(2)}`;

  setText('rpt-id', reportId);
  setText('rpt-date', dateStr);
  setText('rpt-year', year);
  setText('footer-id', reportId);
  setText('footer-date', dateStr);

  const name = user.name || reportData?.name || 'Student';
  const email = user.email || reportData?.email || '—';
  const grade = user.grade || reportData?.grade || localStorage.getItem('cs_grade') || 'Class 10';
  const city  = user.city  || reportData?.city  || 'India';
  setText('rpt-name', name);
  setText('rpt-email', email);
  setText('rpt-grade', grade);
  setText('rpt-city', city);
  setText('rpt-joined', user.created_at ? new Date(user.created_at).toLocaleDateString('en-IN',{month:'short',year:'numeric'}) : 'Recently');
  setText('rpt-avatar', name.charAt(0).toUpperCase());
  setText('rpt-short-id', reportId.replace('CS-','').toLowerCase());

  const stats = reportData?.stats || {};
  setStatCount('stat-modules',   stats.modules_used     || countUsedModules());
  setStatCount('stat-quizzes',   stats.quizzes_taken    || (answers ? 1 : 0));
  setStatCount('stat-bookmarks', stats.bookmarks        || bookmarks.length || 0);
  setStatCount('stat-careers',   stats.careers_explored || (subject ? 4 : 0));

  const subjectLabel = subject || reportData?.subject || (stream === 'Commerce' ? 'Accountancy' : stream === 'Arts' ? 'History / Literature' : 'Mathematics');
  const interests = reportData?.interests || localStorage.getItem('cs_interests') || 'Problem solving, logical thinking';
  const skills    = reportData?.skills    || localStorage.getItem('cs_skills')    || 'Analytical, research';
  setText('prof-subject',   subjectLabel);
  setText('prof-interests', interests);
  setText('prof-skills',    skills);
  setText('prof-grade',     grade);

  const skillBarsEl = document.getElementById('skill-bars');
  if (skillBarsEl) {
    const skills_list = SKILL_DATA[stream] || SKILL_DATA.Science;
    skillBarsEl.innerHTML = skills_list.map(s => `
      <div class="skill-row">
        <span class="skill-name">${s.name}</span>
        <div class="skill-bar"><div class="skill-fill" style="width:0%;background:${s.color}" data-pct="${s.pct}"></div></div>
        <span class="skill-pct">${s.pct}%</span>
      </div>`).join('');
    setTimeout(() => {
      document.querySelectorAll('.skill-fill').forEach(el => {
        el.style.width = el.getAttribute('data-pct') + '%';
      });
    }, 300);
  }

  const sd = STREAM_DATA[stream] || STREAM_DATA.Science;
  const streamCard = document.getElementById('stream-card');
  if (streamCard) streamCard.className = 'stream-card ' + sd.color;
  setText('stream-name', sd.name);
  setText('stream-desc', sd.desc);
  const subjectsEl = document.getElementById('stream-subjects');
  if (subjectsEl) {
    subjectsEl.innerHTML = sd.subjects.map(s => `<span class="stream-subject-tag">${s}</span>`).join('');
  }
  const conf = reportData?.confidence || sd.confidence;
  setTimeout(() => { const cf = document.getElementById('conf-fill'); if (cf) cf.style.width = conf + '%'; }, 400);
  setText('conf-pct', conf + '% — Strong Match');

  const qaEl = document.getElementById('quiz-answers');
  if (qaEl) {
    const ans = answers || reportData?.quiz_answers || null;
    if (ans && ans.length) {
      const opts = [
        ['Mathematics and Physics','Accounts and Economics','Biology and Life Sciences','History and Literature'],
        ['Building and Engineering','Managing businesses and finances','Helping and healing people','Creating and expressing ideas'],
        ['Engineer / Scientist','Doctor / Pharmacist','CA / Banker / Economist','Artist / Writer / Journalist'],
        ['Through experiments and logic','Through memorization and facts','Through numbers and data','Through creativity and stories'],
        ['After 10th (Stream selection)','After 12th Science','After 12th Commerce','After 12th Arts']
      ];
      qaEl.innerHTML = QUIZ_QUESTIONS.map((q, i) => `
        <div class="quiz-answer-row">
          <span class="qa-q">${q}</span>
          <span class="qa-a">${(opts[i] && opts[i][ans[i]]) || '—'}</span>
        </div>`).join('');
    }
  }

  const careerGrid = document.getElementById('career-grid');
  if (careerGrid) {
    const careers = (reportData?.careers && reportData.careers.length) ? reportData.careers : (CAREER_DATA[stream] || CAREER_DATA.Science);
    careerGrid.innerHTML = careers.slice(0, 3).map((c, i) => `
      <div class="career-card">
        <div class="career-rank">${i + 1}</div>
        <div class="career-title">${c.title || c.name}</div>
        <div class="career-desc">${c.description || c.desc}</div>
        <div class="career-info"><i class="fas fa-graduation-cap" style="color:#2563eb;width:14px"></i><strong>Degree:</strong> ${c.degree || c.recommended_degree || '—'}</div>
        <div class="career-info" style="margin-bottom:4px"><i class="fas fa-file-alt" style="color:#2563eb;width:14px"></i><strong>Exams:</strong></div>
        <div class="exam-tags">${(c.exams || c.entrance_exams || []).map(e => `<span class="exam-tag">${e}</span>`).join('')}</div>
        <div class="salary-label">Salary: ${c.salary || c.salary_range || '—'}</div>
        <div class="salary-bar"><div class="salary-fill" style="width:${c.salaryPct || 70}%"></div></div>
      </div>`).join('');
  }

  const examEl = document.getElementById('exam-roadmap');
  if (examEl) {
    examEl.innerHTML = sd.exams.map(e => `
      <div class="exam-box" style="background:${e.color}">
        <div class="exam-icon">${e.icon}</div>
        <div class="exam-name" style="color:${e.nameColor}">${e.name}</div>
        <div class="exam-date" style="color:${e.metaColor}">${e.date}</div>
        <div class="exam-use" style="color:${e.metaColor}">${e.use}</div>
      </div>`).join('');
  }

  renderActionList('action-3m', sd.actions.m3);
  renderActionList('action-1y', sd.actions.y1);
  renderActionList('action-5y', sd.actions.y5);

  const degreeGrid = document.getElementById('degree-grid');
  if (degreeGrid) {
    const savedDegrees = (reportData?.bookmarked_degrees && reportData.bookmarked_degrees.length)
      ? reportData.bookmarked_degrees
      : bookmarks;
    if (savedDegrees && savedDegrees.length > 0) {
      degreeGrid.innerHTML = savedDegrees.slice(0, 4).map(d => `
        <div class="degree-info-card">
          <div class="info-card-title"><i class="fas fa-graduation-cap" style="color:#2563eb"></i> ${d.name || d.title || d}</div>
          <div class="info-row"><span class="info-lbl">Duration</span><span class="info-val">${d.duration || '3–4 Years'}</span></div>
          <div class="info-row"><span class="info-lbl">Fee Range</span><span class="info-val">${d.fee_range || d.fees || '₹1–10 Lakhs'}</span></div>
          <div class="info-row"><span class="info-lbl">Entrance Exam</span><span class="info-val">${(d.entrance_exams || d.exams || ['CUET']).join(', ')}</span></div>
        </div>`).join('');
    }
  }
}

/* ── HELPERS ── */
function showState(state) {
  document.getElementById('report-loading')?.classList.add('hidden');
  document.getElementById('report-empty')?.classList.add('hidden');
  document.getElementById('report-content')?.classList.add('hidden');
  if (state === 'loading') document.getElementById('report-loading')?.classList.remove('hidden');
  if (state === 'empty')   document.getElementById('report-empty')?.classList.remove('hidden');
  if (state === 'content') document.getElementById('report-content')?.classList.remove('hidden');
}

function setStatCount(id, val) {
  const el = document.getElementById(id);
  if (!el) return;
  el.textContent = '0';
  let current = 0;
  const target = parseInt(val) || 0;
  if (target === 0) { el.textContent = '0'; return; }
  const step = Math.ceil(target / 20);
  const timer = setInterval(() => {
    current = Math.min(current + step, target);
    el.textContent = current;
    if (current >= target) clearInterval(timer);
  }, 50);
}

function renderActionList(id, items) {
  const el = document.getElementById(id);
  if (!el || !items) return;
  el.innerHTML = items.map(item => `<li><span>${item}</span></li>`).join('');
}

function countUsedModules() {
  let count = 0;
  if (localStorage.getItem('cs_stream')) count++;
  if (localStorage.getItem('cs_subject')) count++;
  if (JSON.parse(localStorage.getItem('cs_bookmarks') || '[]').length) count++;
  return Math.max(count, 1);
}

window.addEventListener('message', (e) => {
  if (e.data?.type === 'stream_result') {
    localStorage.setItem('cs_stream', e.data.stream);
    localStorage.setItem('cs_quiz_answers', JSON.stringify(e.data.answers));
  }
});
