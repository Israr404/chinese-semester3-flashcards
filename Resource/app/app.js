/* ============================================================================
   汉步 Hanbu — app logic
   state -> router -> screens -> components
   ========================================================================== */
const COURSE = __DATA__;          // { lessons: [{n,d,g,c,r}] } injected by the build
const LESSONS = COURSE.lessons;

/* ---------------------------------------------------------------- design tokens (mirrored for JS) */
const TONE = { green:'var(--green)', blue:'var(--blue)', yellow:'var(--yellow)',
               red:'var(--red)', orange:'var(--orange)', purple:'var(--purple)' };

/* ---------------------------------------------------------------- state */
const KEY = 'hanbu.state.v1';
const DEFAULT_STATE = {
  theme:'system', onboarded:false, authed:false, guest:false,
  name:'Learner', joined:new Date().toISOString().slice(0,10),
  className:'Computer Science', classCode:'CS-S3',
  xp:0, streak:0, lastDay:null, goal:50, dailyXp:0,
  completed:{}, achievements:{}, sound:true, reminders:true,
  week:[0,0,0,0,0,0,0]                 // xp for the last seven days, today last
};
let S = load();
function load(){
  try { return Object.assign({}, DEFAULT_STATE, JSON.parse(localStorage.getItem(KEY) || '{}')); }
  catch(e){ return Object.assign({}, DEFAULT_STATE); }
}
function save(){
  try { localStorage.setItem(KEY, JSON.stringify(S)); } catch(e){}
}
const todayKey = () => new Date().toISOString().slice(0,10);
const level = () => Math.floor(S.xp / 100) + 1;
const levelXp = () => S.xp % 100;
const doneCount = () => Object.keys(S.completed).length;
const nextLesson = () => Math.min(doneCount(), LESSONS.length - 1);

/* ---------------------------------------------------------------- tiny helpers */
const $  = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => Array.from(el.querySelectorAll(s));
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const go = p => { location.hash = '#/' + p; };
const shuffle = a => { for (let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]];} return a; };

/* ---------------------------------------------------------------- icons */
const ICO = {
  home:'<svg class="ico" viewBox="0 0 24 24"><path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/></svg>',
  path:'<svg class="ico" viewBox="0 0 24 24"><path d="M6 20c0-4 12-4 12-8s-6-4-6-8"/><circle cx="6" cy="20" r="1.6"/><circle cx="18" cy="4" r="1.6"/></svg>',
  stats:'<svg class="ico" viewBox="0 0 24 24"><path d="M4 20V10"/><path d="M10 20V4"/><path d="M16 20v-7"/><path d="M22 20H2"/></svg>',
  user:'<svg class="ico" viewBox="0 0 24 24"><circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 4-6 8-6s8 2 8 6"/></svg>',
  trophy:'<svg class="ico" viewBox="0 0 24 24"><path d="M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M7 5H4v2a3 3 0 0 0 3 3"/><path d="M17 5h3v2a3 3 0 0 1-3 3"/><path d="M12 14v4"/><path d="M8 21h8"/><path d="M9 18h6"/></svg>',
  close:'<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>',
  back:'<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M15 5l-7 7 7 7"/></svg>',
  check:'<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M4 13l5 5L20 6"/></svg>',
  lock:'<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><rect x="4" y="10" width="16" height="11" rx="3"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/></svg>'
};

/* ---------------------------------------------------------------- components */
const ring = (pct, big, small) => {
  const r = 46, c = 2 * Math.PI * r, off = c * (1 - Math.min(1, pct / 100));
  return `<div class="ring"><svg width="112" height="112" viewBox="0 0 112 112">
    <circle class="track" cx="56" cy="56" r="${r}"></circle>
    <circle class="fill" cx="56" cy="56" r="${r}"
      stroke-dasharray="${c}" stroke-dashoffset="${off}"></circle></svg>
    <div class="label"><div class="h1">${big}</div><div class="eyebrow">${small}</div></div></div>`;
};
const bar = (pct, cls = '') =>
  `<div class="bar ${cls}"><i style="width:${Math.max(0, Math.min(100, pct))}%"></i></div>`;
const xpPill = () => `<span class="pill pill-yellow">⚡ ${S.xp} XP</span>`;
const streakPill = () => `<span class="pill pill-orange" style="background:var(--orange-tint);
  border-color:var(--orange);color:#8A4A00">🔥 ${S.streak}</span>`;
const topbar = (title, back) => `<div class="topbar">
  ${back ? `<button class="btn btn-ghost btn-icon" data-action="go" data-to="${back}"
      aria-label="Back">${ICO.back}</button>` : ''}
  <div class="title">${title}</div></div>`;

/* ---------------------------------------------------------------- toast */
function toast(msg, kind = 'ok', icon = '🎉') {
  const box = document.getElementById('toasts');
  const el = document.createElement('div');
  el.className = 'toast ' + kind;
  el.innerHTML = `<span style="font-size:18px">${icon}</span><span>${esc(msg)}</span>`;
  box.appendChild(el);
  setTimeout(() => { el.style.opacity = '0'; el.style.transform = 'translateY(8px)'; }, 2200);
  setTimeout(() => el.remove(), 2600);
}
function xpBurst(x, y, amount) {
  const el = document.createElement('div');
  el.className = 'xpburst';
  el.textContent = '+' + amount + ' XP';
  el.style.left = x + 'px'; el.style.top = y + 'px';
  document.body.appendChild(el);
  setTimeout(() => el.remove(), 950);
}

