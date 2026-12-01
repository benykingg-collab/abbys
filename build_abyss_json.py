<!DOCTYPE html>
<html dir="rtl" lang="he">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#090d1a">
<title>Spiral Abyss — מרכז שליטה חי</title>
<style>
  :root {
    --bg: #060913;
    --panel: rgba(15, 23, 42, 0.88);
    --panel2: rgba(30, 41, 59, 0.82);
    --border: rgba(148, 163, 184, 0.22);
    --gold: #fbbf24;
    --purple: #a855f7;
    --text: #f8fafc;
    --muted: #94a3b8;
    --accent: #38bdf8;
    --ok: #34d399;
    --warn: #fbbf24;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: system-ui, -apple-system, 'Segoe UI', sans-serif;
    background: radial-gradient(circle at 50% 0%, #1b2544 0%, #090d1a 55%, var(--bg) 100%);
    color: var(--text);
    padding: 18px;
    min-height: 100vh;
  }
  .container { max-width: 1120px; margin: 0 auto; }
  header {
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px;
    border-bottom: 1px solid var(--border); padding-bottom: 14px; margin-bottom: 16px;
  }
  .title-group { display: flex; flex-direction: column; gap: 4px; }
  h1 {
    margin: 0; font-size: 22px;
    background: linear-gradient(90deg, #fef08a, #fbbf24, #c084fc);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  }
  .sync-meta { font-size: 12px; color: var(--muted); }
  .sync-meta .live-dot {
    display: inline-block; width: 8px; height: 8px; border-radius: 50%;
    background: var(--ok); margin-left: 6px; box-shadow: 0 0 8px var(--ok);
  }
  .controls { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
  select, .tab-btn {
    background: var(--panel2); color: var(--text); border: 1px solid var(--border);
    padding: 8px 14px; border-radius: 10px; cursor: pointer; font-weight: 600; font-size: 13px;
    transition: all 0.2s;
  }
  .tab-btn.active {
    background: linear-gradient(135deg, #7c3aed, #4f46e5);
    border-color: #c084fc;
    box-shadow: 0 0 15px rgba(168, 85, 247, 0.35);
  }
  .refresh-btn { border-color: rgba(251, 191, 36, 0.45); color: #fde68a; }
  .refresh-btn:hover { background: rgba(251, 191, 36, 0.14); }
  .refresh-btn:disabled { opacity: 0.6; cursor: wait; }
  .hidden { display: none !important; }

  .banner-note {
    background: rgba(56, 189, 248, 0.1);
    border: 1px solid rgba(56, 189, 248, 0.35);
    color: #e0f2fe;
    padding: 10px 14px;
    border-radius: 12px;
    font-size: 12.5px;
    margin-bottom: 16px;
    line-height: 1.5;
  }
  .banner-note code {
    background: rgba(9, 13, 26, 0.75);
    padding: 2px 6px;
    border-radius: 6px;
    color: #fde68a;
    direction: ltr;
    display: inline-block;
  }

  .stats-bar {
    background: var(--panel); border: 1px solid var(--border); border-radius: 14px;
    padding: 14px 18px; margin-bottom: 18px; display: flex; justify-content: space-between;
    align-items: center; flex-wrap: wrap; gap: 12px;
  }
  .progress-wrap { flex: 1; min-width: 200px; background: #090d1a; height: 11px; border-radius: 999px; overflow: hidden; border: 1px solid var(--border); }
  .progress-fill { height: 100%; background: linear-gradient(90deg, #f59e0b, #fde047); transition: width 0.4s; }
  .floor-card { background: var(--panel); border: 1px solid var(--border); border-radius: 14px; padding: 15px; margin-bottom: 14px; }
  .floor-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; border-bottom: 1px solid var(--border); padding-bottom: 8px; }
  .floor-title { font-size: 16px; font-weight: 700; color: #fde68a; }
  .chambers-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(270px, 1fr)); gap: 10px; }
  .chamber { background: var(--panel2); border-radius: 10px; padding: 12px; border: 1px solid var(--border); }
  .chamber-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 5px; }
  .stars { color: var(--gold); font-weight: bold; font-size: 14px; }
  .note { font-size: 12px; color: #cbd5e1; background: rgba(6,9,19,0.65); padding: 6px 8px; border-radius: 6px; margin-top: 8px; border-right: 3px solid var(--purple); }

  .carousel-bar {
    display: flex; align-items: center; justify-content: center; gap: 10px;
    background: var(--panel); border: 1px solid var(--border); border-radius: 16px;
    padding: 10px 14px; margin-bottom: 16px;
  }
  .nav-arrow {
    width: 38px; height: 38px; border-radius: 50%; border: 1px solid var(--border);
    background: var(--panel2); color: #fde68a; font-size: 16px; font-weight: bold;
    cursor: pointer; display: flex; align-items: center; justify-content: center;
    transition: transform 0.15s, border-color 0.2s; flex-shrink: 0;
  }
  .nav-arrow:hover { transform: scale(1.08); border-color: var(--gold); }
  .avatar-strip { display: flex; gap: 12px; overflow-x: auto; padding: 6px 8px; scrollbar-width: none; align-items: center; }
  .avatar-strip::-webkit-scrollbar { display: none; }
  .avatar-item {
    position: relative; width: 60px; height: 60px; border-radius: 50%;
    background: #0f172a; border: 2px solid rgba(148,163,184,0.35);
    cursor: pointer; flex-shrink: 0; transition: all 0.22s;
    display: flex; align-items: center; justify-content: center;
  }
  .avatar-item.active { transform: scale(1.13); border-color: var(--accent); box-shadow: 0 0 18px var(--accent); }
  .avatar-crop-circle {
    width: 54px; height: 54px; border-radius: 50%; overflow: hidden;
    position: relative; display: flex; align-items: center; justify-content: center;
    background: radial-gradient(circle, rgba(255,255,255,0.08), rgba(9,13,26,0.9));
  }
  .avatar-crop-circle img { width: 100%; height: 100%; object-fit: cover; transition: transform 0.2s, object-position 0.2s; }
  .avatar-crop-circle svg { width: 100%; height: 100%; }
  .avatar-lv {
    position: absolute; bottom: -6px; background: #090d1a; border: 1px solid var(--border);
    color: #fde68a; font-size: 10px; font-weight: 700; padding: 1px 6px; border-radius: 999px; z-index: 3;
  }

  .genshin-stage { display: grid; grid-template-columns: 210px 1fr 360px; gap: 16px; align-items: stretch; }
  @media (max-width: 920px) { .genshin-stage { grid-template-columns: 1fr; } }
  .side-menu {
    background: var(--panel); border: 1px solid var(--border); border-radius: 16px;
    padding: 12px; display: flex; flex-direction: column; gap: 8px;
  }
  .menu-item {
    display: flex; align-items: center; gap: 10px; padding: 11px 12px;
    border-radius: 12px; border: 1px solid transparent; background: transparent;
    color: var(--muted); font-size: 14px; font-weight: 600; cursor: pointer;
    text-align: right; transition: all 0.2s;
  }
  .menu-item:hover { background: rgba(255,255,255,0.04); color: var(--text); }
  .menu-item.active {
    background: linear-gradient(90deg, rgba(255,255,255,0.12), rgba(255,255,255,0.03));
    border-color: var(--accent); color: #fff; box-shadow: inset 3px 0 0 var(--accent);
  }
  .menu-diamond { width: 10px; height: 10px; transform: rotate(45deg); border: 1.5px solid currentColor; flex-shrink: 0; }
  .menu-item.active .menu-diamond { background: var(--accent); border-color: var(--accent); }

  .portrait-stage {
    position: relative; background: radial-gradient(circle at 50% 45%, rgba(56,189,248,0.16), rgba(15,23,42,0.88) 70%);
    border: 1px solid var(--border); border-radius: 18px; padding: 18px;
    display: flex; flex-direction: column; align-items: center; justify-content: space-between;
    min-height: 450px; overflow: hidden;
  }
  .stage-header { width: 100%; display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; z-index: 2; }
  .char-title-box h2 { margin: 0; font-size: 22px; color: #fff; text-shadow: 0 2px 10px rgba(0,0,0,0.6); }
  .char-academic-sub {
    margin-top: 4px;
    font-size: 13.5px;
    font-weight: 600;
    color: #e2e8f0;
    line-height: 1.4;
  }
  .char-role-pill {
    display: inline-block; margin-top: 6px; font-size: 11px; font-weight: 700;
    padding: 3px 10px; border-radius: 999px; background: rgba(15,23,42,0.85);
    border: 1px solid var(--accent); color: var(--accent);
  }
  .stage-lv-badge { background: rgba(9,13,26,0.88); border: 1px solid var(--gold); padding: 6px 12px; border-radius: 12px; text-align: center; flex-shrink: 0; }
  .stage-lv-badge span { display: block; font-size: 10px; color: var(--muted); }
  .stage-lv-badge strong { font-size: 18px; color: var(--gold); }
  .hero-art-wrap {
    width: 280px; height: 295px; display: flex; align-items: center; justify-content: center;
    z-index: 2; filter: drop-shadow(0 14px 26px rgba(0,0,0,0.7)); transition: transform 0.3s ease;
  }
  .hero-art-wrap svg { width: 100%; height: 100%; }
  .hero-art-wrap img { max-width: 100%; max-height: 100%; object-fit: contain; border-radius: 12px; }

  .detail-panel { background: var(--panel); border: 1px solid var(--border); border-radius: 16px; padding: 16px; display: flex; flex-direction: column; gap: 12px; }
  .detail-heading { font-size: 16px; font-weight: 700; color: #fde68a; border-bottom: 1px solid var(--border); padding-bottom: 8px; margin: 0; }
  .stat-row { display: flex; justify-content: space-between; align-items: center; gap: 10px; background: var(--panel2); padding: 9px 12px; border-radius: 10px; font-size: 13px; }
  .desc-card { background: var(--panel2); padding: 12px; border-radius: 10px; font-size: 13px; line-height: 1.6; color: #e2e8f0; border-right: 3px solid var(--accent); }
  .enemy-card { background: var(--panel2); border: 1px solid var(--border); border-radius: 12px; padding: 10px 12px; display: flex; gap: 10px; align-items: flex-start; }
  .artifact-slots { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; }
  .art-slot { background: var(--panel2); border: 1.5px solid var(--border); border-radius: 12px; padding: 8px 4px; text-align: center; cursor: pointer; transition: all 0.2s; }
  .art-slot.active { border-color: var(--gold); background: rgba(251,191,36,0.12); }
  .template-box { background: #090d1a; border: 1px solid rgba(251,191,36,0.4); border-radius: 12px; padding: 12px; font-size: 12.5px; line-height: 1.65; color: #f8fafc; }
  .template-box pre { margin: 8px 0 0 0; white-space: pre-wrap; font-family: inherit; background: rgba(30,41,59,0.65); padding: 8px 10px; border-radius: 8px; color: #fde68a; }
  .talent-card { background: var(--panel2); border: 1px solid var(--border); border-radius: 12px; padding: 10px 12px; display: flex; gap: 10px; align-items: center; }
  .talent-lv-pill { background: rgba(251,191,36,0.15); border: 1px solid var(--gold); color: var(--gold); font-size: 11px; font-weight: 800; padding: 2px 8px; border-radius: 999px; }
</style>
</head>
<body>
<div class="container">
  <header>
    <div class="title-group">
      <h1>⚔️ Spiral Abyss — מרכז שליטה חי</h1>
      <div id="syncMeta" class="sync-meta"><span class="live-dot"></span>ממתין לסנכרון נתונים...</div>
    </div>
    <div class="controls">
      <select id="subjectSelect" onchange="onSubjectChange()"></select>
      <button id="btnMap" class="tab-btn active" onclick="switchMainTab('map')">מפת האביס</button>
      <button id="btnRoster" class="tab-btn" onclick="switchMainTab('roster')">דמויות ורוטציות</button>
      <button id="btnRefresh" class="tab-btn refresh-btn" onclick="syncFromSource(true)">🔄 סנכרן עכשיו</button>
    </div>
  </header>

  <div id="setupBanner" class="banner-note hidden">
    הגדר מקור נתונים ב-<code>index.html</code> (או דרך הפרמטר <code>?dataUrl=...</code>):
    אפשר להצביע ישירות על קובץ <code>data/abyss.json</code> במאגר (שמתעדכן אוטומטית על ידי GitHub Actions).
  </div>

  <div id="viewMap">
    <div class="stats-bar">
      <div><strong id="starSummary" style="color:#fbbf24;font-size:18px;"></strong></div>
      <div class="progress-wrap"><div id="progressFill" class="progress-fill"></div></div>
      <div id="pctLabel" style="font-weight:bold;color:#cbd5e1;"></div>
    </div>
    <div id="floorsContainer"></div>
  </div>

  <div id="viewRoster" class="hidden">
    <div class="carousel-bar">
      <button class="nav-arrow" onclick="stepChar(-1)">►</button>
      <div id="avatarStrip" class="avatar-strip"></div>
      <button class="nav-arrow" onclick="stepChar(1)">◄</button>
    </div>

    <div class="genshin-stage">
      <div class="side-menu">
        <button class="menu-item active" data-sub="stats" onclick="switchSubTab('stats')"><span class="menu-diamond"></span><span>מאפיינים ורמה</span></button>
        <button class="menu-item" data-sub="enemies" onclick="switchSubTab('enemies')"><span class="menu-diamond"></span><span>יריבים (התאמה)</span></button>
        <button class="menu-item" data-sub="artifacts" onclick="switchSubTab('artifacts')"><span class="menu-diamond"></span><span>ארטיפקטים (כתיבה)</span></button>
        <button class="menu-item" data-sub="talents" onclick="switchSubTab('talents')"><span class="menu-diamond"></span><span>טאלנטים (וריאציות)</span></button>
      </div>

      <div id="portraitStage" class="portrait-stage">
        <div class="stage-header">
          <div class="char-title-box">
            <h2 id="charNameTitle"></h2>
            <div id="charAcademicSub" class="char-academic-sub"></div>
            <span id="charRoleBadge" class="char-role-pill"></span>
          </div>
          <div class="stage-lv-badge">
            <span>רמה ממוצעת</span>
            <strong id="charLevelBadge"></strong>
          </div>
        </div>
        <div id="heroArtWrap" class="hero-art-wrap"></div>
        <div></div>
      </div>

      <div id="detailPanel" class="detail-panel"></div>
    </div>
  </div>
</div>

<script>
  const CONFIG = {
    dataUrl: './data/abyss.json',
    autoRefreshMs: 60000
  };

  let DB = {};
  let currentCharIdx = 0;
  let currentSubTab = 'stats';
  let currentArtifactIdx = 0;
  const subjectSelect = document.getElementById('subjectSelect');

  function getResolvedDataUrl() {
    const params = new URLSearchParams(window.location.search);
    return (params.get('dataUrl') || CONFIG.dataUrl || '').trim();
  }

  function splitCharacterName(rawName) {
    const s = String(rawName || '').trim();
    const idx = s.indexOf('(');
    if (idx !== -1 && s.endsWith(')')) {
      return {
        displayName: s.slice(0, idx).trim() || s,
        academicTitle: s.slice(idx + 1, -1).trim()
      };
    }
    return { displayName: s, academicTitle: '' };
  }

  function normalizeDbShape(raw) {
    if (!raw) return {};
    const root = raw.db && typeof raw.db === 'object' ? raw.db : raw;
    const clean = {};
    Object.keys(root).forEach(sub => {
      const entry = root[sub] || {};
      const chambers = Array.isArray(entry.chambers) ? entry.chambers.map(c => ({
        floor: String(c.floor || '').trim(),
        topic: String(c.topic || '').trim(),
        chamber: String(c.chamber || '').trim(),
        subtopic: String(c.subtopic || '').trim(),
        stars: Number(c.stars) || 0,
        status: String(c.status || '').trim(),
        notes: String(c.notes || '').trim()
      })) : [];

      const characters = Array.isArray(entry.characters) ? entry.characters.map(ch => {
        const parsedName = splitCharacterName(ch.name);
        const displayName = String(ch.displayName || parsedName.displayName).trim();
        const academicTitle = String(ch.academicTitle || parsedName.academicTitle).trim();
        const talents = Array.isArray(ch.talents) ? ch.talents : ['יכולת בסיסית'];
        const talentLevels = Array.isArray(ch.talentLevels) ? ch.talentLevels.map(n => Number(n) || 10) : talents.map(() => 10);
        const sumLv = talentLevels.reduce((a, b) => a + b, 0);
        const avgLv = talentLevels.length ? Math.round(sumLv / talentLevels.length) : 10;
        return {
          name: String(ch.name || '').trim(),
          displayName,
          academicTitle,
          role: String(ch.role || 'Support').trim(),
          level: avgLv || Number(ch.level) || 10,
          talentLevels,
          talents,
          desc: String(ch.desc || '').trim(),
          color: String(ch.color || '#fbbf24').trim(),
          imageUrl: String(ch.imageUrl || '').trim(),
          enemies: Array.isArray(ch.enemies) ? ch.enemies : [],
          artifacts: Array.isArray(ch.artifacts) ? ch.artifacts : [],
          talentNotes: ch.talentNotes && typeof ch.talentNotes === 'object' ? ch.talentNotes : {}
        };
      }) : [];

      const rotations = Array.isArray(entry.rotations) ? entry.rotations : [];
      if (chambers.length > 0 || characters.length > 0) {
        clean[sub] = { chambers, characters, rotations };
      }
    });
    return clean;
  }

  async function syncFromSource(manual) {
    const btn = document.getElementById('btnRefresh');
    const meta = document.getElementById('syncMeta');
    const banner = document.getElementById('setupBanner');
    const url = getResolvedDataUrl();

    if (!url) {
      banner.classList.remove('hidden');
      meta.innerHTML = '<span class="live-dot" style="background:#f97316;box-shadow:none;"></span>לא הוגדר מקור נתונים';
      return;
    }
    banner.classList.add('hidden');

    if (btn && manual) {
      btn.disabled = true;
      btn.textContent = '⏳ מסנכרן...';
    }

    try {
      const sep = url.indexOf('?') === -1 ? '?' : '&';
      const bustUrl = url + sep + '_t=' + Date.now();
      const res = await fetch(bustUrl, { cache: 'no-store' });
      if (!res.ok) throw new Error('HTTP ' + res.status);
      const json = await res.json();
      const parsed = normalizeDbShape(json);
      if (Object.keys(parsed).length > 0) {
        const prevSub = subjectSelect.value;
        DB = parsed;
        subjectSelect.innerHTML = '';
        Object.keys(DB).forEach(sub => {
          const opt = document.createElement('option');
          opt.value = sub;
          opt.textContent = sub;
          subjectSelect.appendChild(opt);
        });
        if (prevSub && DB[prevSub]) subjectSelect.value = prevSub;
        renderMap();
        renderCharacterScreen();
        const nowStr = new Date().toLocaleTimeString('he-IL', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
        meta.innerHTML = '<span class="live-dot"></span>מסונכרן חי מול ה-JSON · עודכן ב-' + nowStr;
      }
      if (btn && manual) {
        btn.textContent = '✅ מסונכרן!';
        setTimeout(() => { btn.textContent = '🔄 סנכרן עכשיו'; btn.disabled = false; }, 1400);
      }
    } catch (err) {
      meta.innerHTML = '<span class="live-dot" style="background:#f43f5e;box-shadow:none;"></span>שגיאת טעינה (' + err.message + ')';
      if (btn && manual) {
        btn.textContent = '🔄 סנכרן עכשיו';
        btn.disabled = false;
      }
    }
  }

  function renderEmblemSvg(name, color) {
    const letter = String(name || '?').trim().charAt(0);
    return '<svg viewBox="0 0 260 260" xmlns="http://www.w3.org/2000/svg">' +
      '<polygon points="130,22 238,130 130,238 22,130" fill="rgba(15,23,42,0.78)" stroke="' + color + '" stroke-width="3"/>' +
      '<circle cx="130" cy="130" r="78" fill="none" stroke="#fde68a" stroke-width="1.5" stroke-dasharray="6 5"/>' +
      '<text x="130" y="156" text-anchor="middle" fill="#f8fafc" font-size="82" font-weight="800" font-family="system-ui">' + letter + '</text>' +
    '</svg>';
  }

  function onSubjectChange() { currentCharIdx = 0; currentArtifactIdx = 0; renderMap(); renderCharacterScreen(); }
  function switchMainTab(tab) {
    document.getElementById('viewMap').classList.toggle('hidden', tab !== 'map');
    document.getElementById('viewRoster').classList.toggle('hidden', tab !== 'roster');
    document.getElementById('btnMap').classList.toggle('active', tab === 'map');
    document.getElementById('btnRoster').classList.toggle('active', tab === 'roster');
    if (tab === 'roster') renderCharacterScreen();
  }
  function stepChar(delta) {
    const chars = (DB[subjectSelect.value] || { characters: [] }).characters;
    if (!chars.length) return;
    currentCharIdx = (currentCharIdx + delta + chars.length) % chars.length;
    currentArtifactIdx = 0;
    renderCharacterScreen();
  }
  function selectChar(idx) { currentCharIdx = idx; currentArtifactIdx = 0; renderCharacterScreen(); }
  function switchSubTab(sub) {
    currentSubTab = sub;
    document.querySelectorAll('.menu-item').forEach(btn => btn.classList.toggle('active', btn.getAttribute('data-sub') === sub));
    renderDetailPanel();
  }

  function renderMap() {
    const data = DB[subjectSelect.value] || { chambers: [] };
    const totalStars = data.chambers.reduce((s, c) => s + c.stars, 0);
    const maxStars = data.chambers.length * 3;
    const pct = maxStars ? Math.round((totalStars / maxStars) * 100) : 0;

    document.getElementById('starSummary').textContent = '★ ' + totalStars + ' / ' + maxStars + ' כוכבים';
    document.getElementById('progressFill').style.width = pct + '%';
    document.getElementById('pctLabel').textContent = pct + '% הושלם';

    const grouped = {};
    data.chambers.forEach(c => {
      const key = c.floor + ' — ' + c.topic;
      if (!grouped[key]) grouped[key] = [];
      grouped[key].push(c);
    });

    const floorsEl = document.getElementById('floorsContainer');
    floorsEl.innerHTML = '';
    Object.keys(grouped).forEach(fKey => {
      const list = grouped[fKey];
      const fStars = list.reduce((s, c) => s + c.stars, 0);
      const card = document.createElement('div');
      card.className = 'floor-card';
      card.innerHTML = '<div class="floor-header"><span class="floor-title">' + fKey + '</span><span class="stars">★ ' + fStars + ' / ' + (list.length * 3) + '</span></div>' +
        '<div class="chambers-grid">' + list.map(c =>
          '<div class="chamber"><div class="chamber-top"><strong>' + c.chamber + '</strong><span class="stars">★ ' + c.stars + ' / 3</span></div>' +
          '<div style="font-size:14px;color:#e2e8f0;">' + c.subtopic + '</div>' +
          (c.notes ? '<div class="note">' + c.notes + '</div>' : '') + '</div>'
        ).join('') + '</div>';
      floorsEl.appendChild(card);
    });
  }

  function renderCharacterScreen() {
    const data = DB[subjectSelect.value] || { characters: [], rotations: [] };
    const chars = data.characters;
    if (!chars.length) return;
    if (currentCharIdx >= chars.length) currentCharIdx = 0;

    const ch = chars[currentCharIdx];
    document.documentElement.style.setProperty('--accent', ch.color);

    const strip = document.getElementById('avatarStrip');
    strip.innerHTML = '';
    chars.forEach((item, idx) => {
      const div = document.createElement('div');
      div.className = 'avatar-item' + (idx === currentCharIdx ? ' active' : '');
      div.title = item.academicTitle ? (item.displayName + ' — ' + item.academicTitle) : item.displayName;
      div.onclick = () => selectChar(idx);
      const circle = document.createElement('div');
      circle.className = 'avatar-crop-circle';
      circle.innerHTML = renderEmblemSvg(item.displayName, item.color);
      const lvTag = document.createElement('span');
      lvTag.className = 'avatar-lv';
      lvTag.textContent = 'Lv.' + item.level;
      div.appendChild(circle);
      div.appendChild(lvTag);
      strip.appendChild(div);
    });

    document.getElementById('charNameTitle').textContent = ch.displayName;
    const subEl = document.getElementById('charAcademicSub');
    subEl.textContent = ch.academicTitle || '';
    subEl.classList.toggle('hidden', !ch.academicTitle);
    document.getElementById('charRoleBadge').textContent = ch.role;
    document.getElementById('charLevelBadge').textContent = 'Lv. ' + ch.level;
    document.getElementById('portraitStage').style.background = 'radial-gradient(circle at 50% 45%, ' + ch.color + '33, rgba(15,23,42,0.92) 72%)';
    document.getElementById('heroArtWrap').innerHTML = renderEmblemSvg(ch.displayName, ch.color);

    renderDetailPanel();
  }

  function renderDetailPanel() {
    const data = DB[subjectSelect.value] || { characters: [], rotations: [] };
    const ch = data.characters[currentCharIdx];
    if (!ch) return;
    const panel = document.getElementById('detailPanel');

    if (currentSubTab === 'stats') {
      const maxLevel = 100;
      panel.innerHTML =
        '<h3 class="detail-heading">📊 מאפייני דמות ורמה</h3>' +
        (ch.academicTitle ? '<div class="stat-row"><span>נושא אקדמי במבחן</span><strong style="color:#e2e8f0;text-align:left;">' + ch.academicTitle + '</strong></div>' : '') +
        '<div class="stat-row"><span>רמה ממוצעת (מתוך 100)</span><strong style="color:#fbbf24;">Lv. ' + ch.level + ' / ' + maxLevel + '</strong></div>' +
        '<div class="stat-row"><span>תפקיד בצוות</span><strong style="color:' + ch.color + ';">' + ch.role + '</strong></div>' +
        '<div class="stat-row"><span>מספר וריאציות (טאלנטים)</span><strong>' + ch.talents.length + ' טאלנטים</strong></div>' +
        '<div class="desc-card"><strong>תפקיד מבצעי:</strong><br>' + (ch.desc || 'לא הוזן תיאור בגיליון.') + '</div>';
    } else if (currentSubTab === 'enemies') {
      panel.innerHTML = '<h3 class="detail-heading">🎯 יריבים שנגדם הדמות עובדת</h3>' +
        (ch.enemies.length
          ? ch.enemies.map(en => '<div class="enemy-card"><div><strong style="font-size:13.5px;color:#fda4af;">' + en.name + '</strong><div style="font-size:12px;color:#cbd5e1;margin-top:3px;">' + en.tip + '</div></div></div>').join('')
          : '<div class="desc-card">אין יריבים מוגדרים בטבלה לדמות זו.</div>');
    } else if (currentSubTab === 'artifacts') {
      if (!ch.artifacts.length) {
        panel.innerHTML = '<h3 class="detail-heading">🏺 ארטיפקטים</h3><div class="desc-card">אין ארטיפקטים מוגדרים בטבלה לדמות זו.</div>';
        return;
      }
      if (currentArtifactIdx >= ch.artifacts.length) currentArtifactIdx = 0;
      const selectedArt = ch.artifacts[currentArtifactIdx];
      panel.innerHTML =
        '<h3 class="detail-heading">🏺 ארטיפקטים — דוגמאות כתיבה</h3>' +
        '<div class="artifact-slots">' +
          ch.artifacts.map((a, idx) => '<div class="art-slot ' + (idx === currentArtifactIdx ? 'active' : '') + '" onclick="selectArtifact(' + idx + ')"><span>' + a.slot + '</span></div>').join('') +
        '</div>' +
        '<div class="template-box"><strong style="color:' + ch.color + ';">' + selectedArt.slot + ' — ' + selectedArt.title + '</strong><pre>' + selectedArt.sample + '</pre></div>';
    } else if (currentSubTab === 'talents') {
      panel.innerHTML =
        '<h3 class="detail-heading">✨ טאלנטים — וריאציות שימוש</h3>' +
        ch.talents.map((tName, idx) => {
          const tLv = ch.talentLevels[idx] || 10;
          const note = (ch.talentNotes && ch.talentNotes[tName]) || 'וריאציית הפעלה של הדמות.';
          return '<div class="talent-card"><div style="flex:1;"><div style="display:flex;justify-content:space-between;"><strong style="font-size:13.5px;">' + tName + '</strong><span class="talent-lv-pill">Lv. ' + tLv + ' / 100</span></div><div style="font-size:12px;color:#cbd5e1;margin-top:3px;">' + note + '</div></div></div>';
        }).join('');
    }
  }

  function selectArtifact(idx) { currentArtifactIdx = idx; renderDetailPanel(); }

  syncFromSource(false);
  if (CONFIG.autoRefreshMs > 0) {
    setInterval(() => syncFromSource(false), CONFIG.autoRefreshMs);
  }
</script>
</body>
</html>
