function getAbyssDatabase() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  if (!ss) return {};
  const sheets = ss.getSheets();
  const db = {};
  const validRoles = ['Main DPS', 'Sub-DPS', 'Support', 'DPS', 'Healer', 'Buffer'];

  sheets.forEach(sheet => {
    const name = sheet.getName();
    const values = sheet.getDataRange().getValues();
    let mode = '';

    const chambers = [];
    const characters = [];
    const rotations = [];
    const enemiesMap = {};
    const artifactsMap = {};
    const talentNotesMap = {};

    values.forEach(row => {
      const c0 = String(row[0] || '').trim();
      const c1 = String(row[1] || '').trim();
      const c2 = String(row[2] || '').trim();
      const c3 = String(row[3] || '').trim();
      const c6 = String(row[6] || '').trim();
      const c7 = String(row[7] || '').trim();

      if (!c0 || c0 === 'סך כוכבים שנצברו') {
        mode = '';
        return;
      }

      if (c0 === 'קומה') { mode = 'chambers'; return; }
      if (c0 === 'שם הדמות') { mode = 'characters'; return; }
      if (c0 === 'סוג יריב / שאלה') { mode = 'rotations'; return; }
      if (c0 === 'דמות (יריב)') { mode = 'enemies'; return; }
      if (c0 === 'דמות (ארטיפקט)') { mode = 'artifacts'; return; }
      if (c0 === 'דמות (טאלנט)') { mode = 'talentNotes'; return; }

      if (!mode) {
        if (c0.indexOf('קומה') === 0 && c2.indexOf('חדר') === 0) {
          mode = 'chambers';
        } else if (validRoles.indexOf(c1) !== -1 || c6.indexOf('#') === 0) {
          mode = 'characters';
        }
      }

      if (mode === 'chambers' && c2) {
        chambers.push({
          floor: c0,
          topic: c1,
          chamber: c2,
          subtopic: c3,
          stars: parseNum(row[4]),
          status: String(row[5] || '').trim(),
          notes: c6
        });
      } else if (mode === 'characters' && c1) {
        const talentsList = String(row[4] || 'יכולת בסיסית').split('|').map(s => s.trim()).filter(Boolean);
        const talentLevels = parseTalentLevels(row[3], talentsList.length);
        const computedLevel = talentLevels.reduce((acc, n) => acc + n, 0);
        characters.push({
          name: c0,
          role: c1,
          level: computedLevel || parseNum(row[2]) || 1,
          talentLevels: talentLevels,
          talents: talentsList,
          desc: String(row[5] || '').trim(),
          color: c6.indexOf('#') === 0 ? c6 : '#fbbf24',
          imageUrl: c7,
          enemies: [],
          artifacts: [],
          talentNotes: {}
        });
      } else if (mode === 'rotations' && c1) {
        rotations.push({ enemy: c0, team: c1, steps: c2 });
      } else if (mode === 'enemies' && c1) {
        const key = getBaseName(c0);
        if (!enemiesMap[key]) enemiesMap[key] = [];
        enemiesMap[key].push({ name: c1, tip: c2 });
      } else if (mode === 'artifacts' && c1) {
        const key = getBaseName(c0);
        if (!artifactsMap[key]) artifactsMap[key] = [];
        artifactsMap[key].push({ slot: c1, title: c2 || c1, sample: c3 });
      } else if (mode === 'talentNotes' && c1) {
        const key = getBaseName(c0);
        if (!talentNotesMap[key]) talentNotesMap[key] = {};
        talentNotesMap[key][c1] = c2;
      }
    });

    characters.forEach(ch => {
      const key = getBaseName(ch.name);
      ch.enemies = enemiesMap[key] || [];
      ch.artifacts = artifactsMap[key] || [];
      ch.talentNotes = talentNotesMap[key] || {};
    });

    if (chambers.length > 0 || characters.length > 0) {
      db[name] = { chambers, characters, rotations };
    }
  });

  return db;
}

function parseNum(val) {
  if (typeof val === 'number') return val;
  const cleaned = String(val || '').replace(',', '.').trim();
  const n = parseFloat(cleaned);
  return isNaN(n) ? 0 : n;
}

function parseTalentLevels(val, count) {
  const str = String(val || '').trim();
  if (!str) return Array(Math.max(1, count)).fill(1);
  const parts = str.split(',').map(s => parseInt(s.trim(), 10)).filter(n => !isNaN(n));
  if (parts.length === 0) return Array(Math.max(1, count)).fill(1);
  while (parts.length < count) parts.push(1);
  return parts;
}

function getBaseName(name) {
  return String(name || '').split('(')[0].trim();
}

// שליחה אוטומטית של ה-JSON אל GitHub דרך Contents API
// יש להגדיר ב-Script Properties את המפתחות: GITHUB_TOKEN, GITHUB_OWNER, GITHUB_REPO
// ואופציונלית: GITHUB_BRANCH (ברירת מחדל: main) ו-GITHUB_PATH (ברירת מחדל: data/abyss.json)
function pushAbyssJsonToGitHub() {
  const props = PropertiesService.getScriptProperties();
  const token = props.getProperty('GITHUB_TOKEN');
  const owner = props.getProperty('GITHUB_OWNER');
  const repo = props.getProperty('GITHUB_REPO');
  const branch = props.getProperty('GITHUB_BRANCH') || 'main';
  const path = props.getProperty('GITHUB_PATH') || 'data/abyss.json';

  if (!token || !owner || !repo) {
    throw new Error('חסרים GITHUB_TOKEN, GITHUB_OWNER או GITHUB_REPO ב-Script Properties');
  }

  const payloadObj = {
    updatedAt: new Date().toISOString(),
    db: getAbyssDatabase()
  };
  const jsonText = JSON.stringify(payloadObj, null, 2);
  const contentB64 = Utilities.base64Encode(jsonText, Utilities.Charset.UTF_8);

  const apiUrl = 'https://api.github.com/repos/' +
    encodeURIComponent(owner) + '/' +
    encodeURIComponent(repo) + '/contents/' +
    path.split('/').map(encodeURIComponent).join('/');

  let sha = null;
  const getResp = UrlFetchApp.fetch(apiUrl + '?ref=' + encodeURIComponent(branch), {
    method: 'get',
    headers: {
      'Authorization': 'Bearer ' + token,
      'Accept': 'application/vnd.github+json'
    },
    muteHttpExceptions: true
  });

  if (getResp.getResponseCode() === 200) {
    const existing = JSON.parse(getResp.getContentText());
    sha = existing.sha || null;
  }

  const body = {
    message: 'sync(abyss): live update from spreadsheet',
    content: contentB64,
    branch: branch
  };
  if (sha) body.sha = sha;

  const putResp = UrlFetchApp.fetch(apiUrl, {
    method: 'put',
    contentType: 'application/json',
    headers: {
      'Authorization': 'Bearer ' + token,
      'Accept': 'application/vnd.github+json'
    },
    payload: JSON.stringify(body),
    muteHttpExceptions: true
  });

  const code = putResp.getResponseCode();
  if (code !== 200 && code !== 201) {
    throw new Error('GitHub API error (' + code + '): ' + putResp.getContentText());
  }
}

// מפעיל אוטומטי כשמשנים תא בטבלה (דורש Trigger מסוג On change ב-Apps Script)
function onSpreadsheetChangeSync() {
  pushAbyssJsonToGitHub();
}