/* ---------------------------------------------------------------- class league */
const CLASSMATES = [
  { name:'Mei Lin',      xp:1240, up: 2 },
  { name:'Arjun Patel',  xp:1120, up:-1 },
  { name:'Sara Novak',   xp: 980, up: 3 },
  { name:'Chen Wei',     xp: 875, up: 0 },
  { name:'Fatima Zahra', xp: 760, up: 1 },
  { name:'Ahmed Raza',   xp: 690, up: 0 },
  { name:'Yuki Tanaka',  xp: 640, up: 4 },
  { name:'Bilal Khan',   xp: 520, up:-2 },
  { name:'Nina Petrova', xp: 455, up: 1 },
  { name:'Omar Farid',   xp: 390, up: 0 },
  { name:'Aisha Bello',  xp: 310, up: 2 },
  { name:'Luca Rossi',   xp: 240, up:-1 }
];
const AVATAR_TONES = ['var(--blue)','var(--purple)','var(--orange)','var(--red)',
                      'var(--green-dark)','var(--blue-dark)'];

/* everyone in the class, plus you, ranked by XP */
function standings() {
  const me = { name: S.name || 'You', xp: S.xp, up: 0, me: true };
  return CLASSMATES.concat([me])
    .sort((a, b) => b.xp - a.xp)
    .map((p, i) => Object.assign({}, p, { rank: i + 1 }));
}
const myRank = () => standings().find(r => r.me);

/* ---------------------------------------------------------------- achievements model */
const ACHIEVEMENTS = [
  { id:'first',   icon:'🌱', name:'First Steps',   sub:'Finish a lesson',        test:() => doneCount() >= 1 },
  { id:'three',   icon:'📚', name:'Bookworm',      sub:'Finish three lessons',   test:() => doneCount() >= 3 },
  { id:'all',     icon:'🏅', name:'Course Clear',  sub:'Finish every lesson',    test:() => doneCount() >= LESSONS.length },
  { id:'streak3', icon:'🔥', name:'On a Roll',     sub:'Three day streak',       test:() => S.streak >= 3 },
  { id:'streak7', icon:'⚡', name:'Unstoppable',   sub:'Seven day streak',       test:() => S.streak >= 7 },
  { id:'xp100',   icon:'💎', name:'Collector',     sub:'Earn one hundred XP',    test:() => S.xp >= 100 },
  { id:'goal',    icon:'🎯', name:'Goal Getter',   sub:'Hit a daily goal',       test:() => S.dailyXp >= S.goal },
  { id:'perfect', icon:'🌟', name:'Flawless',      sub:'A round with no mistakes',test:() => !!S.achievements.perfect },
  { id:'classTop',icon:'🏆', name:'Class Champion', sub:'Top three in your class', test:() => myRank().rank <= 3 }
];
function checkAchievements() {
  let unlocked = [];
  ACHIEVEMENTS.forEach(a => {
    if (!S.achievements[a.id] && a.test()) {
      S.achievements[a.id] = todayKey();
      unlocked.push(a);
    }
  });
  return unlocked;
}

/* ---------------------------------------------------------------- splash + onboarding */
function screenSplash() {
  return { nav:false, html:`<div class="center-screen">
    <div class="splash-mark cn">汉</div>
    <div>
      <div class="display">汉步</div>
      <div class="muted" style="letter-spacing:3px;margin-top:2px">HANBU · LEARN CHINESE</div>
    </div>
    <div class="bar bar-thin" style="width:150px;margin-top:8px"><i style="width:100%"></i></div>
  </div>` };
}

const ONB = [
  { art:'汉', cls:'', h:'Speak from day one', p:'Short, playful rounds built from your own class slides — every word comes with a sentence.' },
  { art:'🔥', cls:'b', h:'Build a streak', p:'A few minutes a day. Streaks, XP and daily goals keep the habit going.' },
  { art:'🏅', cls:'c', h:'Collect achievements', p:'Levels, badges and a leaderboard make progress visible — no pressure, just momentum.' }
];
function screenOnboarding(step = 0) {
  const s = ONB[step] || ONB[0];
  const last = step === ONB.length - 1;
  return { nav:false, html:`<div class="center-screen" style="justify-content:space-between">
    <div style="width:100%;display:flex;justify-content:flex-end">
      <button class="btn btn-ghost btn-sm" data-action="onb-skip">Skip</button>
    </div>
    <div style="width:100%;display:flex;flex-direction:column;gap:22px;align-items:center">
      <div class="onb-art ${s.cls} cn">${s.art}</div>
      <h1 class="h1" style="max-width:320px">${s.h}</h1>
      <p class="muted" style="max-width:330px;font-size:14px;line-height:1.6">${s.p}</p>
    </div>
    <div style="width:100%;display:flex;flex-direction:column;gap:18px;align-items:center">
      <div class="dots">${ONB.map((_, i) => `<i class="${i === step ? 'on' : ''}"></i>`).join('')}</div>
      <button class="btn btn-primary btn-block" data-action="${last ? 'onb-done' : 'onb-next'}" data-step="${step}">
        ${last ? 'Get started' : 'Continue'}</button>
    </div>
  </div>` };
}

/* ---------------------------------------------------------------- auth */
function screenLogin() {
  return { nav:false, html:`<div class="screen no-nav" style="max-width:420px;margin:0 auto">
    ${topbar('Welcome back', 'onboarding')}
    <div class="card" style="margin-bottom:18px;border-color:var(--blue);background:var(--blue-tint)">
      <div class="eyebrow" style="color:var(--blue-dark)">Your class</div>
      <div class="h3" style="margin-top:2px">${esc(S.className)}</div>
      <div class="muted">Class code ${esc(S.classCode)} · ${CLASSMATES.length + 1} students competing</div>
    </div>
    <div class="field"><label>Email</label>
      <input class="input" inputmode="email" placeholder="you@example.com" id="email"></div>
    <div class="field"><label>Password</label>
      <input class="input" type="password" placeholder="••••••••" id="password"></div>
    <button class="btn btn-primary btn-block" data-action="login">Log in</button>
    <button class="btn btn-ghost btn-block" data-action="go" data-to="signup">New here? Create an account</button>
    <button class="btn btn-ghost btn-block" data-action="guest">Explore without an account</button>
  </div>` };
}

function screenSignup() {
  return { nav:false, html:`<div class="screen no-nav" style="max-width:420px;margin:0 auto">
    ${topbar('Create your account', 'login')}
    <div class="field"><label>Your name</label>
      <input class="input" placeholder="What should we call you?" id="name"></div>
    <div class="field"><label>Class</label>
      <input class="input" id="className" value="${esc(S.className)}"></div>
    <div class="field"><label>Class code</label>
      <input class="input" id="classCode" value="${esc(S.classCode)}"
        placeholder="Ask your teacher"></div>
    <div class="field"><label>Email</label>
      <input class="input" inputmode="email" placeholder="you@example.com" id="email"></div>
    <div class="field"><label>Password</label>
      <input class="input" type="password" placeholder="At least eight characters" id="password"></div>
    <div class="field"><label>Daily goal</label>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        ${[20,50,100].map(v => `<button class="chip" data-action="set-goal" data-v="${v}"
          aria-pressed="${S.goal === v}">${v} XP</button>`).join('')}
      </div>
    </div>
    <button class="btn btn-primary btn-block" data-action="signup">Create account</button>
    <p class="muted" style="text-align:center;margin-top:14px">
      By continuing you agree to our friendly terms.</p>
  </div>` };
}

/* ---------------------------------------------------------------- home */
function screenHome() {
  const n = nextLesson();
  const lesson = LESSONS[n] || LESSONS[0];
  const goalPct = Math.min(100, Math.round(S.dailyXp / S.goal * 100));
  const early = ACHIEVEMENTS.filter(a => S.achievements[a.id]).slice(-2);

  return { nav:true, tab:'home', html:`<div class="screen">
    <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:16px">
      <div>
        <div class="eyebrow">${esc(S.className)}</div>
        <div class="h1">${esc(S.name)}</div>
      </div>
      <div style="display:flex;gap:8px">${streakPill()}${xpPill()}</div>
    </div>

    <div class="card" style="display:flex;align-items:center;gap:18px;margin-bottom:14px">
      ${ring(goalPct, goalPct + '%', 'Daily goal')}
      <div style="flex:1;min-width:0">
        <div class="h3">${S.dailyXp >= S.goal ? 'Goal complete!' : 'Keep it going'}</div>
        <p class="muted" style="margin-top:2px">${S.dailyXp} of ${S.goal} XP today</p>
        <div style="margin-top:10px">${bar(goalPct)}</div>
        <p class="muted" style="margin-top:8px">Level ${level()} · ${levelXp()}/100 XP to the next level</p>
      </div>
    </div>

    <button class="card card-tap btn-reset" data-action="start-lesson" data-i="${n}"
      style="width:100%;text-align:left;display:flex;gap:14px;align-items:center;
             border-color:var(--green);background:var(--green-tint);margin-bottom:18px">
      <span class="badge" style="background:var(--green);border-color:var(--green-dark);color:#fff">
        ${doneCount() >= LESSONS.length ? '✓' : ICO.check}</span>
      <span style="flex:1;min-width:0">
        <span class="eyebrow" style="color:var(--green-dark)">Continue learning</span>
        <div class="h3 cn" style="margin-top:2px">${esc(lesson.n)}</div>
        <div class="muted cn" style="margin-top:1px">${esc(lesson.d)}</div>
      </span>
      <span class="chev" style="color:var(--green-dark);font-size:20px;font-weight:900">›</span>
    </button>

    <div class="h3" style="margin-bottom:10px">Practice</div>
    <div class="stat-grid" style="margin-bottom:18px">
      <button class="stat card-tap" data-action="start-lesson" data-i="${n}" style="text-align:left">
        <div style="font-size:22px">🃏</div><div class="h3" style="margin-top:6px">Flashcards</div>
        <div class="muted">Twelve cards, quick round</div></button>
      <button class="stat card-tap" data-action="browse" data-kind="grammar" style="text-align:left">
        <div style="font-size:22px">📚</div><div class="h3" style="margin-top:6px">Grammar</div>
        <div class="muted">${lesson.g.length} ${lesson.g.length === 1 ? 'point' : 'points'} here</div></button>
      <button class="stat card-tap" data-action="browse" data-kind="reading" style="text-align:left">
        <div style="font-size:22px">📖</div><div class="h3" style="margin-top:6px">Reading</div>
        <div class="muted">${lesson.r.length} ${lesson.r.length === 1 ? 'passage' : 'passages'}</div></button>
      <button class="stat card-tap" data-action="go" data-to="achievements" style="text-align:left">
        <div style="font-size:22px">🏅</div><div class="h3" style="margin-top:6px">Achievements</div>
        <div class="muted">${Object.keys(S.achievements).length} of ${ACHIEVEMENTS.length} unlocked</div></button>
    </div>

    <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px">
      <div class="h3">Class league</div>
      <button class="btn btn-ghost btn-sm" data-action="go" data-to="class">See all ›</button>
    </div>
    ${classBoard(4)}
  </div>` };
}

/* ---------------------------------------------------------------- class league screen */
function classBoard(limit) {
  const rows = standings();
  const mine = rows.find(r => r.me);
  const visible = limit ? rows.slice(0, limit).concat([mine]).filter((r, i, a) => a.indexOf(r) === i)
                        : rows;
  return `<div class="card" style="padding:8px 14px">${visible.map(r => `
    <div class="board-row ${r.me ? 'me' : ''}">
      <span class="rank">${r.rank}</span>
      <span class="avatar" style="background:${r.me ? 'var(--green)' : AVATAR_TONES[r.rank % AVATAR_TONES.length]}">
        ${esc(String(r.name)[0])}</span>
      <span style="flex:1;font-weight:800">${esc(r.name)}${r.me ? ' (you)' : ''}</span>
      <span class="muted">${r.xp} XP</span>
      ${r.up ? `<span class="delta ${r.up > 0 ? 'up' : 'down'}">${r.up > 0 ? '▲' : '▼'}${Math.abs(r.up)}</span>` : ''}
    </div>`).join('')}</div>`;
}

function screenClass() {
  const rows = standings();
  const mine = rows.find(r => r.me);
  const ahead = rows[mine.rank - 2];
  const totalXp = rows.reduce((a, r) => a + r.xp, 0);
  const pod = (rank) => rows.find(r => r.rank === rank) || rows[rows.length - 1];

  return { nav:true, tab:'class', html:`<div class="screen">
    ${topbar('Class league', 'home')}
    <div class="card" style="border-color:var(--blue);background:var(--blue-tint);margin-bottom:16px">
      <div style="display:flex;align-items:center;gap:12px">
        <span style="font-size:26px">🏫</span>
        <div style="flex:1;min-width:0">
          <div class="h2">${esc(S.className)}</div>
          <div class="muted">${rows.length} students · class code ${esc(S.classCode)}</div>
        </div>
        <span class="pill pill-blue">${totalXp} XP</span>
      </div>
    </div>

    <div class="podium">
      ${[2, 1, 3].map(k => {
        const r = pod(k);
        const cls = k === 1 ? 'one' : k === 2 ? 'two' : 'three';
        const tone = r.me ? 'var(--green)' : AVATAR_TONES[r.rank % AVATAR_TONES.length];
        return `<div class="p ${cls}">
          <div class="pav" style="background:${tone}">${esc(String(r.name)[0])}</div>
          <div class="nm">${r.me ? 'You' : esc(String(r.name).split(' ')[0])}</div>
          <div class="xp">${r.xp} XP</div>
          <div class="plinth">${r.rank}</div>
        </div>`;
      }).join('')}
    </div>

    <div class="card" style="margin-bottom:14px">
      <div style="display:flex;align-items:center;justify-content:space-between">
        <div>
          <div class="eyebrow">Your position</div>
          <div class="h2" style="margin-top:2px">Rank ${mine.rank} of ${rows.length}</div>
        </div>
        <span class="pill pill-green">${mine.xp} XP</span>
      </div>
      ${ahead ? `<p class="muted" style="margin-top:8px">
        ${ahead.xp - mine.xp + 1} XP to pass ${esc(ahead.name)}</p>
        ${bar(mine.xp / ahead.xp * 100)}
      ` : `<p class="muted" style="margin-top:8px">You are top of the class — keep it up!</p>`}
    </div>

    <div class="h3" style="margin-bottom:10px">All students</div>
    ${classBoard(0)}
    <button class="btn btn-primary btn-block" data-action="start-lesson" data-i="${nextLesson()}"
      style="margin-top:16px">Earn XP for ${esc(S.className)}</button>
  </div>` };
}

/* ---------------------------------------------------------------- learning path */
function screenPath() {
  const cur = nextLesson();
  const nodes = LESSONS.map((l, i) => {
    const done = !!S.completed[i];
    const locked = i > doneCount();
    const current = i === cur && !done;
    const state = done ? 'done' : current ? 'current' : locked ? 'locked' : '';
    const glyph = done ? ICO.check : locked ? ICO.lock : i + 1;
    const wrapCls = i % 3 === 1 ? 'alt' : i % 3 === 2 ? 'alt2' : '';
    return `<div class="node-wrap ${wrapCls}">
      <button class="node ${state}" data-action="start-lesson" data-i="${i}"
        ${locked ? 'disabled' : ''} aria-label="${esc(l.n)}">${glyph}</button>
      <div class="node-label ${state} cn">${esc(l.n.replace('Elementary Chinese · ', ''))}<br>
        <span style="font-weight:700;color:var(--text-3)">${esc(l.d.split('·')[0].trim())}</span></div>
      ${i < LESSONS.length - 1 ? `<div class="connector ${done ? 'done' : ''}"></div>` : ''}
    </div>`;
  }).join('');

  return { nav:true, tab:'path', html:`<div class="screen">
    <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:6px">
      <div><div class="eyebrow">Your course</div><div class="h1">Learning path</div></div>
      <div style="display:flex;gap:8px">${streakPill()}${xpPill()}</div>
    </div>
    <p class="muted" style="margin-bottom:8px">${doneCount()} of ${LESSONS.length} lessons complete</p>
    ${bar(doneCount() / LESSONS.length * 100)}
    <div class="path">${nodes}</div>
  </div>` };
}

/* ---------------------------------------------------------------- lesson */
const L = { deck:[], i:0, right:0, answered:false };
function buildDeck(lessonIdx) {
  const lesson = LESSONS[lessonIdx];
  const pool = lesson.c.filter(w => w.t !== 'pattern');
  const base = pool.length >= 4 ? pool : lesson.c;
  return shuffle(base.slice()).slice(0, Math.min(10, base.length)).map(word => {
    const others = shuffle(base.filter(w => w.m !== word.m)).slice(0, 3);
    return { word, options: shuffle([word].concat(others)).map(o => o.m) };
  });
}
function screenLesson(lessonIdx) {
  const lesson = LESSONS[lessonIdx];
  if (!L.deck.length || L.lessonIdx !== lessonIdx) {
    L.lessonIdx = lessonIdx; L.deck = buildDeck(lessonIdx); L.i = 0; L.right = 0; L.answered = false;
  }
  const q = L.deck[L.i];
  const pct = Math.round(L.i / L.deck.length * 100);
  return { nav:false, html:`<div class="screen no-nav">
    <div class="lesson-top">
      <button class="btn btn-ghost btn-icon" data-action="close-lesson" aria-label="Leave">${ICO.close}</button>
      <div style="flex:1">${bar(pct)}</div>
      <span class="pill pill-yellow">⚡ ${S.xp}</span>
    </div>
    <div class="lesson-prompt">
      <div class="lesson-word cn ${q.word.c.length > 6 ? 'long' : ''}">${esc(q.word.c)}</div>
      <div class="lesson-py" id="lessonPy">${esc(q.word.p)}</div>
      <p class="muted" style="margin-top:14px">What does this mean?</p>
    </div>
    <div id="choiceBox">
      ${q.options.map((o, k) => `<button class="choice" data-action="answer" data-v="${esc(o)}"
        style="animation-delay:${k * 40}ms">${esc(o)}<span class="mark"></span></button>`).join('')}
    </div>
    <p class="muted" style="text-align:center;margin-top:6px">${esc(lesson.n)} · card ${L.i + 1} of ${L.deck.length}</p>
  </div>` };
}
function answer(value, el) {
  if (L.answered) return;
  L.answered = true;
  const q = L.deck[L.i];
  const correct = value === q.word.m;
  if (correct) L.right++;

  $$('#choiceBox .choice').forEach(b => {
    b.disabled = true;
    if (b.dataset.v === q.word.m) { b.classList.add('ok'); b.querySelector('.mark').textContent = '✓'; }
    if (b === el && !correct) { b.classList.add('no'); b.querySelector('.mark').textContent = '✕'; }
  });
  $('#lessonPy').classList.add('show');
  if (correct) {
    const r = el.getBoundingClientRect();
    xpBurst(r.right - 60, r.top - 6, 10);
  }
  showSheet(correct ? 'ok' : 'no', q, correct);
}

function showSheet(kind, q, correct) {
  const sheet = document.createElement('div');
  sheet.className = 'sheet';
  sheet.innerHTML = `
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:10px">
      <span style="font-size:30px">${correct ? '🎉' : '😢'}</span>
      <div>
        <div class="h2" style="color:${correct ? 'var(--green-dark)' : 'var(--red-dark)'}">
          ${correct ? 'Correct! 加油！' : 'Not quite'}</div>
        <div class="muted">${correct ? '+10 XP earned' : 'Here is the right answer'}</div>
      </div>
    </div>
    <div class="card" style="margin-bottom:14px">
      <div class="zh cn" style="font-size:17px;font-weight:800">${esc(q.word.c)}</div>
      <div class="py" style="margin-top:3px;color:var(--blue-dark);font-style:italic;font-weight:800">
        ${esc(q.word.p)}</div>
      <div class="muted" style="margin-top:2px">${esc(q.word.m)}</div>
      <div style="border-top:2px solid var(--line);margin-top:10px;padding-top:10px">
        <div class="zh cn">${esc(q.word.e[0])}</div>
        <div class="py" style="color:var(--blue-dark);font-style:italic;font-weight:800">
          ${esc(q.word.e[1])}</div>
        <div class="muted">${esc(q.word.e[2])}</div>
      </div>
    </div>
    <button class="btn btn-primary btn-block" data-action="next-card">
      ${L.i === L.deck.length - 1 ? 'See results' : 'Continue'}</button>`;
  const scrim = document.createElement('div');
  scrim.className = 'scrim';
  scrim.dataset.action = 'next-card';
  document.body.appendChild(scrim);
  document.body.appendChild(sheet);
  window.__sheet = [scrim, sheet];
}
function closeSheet() {
  (window.__sheet || []).forEach(n => n.remove());
  window.__sheet = null;
}
function nextCard() {
  closeSheet();
  if (!L.deck.length) return;
  if (L.i === L.deck.length - 1) return finishLesson();
  L.i++; L.answered = false;
  route();
}
function finishLesson() {
  const total = L.deck.length, right = L.right;
  const gained = right * 10;
  const perfect = right === total;
  const lesson = LESSONS[L.lessonIdx];

  S.xp += gained;
  S.dailyXp += gained;
  S.week[S.week.length - 1] += gained;
  if (S.lastDay !== todayKey()) {
    S.streak = S.lastDay === yesterday() ? S.streak + 1 : 1;
    S.lastDay = todayKey();
  }
  S.completed[L.lessonIdx] = true;
  if (perfect) S.achievements.perfect = todayKey();
  const unlocked = checkAchievements();
  save();

  RESULT = {
    lesson: lesson, gained: gained, right: right, total: total,
    accuracy: Math.round(right / total * 100), unlocked: unlocked
  };
  L.deck = [];
  go('complete');
}

let RESULT = null;
function screenComplete() {
  if (!RESULT) return { nav: true, tab: 'path', html: screenPath().html };
  const r = RESULT;
  return { nav: true, tab: 'path', html: `<div class="screen">
    <div class="center-screen" style="min-height:auto;padding:16px 0;gap:16px">
      <div class="splash-mark" style="width:96px;height:96px;border-radius:28px;font-size:44px">
        ${ICO.check}</div>
      <div class="h1">Lesson complete!</div>
      <p class="muted cn">${esc(r.lesson.n)} · ${esc(r.lesson.d)}</p>
      <div class="stat-grid" style="width:100%">
        <div class="stat"><div class="v" style="color:var(--yellow-dark)">+${r.gained}</div>
          <div class="k">XP earned</div></div>
        <div class="stat"><div class="v" style="color:var(--green-dark)">${r.accuracy}%</div>
          <div class="k">Accuracy</div></div>
        <div class="stat"><div class="v">${S.streak}</div><div class="k">Day streak</div></div>
        <div class="stat"><div class="v">${doneCount()}/${LESSONS.length}</div>
          <div class="k">Lessons done</div></div>
      </div>
      ${r.unlocked.length ? `<div class="card" style="width:100%;border-color:var(--yellow);
        background:var(--yellow-tint)"><div class="eyebrow" style="color:var(--yellow-dark)">
        New achievement</div>${r.unlocked.map(a => `<div style="display:flex;gap:10px;
        align-items:center;margin-top:8px"><span style="font-size:24px">${a.icon}</span>
        <div><div class="h3">${a.name}</div><div class="muted">${a.sub}</div></div></div>`).join('')}
        </div>` : ''}
      <button class="btn btn-primary btn-block" data-action="go" data-to="path">
        Back to the path</button>
    </div></div>` };
}

const yesterday = () => new Date(Date.now() - 864e5).toISOString().slice(0,10);

/* ---------------------------------------------------------------- stats */
function screenStats() {
  const max = Math.max(10, ...S.week);
  const days = ['Mon','Tue','Wed','Thu','Fri','Sat','Sun'];
  const week = S.week.map((v, i) => `
    <div class="col ${i === S.week.length - 1 ? 'today' : ''}">
      <i style="height:${Math.max(6, v / max * 100)}%"></i>
      <span>${days[i]}</span>
    </div>`).join('');
  const streakDays = ['M','T','W','T','F','S','S'].map((d, i) => {
    const done = i < Math.min(7, S.streak);
    const today = done && i === Math.min(6, S.streak - 1);
    return `<div class="streak-day ${today ? 'today' : done ? 'done' : ''}">${d}</div>`;
  }).join('');

  return { nav:true, tab:'stats', html:`<div class="screen">
    <div class="eyebrow">Progress</div>
    <div class="h1" style="margin-bottom:16px">Statistics</div>

    <div class="card" style="display:flex;align-items:center;gap:18px;margin-bottom:14px">
      ${ring(levelXp(), 'Lv ' + level(), levelXp() + ' / 100 XP')}
      <div style="flex:1">
        <div class="h3">Level ${level()}</div>
        <p class="muted" style="margin-top:2px">${S.xp} XP total</p>
        <div style="margin-top:10px">${bar(levelXp())}</div>
        <p class="muted" style="margin-top:8px">${100 - levelXp()} XP to level ${level() + 1}</p>
      </div>
    </div>

    <div class="card" style="margin-bottom:14px">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px">
        <div class="h3">This week</div><span class="muted">${S.week.reduce((a,b) => a+b, 0)} XP</span>
      </div>
      <div class="chart">${week}</div>
    </div>

    <div class="card" style="margin-bottom:14px">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px">
        <div class="h3">Streak</div><span class="pill pill-yellow">🔥 ${S.streak} days</span>
      </div>
      <div class="streak-strip">${streakDays}</div>
    </div>

    <div class="stat-grid">
      <div class="stat"><div class="v">${doneCount()}</div><div class="k">Lessons done</div></div>
      <div class="stat"><div class="v">${Object.keys(S.achievements).length}</div>
        <div class="k">Achievements</div></div>
      <div class="stat"><div class="v">${S.goal}</div><div class="k">Daily goal</div></div>
      <div class="stat"><div class="v">${Math.round(doneCount() / LESSONS.length * 100)}%</div>
        <div class="k">Course complete</div></div>
    </div>
  </div>` };
}

/* ---------------------------------------------------------------- achievements */
function screenAchievements() {
  const cards = ACHIEVEMENTS.map(a => {
    const on = !!S.achievements[a.id];
    return `<div class="ach ${on ? 'unlocked' : ''}">
      <div class="badge ${on ? '' : 'locked'}">${on ? a.icon : '🔒'}</div>
      <div class="h3" style="font-size:13.5px">${esc(a.name)}</div>
      <div class="muted" style="font-size:11.5px;text-align:center">${esc(a.sub)}</div>
      <span class="pill ${on ? 'pill-yellow' : ''}" style="height:26px;font-size:10.5px">
        ${on ? 'Unlocked' : 'Locked'}</span>
    </div>`;
  }).join('');
  return { nav:true, tab:'profile', html:`<div class="screen">
    ${topbar('Achievements', 'profile')}
    <p class="muted" style="margin-bottom:16px">
      ${Object.keys(S.achievements).length} of ${ACHIEVEMENTS.length} unlocked</p>
    ${bar(Object.keys(S.achievements).length / ACHIEVEMENTS.length * 100)}
    <div class="ach-grid" style="margin-top:16px">${cards}</div>
  </div>` };
}

/* ---------------------------------------------------------------- profile */
function screenProfile() {
  return { nav:true, tab:'profile', html:`<div class="screen">
    <div class="profile-head">
      <div class="avatar-lg">${esc(String(S.name)[0].toUpperCase())}</div>
      <div class="h1">${esc(S.name)}</div>
      <div style="display:flex;gap:8px">
        <span class="pill pill-green">Level ${level()}</span>
        <span class="pill pill-yellow">⚡ ${S.xp} XP</span>
        <span class="pill pill-orange" style="background:var(--orange-tint);
          border-color:var(--orange);color:#8A4A00">🔥 ${S.streak}</span>
      </div>
      <p class="muted">Learning since ${esc(S.joined)}</p>
    </div>

    <div class="stat-grid" style="margin-bottom:18px">
      <div class="stat"><div class="v">${doneCount()}</div><div class="k">Lessons</div></div>
      <div class="stat"><div class="v">${Object.keys(S.achievements).length}</div>
        <div class="k">Badges</div></div>
    </div>

    <div class="card" style="padding:6px 14px">
      <div class="row" data-action="go" data-to="class">
        <span style="font-size:20px">🏆</span>
        <span class="row-main"><span class="h3">Class league</span>
          <span class="row-sub">${esc(S.className)} · rank ${myRank().rank}</span></span>
        <span class="chev">›</span></div>
      <div class="row" data-action="go" data-to="achievements">
        <span style="font-size:20px">🏅</span>
        <span class="row-main"><span class="h3">Achievements</span>
          <span class="row-sub">${Object.keys(S.achievements).length} unlocked</span></span>
        <span class="chev">›</span></div>
      <div class="row" data-action="go" data-to="stats">
        <span style="font-size:20px">📊</span>
        <span class="row-main"><span class="h3">Statistics</span>
          <span class="row-sub">Weekly activity and level</span></span>
        <span class="chev">›</span></div>
      <div class="row" data-action="go" data-to="design">
        <span style="font-size:20px">🎨</span>
        <span class="row-main"><span class="h3">Design system</span>
          <span class="row-sub">Tokens and components</span></span>
        <span class="chev">›</span></div>
      <div class="row" data-action="go" data-to="settings">
        <span style="font-size:20px">⚙️</span>
        <span class="row-main"><span class="h3">Settings</span>
          <span class="row-sub">Theme, goals and reminders</span></span>
        <span class="chev">›</span></div>
    </div>
    <button class="btn btn-block" style="margin-top:14px" data-action="logout">Log out</button>
  </div>` };
}

/* ---------------------------------------------------------------- settings */
function screenSettings() {
  const themes = ['light','dark','system'];
  return { nav:true, tab:'profile', html:`<div class="screen">
    ${topbar('Settings', 'profile')}

    <div class="card" style="margin-bottom:14px">
      <div class="h3" style="margin-bottom:10px">Appearance</div>
      <div class="seg">${themes.map(t => `<button data-action="set-theme" data-v="${t}"
        aria-selected="${S.theme === t}">${t[0].toUpperCase() + t.slice(1)}</button>`).join('')}</div>
    </div>

    <div class="card" style="margin-bottom:14px">
      <div class="h3" style="margin-bottom:10px">Daily goal</div>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        ${[20,50,100].map(v => `<button class="chip" data-action="set-goal" data-v="${v}"
          aria-pressed="${S.goal === v}">${v} XP</button>`).join('')}
      </div>
    </div>

    <div class="card" style="padding:6px 14px;margin-bottom:14px">
      <div class="row" style="cursor:default">
        <span class="row-main"><span class="h3">Sound effects</span>
          <span class="row-sub">Feedback and celebration sounds</span></span>
        <button class="switch" data-action="toggle" data-key="sound"
          aria-checked="${S.sound}" aria-label="Sound"></button>
      </div>
      <div class="row" style="cursor:default">
        <span class="row-main"><span class="h3">Daily reminder</span>
          <span class="row-sub">A gentle nudge once a day</span></span>
        <button class="switch" data-action="toggle" data-key="reminders"
          aria-checked="${S.reminders}" aria-label="Reminders"></button>
      </div>
    </div>

    <div class="card" style="padding:6px 14px;margin-bottom:14px">
      <div class="row" data-action="toast-demo">
        <span style="font-size:20px">🔔</span>
        <span class="row-main"><span class="h3">Preview notification</span>
          <span class="row-sub">See how feedback looks</span></span>
        <span class="chev">›</span></div>
      <div class="row" data-action="go" data-to="design">
        <span style="font-size:20px">🎨</span>
        <span class="row-main"><span class="h3">Design system</span>
          <span class="row-sub">Colours, type and components</span></span>
        <span class="chev">›</span></div>
    </div>

    <button class="btn btn-danger btn-block" data-action="reset">Reset all progress</button>
    <p class="muted" style="text-align:center;margin-top:14px">
      汉步 Hanbu · built from your Semester 3 class slides</p>
  </div>` };
}

/* ---------------------------------------------------------------- design system screen */
function screenDesign() {
  const swatches = [
    ['Primary Green','#58CC02'],['Secondary','#89E219'],['Dark Green','#46A302'],
    ['Blue','#1CB0F6'],['Yellow','#FFC800'],['Red','#FF4B4B'],
    ['Orange','#FF9600'],['Purple','#CE82FF'],['Border','#E5E5E5']
  ];
  return { nav:false, html:`<div class="screen">
    ${topbar('Design system', 'profile')}

    <div class="h3" style="margin-bottom:8px">Colour tokens</div>
    <div class="swatches" style="margin-bottom:20px">
      ${swatches.map(([n, h]) => `<div class="swatch"><div class="chip-c" style="background:${h}"></div>
        <div class="meta">${n}<br>${h}</div></div>`).join('')}
    </div>

    <div class="h3" style="margin-bottom:8px">Type scale</div>
    <div class="card" style="margin-bottom:20px">
      <div class="display">Display 30</div>
      <div class="h1" style="margin-top:8px">Heading one</div>
      <div class="h2" style="margin-top:8px">Heading two</div>
      <div class="h3" style="margin-top:8px">Heading three</div>
      <div class="body" style="margin-top:8px">Body text for reading passages</div>
      <div class="muted" style="margin-top:6px">Secondary text and captions</div>
      <div class="eyebrow" style="margin-top:8px">Eyebrow label</div>
    </div>

    <div class="h3" style="margin-bottom:8px">Buttons</div>
    <div class="spec-row">
      <button class="btn btn-primary">Primary</button>
      <button class="btn">Secondary</button>
      <button class="btn btn-blue">Blue</button>
      <button class="btn btn-warn">Warning</button>
      <button class="btn btn-danger">Danger</button>
      <button class="btn btn-sm btn-primary">Small</button>
      <button class="btn" disabled>Disabled</button>
    </div>

    <div class="h3" style="margin:16px 0 8px">Pills and chips</div>
    <div class="spec-row">
      <span class="pill pill-green">Level 2</span>
      <span class="pill pill-yellow">⚡ 240 XP</span>
      <span class="pill pill-blue">Daily</span>
      <span class="pill pill-purple">Grammar</span>
      <button class="chip" aria-pressed="true">Selected</button>
      <button class="chip">Idle</button>
    </div>

    <div class="h3" style="margin:16px 0 8px">Progress</div>
    <div class="card" style="margin-bottom:12px">
      ${bar(64)}
      <div style="margin-top:12px">${bar(38, 'bar-blue')}</div>
      <div style="display:flex;gap:16px;align-items:center;margin-top:16px">
        ${ring(72,'72%','Goal')}
        <div><div class="h3">Progress ring</div>
          <div class="muted">Used for daily goal and level</div></div>
      </div>
    </div>

    <div class="h3" style="margin:16px 0 8px">Inputs and switches</div>
    <div class="card" style="margin-bottom:20px">
      <div class="field"><label>Email</label>
        <input class="input" placeholder="you@example.com"></div>
      <div style="display:flex;align-items:center;justify-content:space-between">
        <span class="body">Notifications</span>
        <button class="switch" aria-checked="true"></button>
      </div>
    </div>

    <div class="h3" style="margin-bottom:8px">Feedback</div>
    <button class="btn btn-block" data-action="toast-demo">Show a success toast</button>
  </div>` };
}

/* ---------------------------------------------------------------- router */
function route() {
  const hash = location.hash.replace(/^#\/?/, '') || 'splash';
  const [name, qs] = hash.split('?');
  const params = new URLSearchParams(qs || '');
  let screen;

  switch (name) {
    case 'splash':      screen = screenSplash(); break;
    case 'onboarding':  screen = screenOnboarding(+(params.get('step') || 0)); break;
    case 'login':       screen = screenLogin(); break;
    case 'signup':      screen = screenSignup(); break;
    case 'home':        screen = screenHome(); break;
    case 'path':        screen = screenPath(); break;
    case 'lesson':      screen = screenLesson(+(params.get('i') || 0)); break;
    case 'stats':       screen = screenStats(); break;
    case 'achievements':screen = screenAchievements(); break;
    case 'profile':     screen = screenProfile(); break;
    case 'settings':    screen = screenSettings(); break;
    case 'class':       screen = screenClass(); break;
    case 'design':      screen = screenDesign(); break;
    case 'complete':    screen = screenComplete(); break;
    default:            screen = screenSplash();
  }

  const gated = ['home','path','lesson','stats','achievements','profile','settings',
                 'class','complete','design'];
  if (gated.includes(name) && !S.authed && !S.guest) { go('login'); return; }

  document.getElementById('app').innerHTML = screen.html;
  renderNav(screen);
  window.scrollTo(0, 0);

  if (name === 'splash') {
    setTimeout(() => {
      if (location.hash.replace(/^#\/?/, '') !== 'splash') return;
      go(S.onboarded ? (S.authed || S.guest ? 'home' : 'login') : 'onboarding');
    }, 1500);
  }
}

function renderNav(screen) {
  const nav = document.getElementById('nav');
  if (!screen.nav) { nav.innerHTML = ''; nav.style.display = 'none'; return; }
  nav.style.display = 'grid';
  const items = [
    ['home','Home',ICO.home], ['path','Path',ICO.path], ['class','Class',ICO.trophy],
    ['stats','Stats',ICO.stats], ['profile','Profile',ICO.user]
  ];
  nav.innerHTML = items.map(([key, label, ico]) =>
    `<button data-action="go" data-to="${key}" ${screen.tab === key ? 'aria-current="page"' : ''}>
      ${ico}<span>${label}</span></button>`).join('');
}

/* ---------------------------------------------------------------- theme */
function applyTheme() {
  const dark = S.theme === 'dark' ||
    (S.theme === 'system' && window.matchMedia('(prefers-color-scheme: dark)').matches);
  document.documentElement.dataset.theme = dark ? 'dark' : 'light';
  const meta = document.querySelector('meta[name="theme-color"]');
  if (meta) meta.setAttribute('content', dark ? '#131F24' : '#FFFFFF');
}
window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', applyTheme);

/* ---------------------------------------------------------------- actions */
document.addEventListener('click', e => {
  const el = e.target.closest('[data-action]');
  if (!el) return;
  const a = el.dataset.action;

  switch (a) {
    case 'go': go(el.dataset.to); break;

    case 'onb-next': go('onboarding?step=' + (+el.dataset.step + 1)); break;
    case 'onb-skip': S.onboarded = true; save(); go('login'); break;
    case 'onb-done': S.onboarded = true; save(); go('login'); break;

    case 'login': {
      const email = $('#email'); const pass = $('#password');
      if (!email || !email.value || !pass || !pass.value) {
        toast('Fill in both fields to continue', 'err', '✋'); break;
      }
      S.authed = true; S.onboarded = true; S.guest = false;
      if (email && email.value) S.name = email.value.split('@')[0];
      save(); toast('Welcome back!', 'ok', '👋'); go('home'); break;
    }
    case 'signup': {
      const name = $('#name'), email = $('#email'), pass = $('#password');
      if (!name || !name.value) { toast('Add your name first', 'err', '✋'); break; }
      if (!email || !email.value.includes('@')) { toast('That email looks off', 'err', '✋'); break; }
      if (!pass || pass.value.length < 8) { toast('Use at least eight characters', 'err', '✋'); break; }
      S.name = name.value;
      const cn = $('#className'); if (cn && cn.value) S.className = cn.value;
      const cc = $('#classCode'); if (cc && cc.value) S.classCode = cc.value;
      S.authed = true; S.onboarded = true; S.guest = false;
      save(); toast('Joined ' + S.className + ' — 加油!', 'ok', '🎉'); go('home'); break;
    }
    case 'guest':
      S.guest = true; S.authed = true; S.onboarded = true; save();
      toast('Exploring as a guest', 'ok', '👀'); go('home'); break;

    case 'start-lesson': {
      const i = +el.dataset.i || 0;
      L.deck = []; go('lesson?i=' + i); break;
    }
    case 'answer': answer(el.dataset.v, el); break;
    case 'next-card': nextCard(); break;
    case 'close-lesson': closeSheet(); L.deck = []; go('path'); break;

    case 'set-theme':
      S.theme = el.dataset.v; save(); applyTheme(); route(); break;
    case 'set-goal':
      S.goal = +el.dataset.v; save();
      toast('Daily goal set to ' + S.goal + ' XP', 'ok', '🎯'); route(); break;
    case 'toggle': {
      const k = el.dataset.key;
      S[k] = !S[k]; save();
      toast((k === 'sound' ? 'Sound' : 'Reminders') + (S[k] ? ' on' : ' off'), 'ok', '🔔');
      route(); break;
    }
    case 'logout':
      S.authed = false; S.guest = false; save(); go('login'); break;
    case 'browse':
      go('lesson?i=' + nextLesson()); break;
    case 'toast-demo':
      toast('Nice work — that is one more word learned!', 'ok', '🎉'); break;
    case 'reset':
      if (confirm('Reset XP, streaks and achievements?')) {
        const theme = S.theme, name = S.name;
        S = Object.assign({}, DEFAULT_STATE, { theme, name, onboarded:true, authed:true });
        save(); toast('Progress reset', 'ok', '♻️'); go('home');
      }
      break;
  }
});

window.addEventListener('hashchange', route);

/* ---------------------------------------------------------------- boot */
applyTheme();
if (!location.hash) location.hash = '#/splash';
route();
