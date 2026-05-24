# MBTI64 Team Builder 実装計画

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `C:\Users\norih\mbti64\team.html` を1ファイルで実装し、MBTI64コードからチームの相性・特性・仕事アドバイスを可視化するワークショップツールを完成させる。

**Architecture:** 既存の `mbti64/` リポジトリに `team.html` を追加する。すべてのHTML・CSS・JavaScript を1ファイルに内包し、外部依存は Chart.js v4・html2canvas・Google Fonts のCDNのみ。データは `localStorage` に自動保存し、PNG/JSON エクスポートに対応する。

**Tech Stack:** Vanilla JS (ES2020)、Chart.js v4 (CDN)、html2canvas (CDN)、Google Fonts (Playfair Display + Inter)、GitHub Pages

**参照ファイル:**
- 設計仕様書: `docs/superpowers/specs/2026-05-24-mbti64-team-builder-design.md`
- COMPAT{}データ: `index.html` 行1493〜1510
- デザインモックアップ: `docs/superpowers/specs/` に v7 モックアップあり

---

## ファイル構成

| ファイル | 操作 | 役割 |
|---|---|---|
| `team.html` | **新規作成** | すべてのHTML・CSS・JSを内包する単一ファイル |

`team.html` 内の論理セクション（実装順）:

```
team.html
├── <head>       : CDN読み込み・CSS変数・レイアウト・コンポーネントCSS
├── <body>       : 3カラムHTMLスケルトン
└── <script>
    ├── DATA     : COMPAT・SUBTYPE_MODIFIERS・WORK_STYLE・ROLE_ADVICE・COMM_GUIDE
    ├── STATE    : members配列・currentTab
    ├── CALC     : calcCompat・calcTeamScore・calcMetrics・calcPhase
    ├── RENDER   : renderAll・renderMembers・renderRadar・renderMatrix・renderRight・renderAdvice
    ├── EVENTS   : addMember・removeMember・switchTab・simulate
    ├── STORAGE  : save・load・showResumePrompt
    └── EXPORT   : exportPNG・exportJSON
```

---

## Task 1: HTML Shell + CSS Design System

**Files:**
- Create: `C:\Users\norih\mbti64\team.html`

- [ ] **Step 1: HTMLシェルを作成する**

```html
<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>MBTI64 Team Builder</title>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;1,400&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/chart.js@4/dist/chart.umd.min.js" defer></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js" defer></script>
<style>
:root {
  --bg:         #eef2f7;
  --sidebar:    #ffffff;
  --main:       #f8fafc;
  --panel:      #ffffff;
  --card:       #ffffff;
  --card2:      #f1f5f9;
  --border:     #e2e8f0;
  --border2:    #cbd5e1;
  --text:       #1e293b;
  --text2:      #334155;
  --sub:        #475569;
  --muted:      #64748b;
  --accent:     #6d28d9;
  --accent-bg:  #ede9fe;
  --accent-s:   #8b5cf6;
  --green:      #166534;
  --green-bg:   #dcfce7;
  --yellow:     #92400e;
  --yellow-bg:  #fef3c7;
  --red:        #991b1b;
  --red-bg:     #fee2e2;
  --purple:     #5b21b6;
  --purple-bg:  #ede9fe;
  --shadow:     0 1px 3px rgba(0,0,0,.08), 0 1px 2px rgba(0,0,0,.05);
  --shadow-md:  0 4px 12px rgba(0,0,0,.08);
}
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
body {
  font-family: 'Inter', 'Hiragino Sans', sans-serif;
  background: var(--bg);
  color: var(--text);
  font-size: 13px;
  line-height: 1.6;
  -webkit-font-smoothing: antialiased;
  min-height: 100vh;
}

/* ── Layout ── */
.app-wrap { max-width: 1280px; margin: 0 auto; padding: 16px; }
.app-frame {
  border: 1px solid var(--border2);
  border-radius: 10px;
  overflow: hidden;
  box-shadow: var(--shadow-md);
  background: var(--card);
}
.topbar {
  background: var(--card);
  border-bottom: 1px solid var(--border);
  padding: 14px 24px;
  display: flex; align-items: center; gap: 16px;
}
.app-title {
  font-family: 'Playfair Display', Georgia, serif;
  font-size: 19px; font-weight: 400;
  color: var(--text); letter-spacing: .03em;
}
.app-title em { font-style: italic; color: var(--accent); }
.topbar-badge {
  font-size: 11px; font-weight: 600;
  background: var(--accent-bg); color: var(--accent);
  padding: 3px 10px; border-radius: 20px;
}
.topbar-sub { margin-left: auto; font-size: 11px; color: var(--muted); }
.app-body {
  display: grid;
  grid-template-columns: 210px 1fr 212px;
  min-height: 560px;
}

/* ── Sidebar ── */
.sidebar {
  background: var(--sidebar);
  border-right: 1px solid var(--border);
  padding: 14px;
  display: flex; flex-direction: column; gap: 5px;
  overflow-y: auto;
}
.section-label {
  font-size: 10px; text-transform: uppercase;
  letter-spacing: .14em; color: var(--muted);
  margin-bottom: 6px; font-weight: 600;
}

/* ── Main Area ── */
.main-area { display: flex; flex-direction: column; background: var(--main); }
.tab-bar {
  display: flex; border-bottom: 1px solid var(--border);
  padding: 0 16px; background: var(--card);
}
.tab {
  font-size: 11px; padding: 13px 14px 11px;
  color: var(--muted); cursor: pointer;
  letter-spacing: .08em; text-transform: uppercase;
  border-bottom: 2px solid transparent; margin-bottom: -1px;
  font-weight: 500; transition: color .15s;
}
.tab.active { color: var(--accent); border-bottom-color: var(--accent); }
.tab-content { display: none; flex: 1; flex-direction: column; }
.tab-content.active { display: flex; }

/* ── Right Panel ── */
.right-panel {
  background: var(--panel);
  border-left: 1px solid var(--border);
  padding: 14px; display: flex;
  flex-direction: column; gap: 14px;
  overflow-y: auto;
}
.panel-title {
  font-size: 10px; text-transform: uppercase;
  letter-spacing: .12em; color: var(--muted);
  margin-bottom: 8px; font-weight: 600;
}
.divider { height: 1px; background: var(--border); flex-shrink: 0; }
</style>
</head>
<body>
<div class="app-wrap">
  <div class="app-frame">
    <div class="topbar">
      <div class="app-title">MBTI64 <em>Team</em> Builder</div>
      <div class="topbar-badge" id="memberBadge">0 MEMBERS</div>
      <div class="topbar-sub">Workshop Tool</div>
    </div>
    <div class="app-body">
      <div class="sidebar" id="sidebar"><!-- Task 2 --></div>
      <div class="main-area" id="mainArea"><!-- Task 3〜8 --></div>
      <div class="right-panel" id="rightPanel"><!-- Task 6 --></div>
    </div>
  </div>
</div>
<script>
// DATA, STATE, CALC, RENDER, EVENTS, STORAGE, EXPORT をここに順番に追加していく
</script>
</body>
</html>
```

- [ ] **Step 2: ブラウザで開いて骨格を確認する**

```powershell
npx serve -p 3334 "C:\Users\norih\mbti64"
```

`http://localhost:3334/team.html` を開く。  
確認: 3カラムレイアウトのフレームが表示され、コンソールエラーがないこと。

- [ ] **Step 3: コミット**

```powershell
cd "C:\Users\norih\mbti64"
git add team.html
git commit -m "feat: add team.html shell with CSS design system"
```

---

## Task 2: メンバー管理（サイドバー）

**Files:**
- Modify: `C:\Users\norih\mbti64\team.html`（`<style>` + `<script>` セクション）

- [ ] **Step 1: メンバーカード CSS を `<style>` に追加する**

```css
/* ── Member Card ── */
.member-card {
  background: var(--card2); border-radius: 6px;
  padding: 9px 11px; display: flex; align-items: center; gap: 9px;
  border: 1px solid var(--border); cursor: pointer;
  transition: border-color .15s, box-shadow .15s;
}
.member-card:hover { border-color: var(--accent-s); box-shadow: 0 0 0 2px var(--accent-bg); }
.member-card .avatar {
  width: 30px; height: 30px; border-radius: 6px;
  display: flex; align-items: center; justify-content: center;
  font-size: 10px; font-weight: 700; color: white; flex-shrink: 0;
}
.member-name { font-size: 12px; font-weight: 600; color: var(--text); }
.member-type { font-size: 11px; color: var(--accent); font-weight: 500; }
.compat-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }
.add-btn {
  margin-top: auto; background: transparent;
  border: 1.5px dashed var(--border2); border-radius: 6px;
  padding: 9px; text-align: center; font-size: 12px;
  color: var(--muted); cursor: pointer;
  transition: border-color .15s, color .15s;
}
.add-btn:hover { border-color: var(--accent); color: var(--accent); }
/* Add form */
.add-form { display: none; flex-direction: column; gap: 6px; padding: 10px; background: var(--accent-bg); border-radius: 6px; border: 1px solid #ddd6fe; }
.add-form.open { display: flex; }
.add-form input {
  padding: 7px 10px; border: 1px solid var(--border2);
  border-radius: 5px; font-size: 12px; color: var(--text);
  background: var(--card); outline: none; font-family: inherit;
}
.add-form input:focus { border-color: var(--accent); }
.add-form input.error { border-color: var(--red); }
.add-form-btns { display: flex; gap: 6px; }
.btn-primary {
  flex: 1; background: var(--accent); color: white;
  border: none; border-radius: 5px; padding: 7px;
  font-size: 12px; font-weight: 600; cursor: pointer;
}
.btn-secondary {
  background: var(--card); color: var(--sub);
  border: 1px solid var(--border2); border-radius: 5px;
  padding: 7px 12px; font-size: 12px; cursor: pointer;
}
.err-msg { font-size: 11px; color: var(--red); display: none; }
/* Subtype legend */
.subtype-legend {
  margin-top: 8px; background: var(--accent-bg);
  border: 1px solid #ddd6fe; border-radius: 6px; padding: 10px 11px;
}
.subtype-row {
  display: flex; align-items: flex-start; gap: 7px;
  margin-bottom: 6px; font-size: 11px; color: var(--sub); line-height: 1.5;
}
.subtype-badge {
  width: 18px; height: 18px; border-radius: 4px; flex-shrink: 0;
  display: flex; align-items: center; justify-content: center;
  font-size: 10px; font-weight: 700; color: white;
}
```

- [ ] **Step 2: STATE・メンバー管理ロジックを `<script>` に追加する**

```javascript
/* ── STATE ── */
const MEMBER_COLORS = [
  ['#6d28d9','#4f46e5'], ['#db2777','#9d174d'],
  ['#059669','#065f46'], ['#d97706','#92400e'],
  ['#2563eb','#1e3a8a'], ['#be185d','#831843'],
  ['#0891b2','#0e7490'], ['#65a30d','#3f6212'],
  ['#dc2626','#991b1b'], ['#7c3aed','#5b21b6'],
];
const MBTI_REGEX = /^(INTJ|INTP|ENTJ|ENTP|INFJ|INFP|ENFJ|ENFP|ISTJ|ISFJ|ESTJ|ESFJ|ISTP|ISFP|ESTP|ESFP)-[ABCD]$/;
let members = []; // [{ id, name, mbtiCode, colorIdx }]
let currentTab = 0;

/* ── MEMBER HELPERS ── */
function getBaseType(mbtiCode) { return mbtiCode.slice(0, 4); }
function getSubtype(mbtiCode)  { return mbtiCode.slice(5); }
function getColor(colorIdx)    { return MEMBER_COLORS[colorIdx % MEMBER_COLORS.length]; }

/* ── SIDEBAR HTML ── */
function renderSidebar() {
  const sid = document.getElementById('sidebar');
  const cards = members.map((m, i) => {
    const [c1, c2] = getColor(m.colorIdx);
    const avgScore = calcMemberAvgScore(m, members);
    const dotColor = avgScore >= 75 ? '#16a34a' : avgScore >= 60 ? '#d97706' : '#dc2626';
    return `
      <div class="member-card" data-id="${m.id}">
        <div class="avatar" style="background:linear-gradient(135deg,${c1},${c2})">${m.name.slice(0,2)}</div>
        <div style="flex:1">
          <div class="member-name">${m.name}</div>
          <div class="member-type">${m.mbtiCode}</div>
        </div>
        <div class="compat-dot" style="background:${dotColor}"></div>
        <button onclick="removeMember('${m.id}')" style="background:none;border:none;color:var(--muted);cursor:pointer;font-size:14px;padding:0 2px">×</button>
      </div>`;
  }).join('');

  sid.innerHTML = `
    <div class="section-label">チームメンバー</div>
    ${cards}
    <div class="add-form" id="addForm">
      <input id="nameInput" type="text" placeholder="名前（例: 田中）" maxlength="10">
      <input id="codeInput" type="text" placeholder="MBTI64コード（例: INTJ-A）" maxlength="7" style="text-transform:uppercase">
      <div class="err-msg" id="errMsg">コードの形式が正しくありません（例: INTJ-A）</div>
      <div class="add-form-btns">
        <button class="btn-primary" onclick="submitAddMember()">追加</button>
        <button class="btn-secondary" onclick="toggleAddForm(false)">キャンセル</button>
      </div>
    </div>
    <button class="add-btn" id="addBtn" onclick="toggleAddForm(true)">＋ メンバーを追加</button>
    <div class="subtype-legend" style="margin-top:8px">
      <div class="section-label" style="color:var(--accent)">サブタイプって？</div>
      <div class="subtype-row"><div class="subtype-badge" style="background:#6d28d9">A</div><div><strong style="color:var(--text)">統率型</strong>　ぐいぐい引っ張り、新しいことに挑戦するタイプ</div></div>
      <div class="subtype-row"><div class="subtype-badge" style="background:#059669">B</div><div><strong style="color:var(--text)">調和型</strong>　リードしつつ、全員の意見を大切にするタイプ</div></div>
      <div class="subtype-row"><div class="subtype-badge" style="background:#d97706">C</div><div><strong style="color:var(--text)">探求型</strong>　サポート役だけど新しいアイデアを出すタイプ</div></div>
      <div class="subtype-row"><div class="subtype-badge" style="background:#64748b">D</div><div><strong style="color:var(--text)">慎重型</strong>　確認を怠らず、着実にサポートするタイプ</div></div>
    </div>`;
}

function toggleAddForm(open) {
  document.getElementById('addForm').classList.toggle('open', open);
  document.getElementById('addBtn').style.display = open ? 'none' : '';
  if (open) document.getElementById('nameInput').focus();
}

function submitAddMember() {
  const name = document.getElementById('nameInput').value.trim();
  const code = document.getElementById('codeInput').value.trim().toUpperCase();
  const err  = document.getElementById('errMsg');
  if (!name || !MBTI_REGEX.test(code)) {
    err.style.display = 'block';
    document.getElementById('codeInput').classList.add('error');
    return;
  }
  err.style.display = 'none';
  document.getElementById('codeInput').classList.remove('error');
  members.push({ id: crypto.randomUUID(), name, mbtiCode: code, colorIdx: members.length });
  document.getElementById('nameInput').value = '';
  document.getElementById('codeInput').value = '';
  toggleAddForm(false);
  saveToStorage();
  renderAll();
}

function removeMember(id) {
  members = members.filter(m => m.id !== id);
  saveToStorage();
  renderAll();
}

function calcMemberAvgScore(member, allMembers) {
  const others = allMembers.filter(m => m.id !== member.id);
  if (!others.length) return 75;
  const sum = others.reduce((acc, o) => acc + calcCompat(member.mbtiCode, o.mbtiCode), 0);
  return Math.round(sum / others.length);
}
```

- [ ] **Step 3: コンソールで動作確認する**

ブラウザのコンソールで実行:
```javascript
members.push({ id: 'test1', name: '田中', mbtiCode: 'INTJ-A', colorIdx: 0 });
renderSidebar();
// → サイドバーにメンバーカードが表示される
```

- [ ] **Step 4: コミット**

```powershell
git add team.html
git commit -m "feat: add member management sidebar with add/remove form"
```

---

## Task 3: 相性計算アルゴリズム

**Files:**
- Modify: `C:\Users\norih\mbti64\team.html`（`<script>` DATA + CALC セクション）

- [ ] **Step 1: COMPAT データを `index.html` からコピーして `<script>` に追加する**

`index.html` の行1493〜1510 にある `const COMPAT = { ... }` ブロックをそのまま `team.html` の `<script>` 先頭にコピーする。

`COMPAT` の各エントリは `{ best:[], good:[], care:[], note:'' }` 形式。

- [ ] **Step 2: SUBTYPE_MODIFIERS と calcCompat 関数を追加する**

```javascript
/* ── COMPAT SCORE MAPPING ── */
// best → 92点, good → 78点, care → 58点, その他 → 70点
function calcBaseScore(type1, type2) {
  const d = COMPAT[type1];
  if (!d) return 70;
  if (d.best.includes(type2)) return 92;
  if (d.good.includes(type2)) return 78;
  if (d.care.includes(type2)) return 58;
  return 70;
}

/* ── SUBTYPE MODIFIERS ── */
const SUBTYPE_MODIFIERS = {
  'A-D': -10, 'D-A': -10,
  'A-A': -5,
  'B-C': +8,  'C-B': +8,
  'B-B': +5,
  'C-C': +5,
  'D-D': +5,
};

function calcCompat(code1, code2) {
  const base = calcBaseScore(getBaseType(code1), getBaseType(code2));
  const key  = `${getSubtype(code1)}-${getSubtype(code2)}`;
  const mod  = SUBTYPE_MODIFIERS[key] ?? 0;
  return Math.min(100, Math.max(0, base + mod));
}

function calcTeamScore(memberList) {
  if (memberList.length < 2) return null;
  let total = 0, count = 0;
  for (let i = 0; i < memberList.length; i++) {
    for (let j = i + 1; j < memberList.length; j++) {
      total += calcCompat(memberList[i].mbtiCode, memberList[j].mbtiCode);
      count++;
    }
  }
  return Math.round(total / count);
}
```

- [ ] **Step 3: コンソールで動作確認する**

ブラウザのコンソールで実行:
```javascript
// bestペアは 92-10=82 以内に収まるか
console.log(calcCompat('INTJ-A', 'ENFP-A')); // INTJ→ENFP=best(92), A-A=-5 → 87
console.log(calcCompat('INTJ-A', 'ESFP-D')); // INTJ→ESFP=care(58), A-D=-10 → 48
console.log(calcCompat('INFJ-B', 'ENTP-C')); // INFJ→ENTP=best(92), B-C=+8 → 100
// 3人チームのスコア
const test = [{mbtiCode:'INTJ-A'},{mbtiCode:'ENFP-B'},{mbtiCode:'ISTJ-D'}];
console.log(calcTeamScore(test)); // 数値が返ること
```

- [ ] **Step 4: コミット**

```powershell
git add team.html
git commit -m "feat: add compat algorithm with COMPAT data and subtype modifiers"
```

---

## Task 4: タブ構造 + 相性マトリクス（Tab 2）

**Files:**
- Modify: `C:\Users\norih\mbti64\team.html`

- [ ] **Step 1: タブ HTML と CSS を追加する**

```css
/* <style> に追加 */
.compat-hint-bar {
  background: var(--card); border-top: 1px solid var(--border);
  border-bottom: 1px solid var(--border); padding: 7px 14px;
  display: flex; align-items: center; gap: 14px; font-size: 11px; color: var(--sub);
}
.hint-dot { width: 9px; height: 9px; border-radius: 50%; }
.matrix-wrap { flex: 1; overflow: auto; background: var(--main); }
.matrix-grid { display: grid; gap: 0; font-size: 12px; }
.mx-cell {
  height: 38px; display: flex; align-items: center; justify-content: center;
  font-size: 12px; font-weight: 600; border: 0.5px solid var(--border);
}
.mx-head {
  height: 38px; display: flex; align-items: center; justify-content: center;
  font-size: 11px; color: var(--sub); background: var(--card2);
  border: 0.5px solid var(--border); font-weight: 600;
}
.mx-empty { color: var(--border2); }
```

- [ ] **Step 2: タブ構造と renderMatrix 関数を `<script>` に追加する**

`#mainArea` の innerHTML をタブ切り替え構造にする `renderMainArea()` 関数:

```javascript
function renderMainArea() {
  const tabs = ['レーダー比較', '相性マトリクス', 'シミュレーター', 'アドバイス'];
  const tabHTML = tabs.map((t, i) =>
    `<div class="tab${i===currentTab?' active':''}" onclick="switchTab(${i})">${t}</div>`
  ).join('');

  document.getElementById('mainArea').innerHTML = `
    <div class="tab-bar">${tabHTML}</div>
    <div class="tab-content${currentTab===0?' active':''}" id="tab0"><!-- Task 5: Radar --></div>
    <div class="tab-content${currentTab===1?' active':''}" id="tab1"><!-- Matrix below --></div>
    <div class="tab-content${currentTab===2?' active':''}" id="tab2"><!-- Task 7: Simulator --></div>
    <div class="tab-content${currentTab===3?' active':''}" id="tab3"><!-- Task 8: Advice --></div>`;

  renderMatrix();
}

function switchTab(idx) {
  currentTab = idx;
  renderMainArea();
}

function scoreToCell(score) {
  if (score >= 90) return { bg: '#ede9fe', color: '#5b21b6' };
  if (score >= 75) return { bg: '#dcfce7', color: '#166534' };
  if (score >= 60) return { bg: '#fef3c7', color: '#92400e' };
  return               { bg: '#fee2e2', color: '#991b1b' };
}

function renderMatrix() {
  const tab = document.getElementById('tab1');
  if (!tab) return;
  if (members.length < 2) {
    tab.innerHTML = `<div style="flex:1;display:flex;align-items:center;justify-content:center;color:var(--muted);font-size:13px">メンバーを2人以上追加すると表示されます</div>`;
    return;
  }
  const cols = members.length + 1;
  const cellStyle = `grid-template-columns:68px repeat(${members.length},1fr)`;
  let rows = `<div class="mx-head"></div>` +
    members.map(m => `<div class="mx-head">${m.name}</div>`).join('');

  members.forEach(m1 => {
    rows += `<div class="mx-head">${m1.name}</div>`;
    members.forEach(m2 => {
      if (m1.id === m2.id) {
        rows += `<div class="mx-cell mx-empty" style="color:var(--border2)">—</div>`;
      } else {
        const s = calcCompat(m1.mbtiCode, m2.mbtiCode);
        const { bg, color } = scoreToCell(s);
        rows += `<div class="mx-cell" style="background:${bg};color:${color}">${s}</div>`;
      }
    });
  });

  tab.innerHTML = `
    <div class="compat-hint-bar">
      <span style="font-size:10px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin-right:4px">スコアの目安</span>
      <span style="display:flex;align-items:center;gap:5px"><span class="hint-dot" style="background:#5b21b6"></span>90〜　最高の組み合わせ</span>
      <span style="display:flex;align-items:center;gap:5px"><span class="hint-dot" style="background:#16a34a"></span>75〜89　うまく連携できる</span>
      <span style="display:flex;align-items:center;gap:5px"><span class="hint-dot" style="background:#d97706"></span>60〜74　少し配慮が必要</span>
      <span style="display:flex;align-items:center;gap:5px"><span class="hint-dot" style="background:#dc2626"></span>〜59　意識的なケアが必要</span>
    </div>
    <div class="matrix-wrap">
      <div class="matrix-grid" style="${cellStyle}">${rows}</div>
    </div>`;
}
```

- [ ] **Step 3: 動作確認する**

1. `members` に3人以上を追加する
2. 「相性マトリクス」タブをクリック
3. 確認: 色付きのグリッドが表示される。タブ切り替えが正しく動作する

- [ ] **Step 4: コミット**

```powershell
git add team.html
git commit -m "feat: add tab structure and compatibility matrix heatmap"
```

---

## Task 5: レーダーチャート（Tab 1）

**Files:**
- Modify: `C:\Users\norih\mbti64\team.html`

- [ ] **Step 1: レーダーエリア CSS を追加する**

```css
/* <style> に追加 */
.radar-area { display: flex; flex: 1; }
.radar-chart-wrap {
  width: 260px; flex-shrink: 0;
  display: flex; flex-direction: column;
  align-items: center; padding: 14px;
  border-right: 1px solid var(--border); background: var(--card);
}
.axis-hint {
  width: 100%; margin-top: 8px;
  background: var(--card2); border-radius: 5px;
  padding: 8px 10px; font-size: 11px; color: var(--sub);
  line-height: 1.6; border: 1px solid var(--border);
}
.radar-legend-wrap {
  padding: 16px 14px; display: flex;
  flex-direction: column; gap: 8px; flex: 1; background: var(--main);
}
.legend-item { display: flex; align-items: center; gap: 10px; font-size: 12px; color: var(--sub); }
.legend-line { width: 20px; height: 2px; border-radius: 1px; flex-shrink: 0; }
.legend-type { font-size: 11px; color: var(--accent); margin-left: auto; font-weight: 500; }
.insight-box {
  margin-top: 8px; background: var(--card);
  border-radius: 6px; padding: 11px 12px;
  font-size: 12px; color: var(--sub); line-height: 1.7;
  border: 1px solid var(--border); border-left: 3px solid var(--accent-s);
  box-shadow: var(--shadow);
}
.insight-link { display: block; margin-top: 5px; font-size: 11px; color: var(--accent); font-weight: 500; cursor: pointer; }
.member-toggle-list { display: flex; flex-direction: column; gap: 4px; }
.toggle-item { display: flex; align-items: center; gap: 8px; font-size: 12px; color: var(--sub); cursor: pointer; }
```

- [ ] **Step 2: MBTI64コードから6軸スコアを導出する関数を追加する**

```javascript
/* MBTI64コード → レーダー6軸スコア [0..1] */
function codeToAxes(mbtiCode) {
  const t = getBaseType(mbtiCode); // 'INTJ'
  const s = getSubtype(mbtiCode);  // 'A'
  return [
    t[0] === 'E' ? 1.0 : 0.1,  // E/I
    t[1] === 'S' ? 1.0 : 0.1,  // S/N
    t[2] === 'T' ? 1.0 : 0.1,  // T/F
    t[3] === 'J' ? 1.0 : 0.1,  // J/P
    (s==='A'||s==='B') ? 1.0 : 0.2, // 主導 (A,B=主導 / C,D=支援)
    (s==='A'||s==='C') ? 1.0 : 0.2, // 挑戦 (A,C=挑戦 / B,D=慎重)
  ];
}
```

- [ ] **Step 3: renderRadar 関数を追加する**

```javascript
let radarChart = null;
let visibleIds = []; // 表示中のメンバーID (最大5件)

function renderRadar() {
  const tab = document.getElementById('tab0');
  if (!tab) return;
  if (members.length === 0) {
    tab.innerHTML = `<div style="flex:1;display:flex;align-items:center;justify-content:center;color:var(--muted);font-size:13px">メンバーを追加するとレーダーチャートが表示されます</div>`;
    return;
  }
  // 表示リストを最大5件に絞る
  if (visibleIds.length === 0 || !visibleIds.every(id => members.find(m=>m.id===id))) {
    visibleIds = members.slice(0, 5).map(m => m.id);
  }

  const toggles = members.map(m => {
    const checked = visibleIds.includes(m.id);
    const [c1] = getColor(m.colorIdx);
    return `<label class="toggle-item">
      <input type="checkbox" ${checked?'checked':''} onchange="toggleRadarMember('${m.id}',this.checked)">
      <span class="legend-line" style="background:${c1}"></span>
      <span>${m.name}</span>
      <span class="legend-type">${m.mbtiCode}</span>
    </label>`;
  }).join('');

  // 最もスコアが低いペアを検出
  let worstPair = null, worstScore = 101;
  for (let i = 0; i < members.length; i++) {
    for (let j = i+1; j < members.length; j++) {
      const s = calcCompat(members[i].mbtiCode, members[j].mbtiCode);
      if (s < worstScore) { worstScore = s; worstPair = [members[i], members[j]]; }
    }
  }
  const insightHTML = worstPair ? `
    <div class="insight-box">
      <strong>${worstPair[0].name}さん（${getSubtype(worstPair[0].mbtiCode)}）× ${worstPair[1].name}さん（${getSubtype(worstPair[1].mbtiCode)}）</strong>　${worstScore}点<br>
      ${getInsightText(worstPair[0].mbtiCode, worstPair[1].mbtiCode)}
      <span class="insight-link" onclick="switchTab(3)">→ アドバイスを確認する</span>
    </div>` : '';

  tab.innerHTML = `
    <div class="radar-area">
      <div class="radar-chart-wrap">
        <canvas id="radarCanvas" width="220" height="200"></canvas>
        <div class="axis-hint">
          <strong>グラフの読み方</strong><br>
          外側に広がるほどその特性が強いことを示します。2人の形が重なっているほど、気持ちが通じやすいペアです。
        </div>
      </div>
      <div class="radar-legend-wrap">
        <div class="section-label">表示メンバー（最大5人）</div>
        <div class="member-toggle-list">${toggles}</div>
        ${insightHTML}
      </div>
    </div>`;

  // Chart.js でレーダーを描画
  if (radarChart) { radarChart.destroy(); radarChart = null; }
  const ctx = document.getElementById('radarCanvas').getContext('2d');
  const labels = ['E / I', 'S / N', 'T / F', 'J / P', '主導', '挑戦'];
  const datasets = members
    .filter(m => visibleIds.includes(m.id))
    .map(m => {
      const [c1] = getColor(m.colorIdx);
      return {
        label: `${m.name} ${m.mbtiCode}`,
        data: codeToAxes(m.mbtiCode),
        borderColor: c1,
        backgroundColor: c1 + '22',
        borderWidth: 2,
        pointRadius: 3,
      };
    });
  radarChart = new Chart(ctx, {
    type: 'radar',
    data: { labels, datasets },
    options: {
      scales: { r: {
        min: 0, max: 1,
        ticks: { display: false },
        grid: { color: '#e2e8f0' },
        pointLabels: { font: { size: 11, family: 'Inter' }, color: '#475569' },
      }},
      plugins: { legend: { display: false } },
      animation: { duration: 300 },
    },
  });
}

function toggleRadarMember(id, checked) {
  if (checked) {
    if (visibleIds.length >= 5) return; // 5件制限
    visibleIds.push(id);
  } else {
    visibleIds = visibleIds.filter(v => v !== id);
  }
  renderRadar();
}

function getInsightText(code1, code2) {
  const s1 = getSubtype(code1), s2 = getSubtype(code2);
  const key = [s1, s2].sort().join('-');
  const map = {
    'A-D': '「まず動く」タイプと「じっくり確認」タイプの組み合わせです。決断の前に情報を先共有するルールを作ると◎',
    'A-A': '2人ともリーダー気質のため、どちらが決めるかでモメやすいです。担当を分けましょう。',
    'B-C': '調和型とアイデア型の補完関係です。意見をうまく引き出し合えるペアです。',
  };
  return map[key] || `${getBaseType(code1)}と${getBaseType(code2)}のペアです。コミュニケーションスタイルの違いを意識しましょう。`;
}
```

- [ ] **Step 4: 動作確認する**

1. メンバーを3人追加する
2. 「レーダー比較」タブを確認
3. 確認事項:
   - レーダーチャートが描画されること
   - チェックボックスで表示/非表示が切り替わること
   - インサイトボックスに最低スコアペアが表示されること

- [ ] **Step 5: コミット**

```powershell
git add team.html
git commit -m "feat: add radar chart tab with Chart.js and member toggle"
```

---

## Task 6: 右パネル（スコア・分布・フェーズ・推奨）

**Files:**
- Modify: `C:\Users\norih\mbti64\team.html`

- [ ] **Step 1: 右パネル CSS を追加する**

```css
/* <style> に追加 */
.score-display { text-align: center; padding: 2px 0 6px; }
.score-num {
  font-family: 'Playfair Display', Georgia, serif;
  font-size: 52px; font-weight: 400; color: var(--accent); line-height: 1;
}
.score-denom { font-size: 12px; color: var(--muted); margin-top: 1px; }
.score-label-sub { font-size: 11px; color: var(--sub); letter-spacing: .06em; text-transform: uppercase; margin-top: 5px; }
.metric-bar { margin-bottom: 9px; }
.metric-row { font-size: 11px; color: var(--sub); display: flex; justify-content: space-between; margin-bottom: 4px; }
.metric-val { color: var(--text2); font-weight: 600; }
.bar-track { background: var(--border); border-radius: 2px; height: 5px; }
.bar-fill { height: 5px; border-radius: 2px; }
.dist-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 5px; }
.dist-cell {
  background: var(--card2); border: 1px solid var(--border);
  border-radius: 6px; padding: 7px 8px; text-align: center;
}
.dist-type { font-size: 13px; font-weight: 700; }
.dist-count { font-size: 10px; color: var(--sub); margin-top: 1px; font-weight: 600; }
.dist-label { font-size: 10px; color: var(--muted); margin-top: 2px; line-height: 1.3; }
.warn-box {
  margin-top: 7px; background: var(--yellow-bg);
  border: 1px solid #fde68a; border-radius: 5px;
  padding: 8px 9px; font-size: 11px; color: var(--yellow); line-height: 1.6;
}
.phase-row { display: flex; align-items: center; gap: 8px; margin-bottom: 6px; font-size: 11px; color: var(--sub); }
.phase-name { min-width: 52px; }
.phase-bar-wrap { flex: 1; background: var(--border); border-radius: 2px; height: 5px; }
.phase-bar { height: 5px; border-radius: 2px; }
.phase-val { font-size: 11px; color: var(--text2); font-weight: 600; min-width: 24px; text-align: right; }
.phase-note { font-size: 11px; color: var(--sub); line-height: 1.6; margin-top: 4px; }
.conflict-box {
  background: var(--red-bg); border: 1px solid #fecaca;
  border-radius: 6px; padding: 10px 11px;
  font-size: 11px; color: var(--red); line-height: 1.7; margin-bottom: 6px;
}
.recommend-box {
  background: var(--card2); border-radius: 6px; padding: 11px 12px;
  font-size: 12px; color: var(--sub); line-height: 1.7;
  border: 1px solid var(--border); border-top: 3px solid var(--accent-s);
  box-shadow: var(--shadow);
}
.export-row { display: flex; gap: 6px; }
.export-btn {
  flex: 1; background: var(--card2); border: 1px solid var(--border2);
  border-radius: 6px; padding: 7px; text-align: center;
  font-size: 11px; color: var(--sub); cursor: pointer; font-weight: 500;
  transition: border-color .15s, color .15s;
}
.export-btn:hover { border-color: var(--accent); color: var(--accent); }
.empty-panel { flex: 1; display: flex; align-items: center; justify-content: center; color: var(--muted); font-size: 12px; text-align: center; padding: 20px; line-height: 1.8; }
```

- [ ] **Step 2: チーム分析指標の計算関数を追加する**

```javascript
function calcMetrics(memberList) {
  if (!memberList.length) return null;
  const n = memberList.length;
  const count = (fn) => memberList.filter(fn).length;
  const ratio = (fn) => count(fn) / n;

  const jRatio  = ratio(m => getBaseType(m.mbtiCode)[3] === 'J');
  const eRatio  = ratio(m => getBaseType(m.mbtiCode)[0] === 'E');
  const tRatio  = ratio(m => getBaseType(m.mbtiCode)[2] === 'T');
  const nRatio  = ratio(m => getBaseType(m.mbtiCode)[1] === 'N');
  const dRatio  = ratio(m => getSubtype(m.mbtiCode) === 'D');
  const aRatio  = ratio(m => getSubtype(m.mbtiCode) === 'A');
  const cRatio  = ratio(m => getSubtype(m.mbtiCode) === 'C');

  const stability  = Math.round(jRatio * 60 + dRatio * 40);
  const diversity  = Math.round(100 - Math.abs(eRatio - 0.5) * 200);
  const decBalance = Math.round(100 - Math.abs(tRatio - 0.5) * 200);
  const creative   = Math.round(nRatio * 50 + cRatio * 50);

  const subtypeCounts = { A: count(m=>getSubtype(m.mbtiCode)==='A'),
                          B: count(m=>getSubtype(m.mbtiCode)==='B'),
                          C: count(m=>getSubtype(m.mbtiCode)==='C'),
                          D: count(m=>getSubtype(m.mbtiCode)==='D') };
  const phase = {
    launch: Math.round((aRatio + cRatio) * 100),
    stable: Math.round((1 - aRatio - cRatio) * 100),
    quality: Math.round(dRatio * 100),
  };
  return { stability, diversity, decBalance, creative, subtypeCounts, phase, eRatio, tRatio, jRatio };
}
```

- [ ] **Step 3: renderRightPanel 関数を追加する**

```javascript
function renderRightPanel() {
  const panel = document.getElementById('rightPanel');
  if (members.length < 2) {
    panel.innerHTML = `<div class="empty-panel">メンバーを2人以上追加すると<br>チーム分析が表示されます</div>`;
    return;
  }
  const teamScore = calcTeamScore(members);
  const m = calcMetrics(members);
  const { A, B, C, D } = m.subtypeCounts;

  // 警告文
  const warns = [];
  if (A >= 2) warns.push(`⚠️ Aタイプが${A}人いるため「どちらが決める？」という状況が起きやすいです。担当範囲を事前に決めましょう。`);
  if (D === 0) warns.push(`⚠️ 慎重型（D）がいません。品質確認の役割を誰かに明示的に割り当てましょう。`);
  if (A === 0 && B === 0) warns.push(`⚠️ リーダーシップをとるタイプがいません。意思決定役を決めておきましょう。`);
  const warnHTML = warns.map(w => `<div class="warn-box">${w}</div>`).join('');

  // 要注意ペア
  const pairs = [];
  for (let i = 0; i < members.length; i++) {
    for (let j = i+1; j < members.length; j++) {
      const s = calcCompat(members[i].mbtiCode, members[j].mbtiCode);
      if (s < 65) pairs.push({ m1: members[i], m2: members[j], score: s });
    }
  }
  pairs.sort((a, b) => a.score - b.score);
  const conflictHTML = pairs.slice(0, 2).map(p => {
    const key = [getSubtype(p.m1.mbtiCode), getSubtype(p.m2.mbtiCode)].sort().join('-');
    const tips = {
      'A-A': '担当エリアを分け、同じ案件での意思決定権が重ならないようにしましょう。',
      'A-D': '決断の前日までに情報を共有するルールを作ると◎',
    };
    const tip = tips[key] || 'コミュニケーションスタイルの違いを意識し、定期的に1on1を設けましょう。';
    return `<div class="conflict-box"><strong>${p.m1.name}×${p.m2.name}</strong>（${p.score}点）<br>${tip}</div>`;
  }).join('');

  // フェーズ適性テキスト
  const phaseNote = m.phase.launch >= 60
    ? '行動力のあるA・Cが多く、新しいことを始めるのが得意なチームです。'
    : '安定・慎重型が多く、継続的な運用に強いチームです。';

  panel.innerHTML = `
    <div>
      <div class="panel-title">チーム総合スコア</div>
      <div class="score-display">
        <div class="score-num">${teamScore}</div>
        <div class="score-denom">/ 100点</div>
        <div class="score-label-sub">平均相性スコア</div>
      </div>
    </div>
    <div class="divider"></div>
    <div>
      <div class="panel-title">チーム特性</div>
      ${[
        ['心理的安定性', m.stability, '#6d28d9'],
        ['社会的多様性', m.diversity, '#059669'],
        ['意思決定バランス', m.decBalance, '#d97706'],
        ['創造性ポテンシャル', m.creative, '#db2777'],
      ].map(([label, val, color]) => `
        <div class="metric-bar">
          <div class="metric-row"><span>${label}</span><span class="metric-val">${val}</span></div>
          <div class="bar-track"><div class="bar-fill" style="width:${val}%;background:${color}"></div></div>
        </div>`).join('')}
    </div>
    <div class="divider"></div>
    <div>
      <div class="panel-title">サブタイプの内訳</div>
      <div class="dist-grid">
        <div class="dist-cell"><div class="dist-type" style="color:#6d28d9">A × ${A}</div><div class="dist-count">統率型</div><div class="dist-label">グイグイ引っ張る</div></div>
        <div class="dist-cell"><div class="dist-type" style="color:#059669">B × ${B}</div><div class="dist-count">調和型</div><div class="dist-label">まとめ上手</div></div>
        <div class="dist-cell"><div class="dist-type" style="color:#d97706">C × ${C}</div><div class="dist-count">探求型</div><div class="dist-label">アイデア担当</div></div>
        <div class="dist-cell"><div class="dist-type" style="color:#64748b">D × ${D}</div><div class="dist-count">慎重型</div><div class="dist-label">確認担当</div></div>
      </div>
      ${warnHTML}
    </div>
    <div class="divider"></div>
    <div>
      <div class="panel-title">プロジェクトとの相性</div>
      ${[
        ['新規立ち上げ', m.phase.launch, '#6d28d9'],
        ['安定運用',     m.phase.stable, '#059669'],
        ['品質改善',     m.phase.quality,'#d97706'],
      ].map(([label, val, color]) => `
        <div class="phase-row">
          <span class="phase-name">${label}</span>
          <div class="phase-bar-wrap"><div class="phase-bar" style="width:${val}%;background:${color}"></div></div>
          <span class="phase-val">${val>=70?'高':val>=40?'中':'低'}</span>
        </div>`).join('')}
      <div class="phase-note">${phaseNote}</div>
    </div>
    ${pairs.length ? `<div class="divider"></div><div><div class="panel-title">要注意ペア</div>${conflictHTML}</div>` : ''}
    <div class="divider"></div>
    <div>
      <div class="panel-title">エクスポート</div>
      <div class="export-row">
        <button class="export-btn" onclick="exportPNG()">📷 PNG保存</button>
        <button class="export-btn" onclick="exportJSON()">📄 JSON出力</button>
      </div>
    </div>`;
}
```

- [ ] **Step 4: 動作確認する**

1. メンバーを3〜5人追加する
2. 右パネルを確認:
   - スコア数字が表示されること
   - 4つの特性バーが表示されること
   - サブタイプ分布が正しいこと（Aが2名の場合に警告が出ること）
   - 要注意ペア（65点以下）が表示されること

- [ ] **Step 5: コミット**

```powershell
git add team.html
git commit -m "feat: add right panel with team metrics, subtype distribution, and phase fit"
```

---

## Task 7: シミュレーター（Tab 3）

**Files:**
- Modify: `C:\Users\norih\mbti64\team.html`

- [ ] **Step 1: シミュレーター CSS を追加する**

```css
/* <style> に追加 */
.simulator-wrap { flex: 1; padding: 20px; display: flex; flex-direction: column; gap: 16px; background: var(--main); }
.sim-input-row { display: flex; gap: 8px; align-items: center; }
.sim-input {
  padding: 8px 12px; border: 1px solid var(--border2);
  border-radius: 6px; font-size: 13px; color: var(--text);
  background: var(--card); outline: none; font-family: inherit; flex: 1;
}
.sim-input:focus { border-color: var(--accent); }
.sim-btn {
  background: var(--accent); color: white;
  border: none; border-radius: 6px; padding: 8px 16px;
  font-size: 13px; font-weight: 600; cursor: pointer;
}
.sim-result {
  background: var(--card); border: 1px solid var(--border);
  border-radius: 8px; padding: 16px; font-size: 13px; color: var(--sub); line-height: 1.8;
  box-shadow: var(--shadow);
}
.sim-result .delta-pos { color: var(--green); font-weight: 700; }
.sim-result .delta-neg { color: var(--red); font-weight: 700; }
```

- [ ] **Step 2: renderSimulator と simulateAdd 関数を追加する**

```javascript
function renderSimulator() {
  const tab = document.getElementById('tab2');
  if (!tab) return;
  tab.innerHTML = `
    <div class="simulator-wrap">
      <div class="panel-title" style="font-size:12px;text-transform:none;letter-spacing:0;color:var(--text2);font-weight:600">
        新しいメンバーを追加したとき、チームスコアはどう変わる？
      </div>
      <div class="sim-input-row">
        <input class="sim-input" id="simCode" type="text" placeholder="MBTI64コード（例: ENFP-B）" maxlength="7" style="text-transform:uppercase">
        <button class="sim-btn" onclick="runSimulate()">シミュレート</button>
      </div>
      <div id="simResult" class="sim-result" style="display:none"></div>
      <div style="font-size:11px;color:var(--muted);line-height:1.7">
        ※ 実際に追加する前に、チームスコアへの影響を確認できます。<br>
        コードを入力して「シミュレート」を押してください。
      </div>
    </div>`;
}

function runSimulate() {
  const code = document.getElementById('simCode').value.trim().toUpperCase();
  const result = document.getElementById('simResult');
  if (!MBTI_REGEX.test(code)) {
    result.style.display = 'block';
    result.innerHTML = `<span style="color:var(--red)">コードの形式が正しくありません（例: ENFP-B）</span>`;
    return;
  }
  if (members.length < 1) {
    result.style.display = 'block';
    result.innerHTML = `<span style="color:var(--muted)">まずメンバーを1人以上追加してください</span>`;
    return;
  }
  const currentScore = calcTeamScore(members) ?? 0;
  const preview = { id: '__preview__', name: '(仮)', mbtiCode: code, colorIdx: 99 };
  const newScore = calcTeamScore([...members, preview]);
  const delta = newScore - currentScore;
  const deltaClass = delta >= 0 ? 'delta-pos' : 'delta-neg';
  const deltaStr = delta >= 0 ? `+${delta}` : `${delta}`;

  const pairs = members.map(m => {
    const s = calcCompat(code, m.mbtiCode);
    const { color } = scoreToCell(s);
    return `<span style="color:${color}">${m.name}: ${s}点</span>`;
  }).join('　');

  result.style.display = 'block';
  result.innerHTML = `
    <strong>${code}</strong> を追加した場合:<br>
    チームスコア <strong>${currentScore}点</strong> → <strong>${newScore}点</strong>
    （<span class="${deltaClass}">${deltaStr}点</span>）<br><br>
    各メンバーとの相性: ${pairs}`;
}
```

- [ ] **Step 3: 動作確認する**

1. メンバーを3人追加する
2. 「シミュレーター」タブでコードを入力して「シミュレート」をクリック
3. 確認: スコア変化とペア別相性が表示されること

- [ ] **Step 4: コミット**

```powershell
git add team.html
git commit -m "feat: add team composition simulator tab"
```

---

## Task 8: 仕事アドバイスタブ（Tab 4）

**Files:**
- Modify: `C:\Users\norih\mbti64\team.html`

- [ ] **Step 1: WORK_STYLE・ROLE_ADVICE データを `<script>` に追加する**

```javascript
const WORK_STYLE = {
  INTJ:{strength:'長期戦略の構築・複雑な問題の構造化',caution:'感情表現が少なく冷たく見られやすい',motivation:'自律性・成果への裁量権・知的な挑戦'},
  INTP:{strength:'深い分析・理論の探求・問題の本質を見抜く',caution:'細かいルールや締め切りへの対応が苦手',motivation:'知的自由・正解を探す過程'},
  ENTJ:{strength:'組織のリード・決断力・目標達成への推進力',caution:'強引に映ることがあり、感情への配慮が必要',motivation:'権限・大きな目標・明確な成果'},
  ENTP:{strength:'創造的な問題解決・議論・新アイデアの提案',caution:'議論が目的化し実行が遅れることがある',motivation:'知的刺激・議論の機会・変化'},
  INFJ:{strength:'深い洞察・長期ビジョン・人の本質を見る力',caution:'完璧主義で自分を追い込みやすい',motivation:'意味のある仕事・深い人間関係'},
  INFP:{strength:'価値観に基づく行動・共感力・創造的な表現',caution:'批判に傷つきやすく、対立を避けすぎることも',motivation:'自分の価値観に沿った仕事・成長の実感'},
  ENFJ:{strength:'人を動かす力・チームの雰囲気づくり・教育',caution:'自分を後回しにしすぎて燃え尽きやすい',motivation:'誰かの成長に貢献できる実感'},
  ENFP:{strength:'アイデア・人を巻き込む力・可能性の探求',caution:'飽きやすく詰めが甘くなることがある',motivation:'新しい挑戦・仲間との共感・自由な環境'},
  ISTJ:{strength:'正確性・計画の遵守・信頼性',caution:'変化への適応に時間がかかる',motivation:'明確なルールと確かな成果・責任ある役割'},
  ISFJ:{strength:'チームへの気配り・着実な実行・記憶力',caution:'衝突を避けすぎて意見を言えないことも',motivation:'感謝される実感・調和・安定した環境'},
  ESTJ:{strength:'組織運営・ルール整備・効率化',caution:'態度が硬く映ることがある',motivation:'明確な役割・結果・秩序ある環境'},
  ESFJ:{strength:'チームの雰囲気づくり・サポート・協調',caution:'批判を個人攻撃と受け取りやすい',motivation:'感謝・調和・チームへの貢献'},
  ISTP:{strength:'実践的な問題解決・冷静な判断・技術的スキル',caution:'感情表現が少なく連携が薄く見られることも',motivation:'実際に手を動かす仕事・自律性'},
  ISFP:{strength:'細やかな観察力・美的センス・サポート',caution:'批判に傷つきやすい・自己主張が苦手',motivation:'自分らしさを活かせる環境・穏やかな関係'},
  ESTP:{strength:'即断即決・状況への適応力・行動力',caution:'長期計画や抽象的な概念への対応が苦手',motivation:'スピード感・即効性のある成果・現場'},
  ESFP:{strength:'場を盛り上げる力・人との連携・柔軟性',caution:'計画を立てて進めることが苦手',motivation:'楽しい雰囲気・みんなとの共同作業'},
};

const ROLE_ADVICE = {
  A:{ role:'プロジェクトリーダー・意思決定役', tip:'方向性を決める場面で力を発揮します。決める前にDタイプに確認の時間を与えると◎' },
  B:{ role:'ファシリテーター・橋渡し役',       tip:'異なる意見をまとめるのが得意です。会議の進行役として最適です' },
  C:{ role:'アイデア出し・新規提案担当',        tip:'枠にとらわれないアイデアが強み。企画初期フェーズで真価を発揮します' },
  D:{ role:'品質管理・レビュー担当',            tip:'見落としを防ぐチェック役として最適。リリース前の最終確認を任せると安心です' },
};
```

- [ ] **Step 2: アドバイスタブ CSS を追加する**

```css
/* <style> に追加 */
.advice-wrap { flex: 1; display: grid; grid-template-columns: 1fr 1fr; gap: 0; overflow: auto; }
.advice-left { padding: 14px; border-right: 1px solid var(--border); display: flex; flex-direction: column; gap: 10px; overflow-y: auto; }
.advice-right { padding: 14px; display: flex; flex-direction: column; gap: 12px; overflow-y: auto; background: var(--main); }
.advice-card {
  background: var(--card); border: 1px solid var(--border);
  border-radius: 8px; padding: 12px; box-shadow: var(--shadow);
}
.advice-card-header { display: flex; align-items: center; gap: 8px; margin-bottom: 10px; }
.advice-item { font-size: 12px; color: var(--sub); margin-bottom: 6px; line-height: 1.6; }
.advice-item strong { color: var(--text2); }
.advice-role-badge {
  display: inline-block; font-size: 10px; font-weight: 600;
  background: var(--accent-bg); color: var(--accent);
  padding: 2px 8px; border-radius: 20px; margin-bottom: 8px;
}
.team-advice-card {
  background: var(--card); border: 1px solid var(--border);
  border-radius: 8px; padding: 12px; box-shadow: var(--shadow);
}
.team-advice-title { font-size: 12px; font-weight: 600; color: var(--text2); margin-bottom: 8px; }
.team-advice-item { font-size: 12px; color: var(--sub); line-height: 1.7; padding: 4px 0; border-bottom: 1px solid var(--border); }
.team-advice-item:last-child { border-bottom: none; }
.three-rules { display: flex; flex-direction: column; gap: 6px; }
.rule-item { font-size: 12px; color: var(--sub); line-height: 1.6; padding: 8px 10px; background: var(--card2); border-radius: 5px; }
.rule-num { font-weight: 700; color: var(--accent); margin-right: 6px; }
```

- [ ] **Step 3: renderAdvice 関数を追加する**

```javascript
function renderAdvice() {
  const tab = document.getElementById('tab3');
  if (!tab) return;
  if (members.length === 0) {
    tab.innerHTML = `<div style="flex:1;display:flex;align-items:center;justify-content:center;color:var(--muted);font-size:13px">メンバーを追加するとアドバイスが表示されます</div>`;
    return;
  }
  const m = calcMetrics(members);

  // 個人アドバイスカード
  const cards = members.map(mem => {
    const [c1, c2] = getColor(mem.colorIdx);
    const ws = WORK_STYLE[getBaseType(mem.mbtiCode)] || {};
    const ra = ROLE_ADVICE[getSubtype(mem.mbtiCode)] || {};
    return `
      <div class="advice-card">
        <div class="advice-card-header">
          <div class="avatar" style="background:linear-gradient(135deg,${c1},${c2})">${mem.name.slice(0,2)}</div>
          <div>
            <div class="member-name">${mem.name}さん</div>
            <div class="member-type">${mem.mbtiCode}</div>
          </div>
        </div>
        <div class="advice-role-badge">🎯 ${ra.role || '—'}</div>
        <div class="advice-item"><strong>💪 強み：</strong>${ws.strength || '—'}</div>
        <div class="advice-item"><strong>⚠️ 配慮点：</strong>${ws.caution || '—'}</div>
        <div class="advice-item"><strong>🔥 やる気の源：</strong>${ws.motivation || '—'}</div>
        <div class="advice-item" style="color:var(--accent);font-size:11px">${ra.tip || ''}</div>
      </div>`;
  }).join('');

  // チームアドバイス（動的）
  const meetingTips = [];
  if (m.subtypeCounts.A >= 2) meetingTips.push('議題ごとに司会者を持ち回りにすると主導権の衝突を防げます');
  if (m.subtypeCounts.D > members.length / 3) meetingTips.push('アジェンダを前日までに共有しておくと会議の質が上がります');
  if (m.subtypeCounts.C > 1) meetingTips.push('最初の10分をブレストタイムにするとアイデアが出やすくなります');
  const eRatioLow = m.eRatio < 0.4;
  if (eRatioLow) meetingTips.push('1人ずつ順番に意見を言う場を設けると、内向きなメンバーも発言しやすくなります');
  if (!meetingTips.length) meetingTips.push('各自が意見を言いやすい場の設計を意識しましょう');

  const decisionTips = m.tRatio > 0.6
    ? 'データや根拠をもとに議論する文化が合っています。数字で話すことを意識しましょう。'
    : m.tRatio < 0.4
    ? 'チームへの影響を考えた意思決定が重要です。決定前に「誰かが困っていないか」を確認しましょう。'
    : '論理と感情のバランスが取れたチームです。どちらの視点も活かす意思決定を心がけましょう。';

  tab.innerHTML = `
    <div class="advice-wrap">
      <div class="advice-left">
        <div class="panel-title">個人アドバイス</div>
        ${cards}
      </div>
      <div class="advice-right">
        <div class="panel-title">チームへのアドバイス</div>
        <div class="team-advice-card">
          <div class="team-advice-title">📋 会議・ミーティングのコツ</div>
          ${meetingTips.map(t => `<div class="team-advice-item">・${t}</div>`).join('')}
        </div>
        <div class="team-advice-card">
          <div class="team-advice-title">⚖️ 意思決定プロセスの最適化</div>
          <div class="team-advice-item">${decisionTips}</div>
        </div>
        <div class="team-advice-card">
          <div class="team-advice-title">🤝 コンフリクト予防の3つの約束</div>
          <div class="three-rules">
            <div class="rule-item"><span class="rule-num">①</span>意見と人格を分ける。「その意見はおかしい」ではなく「別の見方もある」と言い換える</div>
            <div class="rule-item"><span class="rule-num">②</span>不満は早めに小さく伝える。我慢して爆発するより「実は気になっていて…」と話す</div>
            <div class="rule-item"><span class="rule-num">③</span>タイプを言い訳にしない。MBTIは傾向であり、行動の選択は本人にある</div>
          </div>
        </div>
      </div>
    </div>`;
}
```

- [ ] **Step 4: 動作確認する**

1. メンバーを3人追加してアドバイスタブを確認
2. 確認: 個人カードに強み・配慮点・推奨役割が表示されること
3. 確認: チームアドバイスがサブタイプ分布に応じて変化すること（Aを2人にすると会議のコツが変わる）

- [ ] **Step 5: コミット**

```powershell
git add team.html
git commit -m "feat: add work advice tab with individual cards and team recommendations"
```

---

## Task 9: localStorage 保存・復元

**Files:**
- Modify: `C:\Users\norih\mbti64\team.html`

- [ ] **Step 1: 保存・復元関数を追加する**

```javascript
const STORAGE_KEY = 'mbti64team_members';

function saveToStorage() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(members));
}

function loadFromStorage() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return false;
    const data = JSON.parse(raw);
    if (!Array.isArray(data) || data.length === 0) return false;
    members = data;
    return true;
  } catch { return false; }
}

function showResumePrompt() {
  const banner = document.createElement('div');
  banner.style.cssText = 'position:fixed;top:16px;left:50%;transform:translateX(-50%);background:#1e293b;color:#e2e8f0;padding:12px 20px;border-radius:8px;font-size:13px;z-index:999;display:flex;gap:12px;align-items:center;box-shadow:0 4px 20px rgba(0,0,0,.3)';
  banner.innerHTML = `
    <span>前回のデータが見つかりました（${members.length}人）。続きから再開しますか？</span>
    <button onclick="resumeSession();this.parentElement.remove()" style="background:#6d28d9;color:white;border:none;border-radius:5px;padding:5px 12px;cursor:pointer;font-size:12px;font-weight:600">再開する</button>
    <button onclick="clearAndStart();this.parentElement.remove()" style="background:#334155;color:#e2e8f0;border:none;border-radius:5px;padding:5px 12px;cursor:pointer;font-size:12px">最初から</button>`;
  document.body.appendChild(banner);
}

function resumeSession() { renderAll(); }
function clearAndStart() { members = []; saveToStorage(); renderAll(); }
```

- [ ] **Step 2: 初期化コードを追加する（`<script>` の末尾）**

```javascript
// アプリ起動
window.addEventListener('DOMContentLoaded', () => {
  const hasData = loadFromStorage();
  renderAll();
  if (hasData) showResumePrompt();
});
```

- [ ] **Step 3: renderAll 関数を追加する（全コンポーネントを再描画）**

```javascript
function renderAll() {
  document.getElementById('memberBadge').textContent = `${members.length} MEMBERS`;
  renderSidebar();
  renderMainArea(); // タブ構造 + 現在のタブ内容をまとめて描画
  renderRightPanel();
}

// renderMainArea の最後に各タブ描画を呼ぶよう修正する
// renderMainArea() の末尾に追加:
function renderCurrentTab() {
  if (currentTab === 0) renderRadar();
  if (currentTab === 1) renderMatrix();
  if (currentTab === 2) renderSimulator();
  if (currentTab === 3) renderAdvice();
}
// renderMainArea() の innerHTML 設定直後に renderCurrentTab() を呼ぶ
```

- [ ] **Step 4: 動作確認する**

1. メンバーを追加してページをリロード
2. 確認: 「前回のデータが見つかりました」バナーが表示されること
3. 「再開する」をクリックしてメンバーが復元されること
4. 「最初から」をクリックしてリセットされること

- [ ] **Step 5: コミット**

```powershell
git add team.html
git commit -m "feat: add localStorage auto-save and session resume"
```

---

## Task 10: PNG・JSON エクスポート

**Files:**
- Modify: `C:\Users\norih\mbti64\team.html`

- [ ] **Step 1: exportJSON 関数を追加する**

```javascript
function exportJSON() {
  const teamScore = calcTeamScore(members);
  const matrix = {};
  members.forEach(m1 => {
    members.forEach(m2 => {
      if (m1.id !== m2.id) {
        matrix[`${m1.name}-${m2.name}`] = calcCompat(m1.mbtiCode, m2.mbtiCode);
      }
    });
  });
  const m = calcMetrics(members);
  const data = {
    exportedAt: new Date().toISOString(),
    members: members.map(m => ({ name: m.name, mbtiCode: m.mbtiCode })),
    teamScore,
    compatMatrix: matrix,
    analysis: m ? {
      psychologicalStability: m.stability,
      socialDiversity: m.diversity,
      decisionBalance: m.decBalance,
      creativePotential: m.creative,
    } : null,
  };
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
  const url  = URL.createObjectURL(blob);
  const a    = document.createElement('a');
  a.href     = url;
  a.download = `mbti64-team-${new Date().toISOString().slice(0,10)}.json`;
  a.click();
  URL.revokeObjectURL(url);
}
```

- [ ] **Step 2: exportPNG 関数を追加する**

```javascript
function exportPNG() {
  const target = document.querySelector('.app-frame');
  html2canvas(target, { scale: 2, useCORS: true, backgroundColor: '#eef2f7' })
    .then(canvas => {
      const a = document.createElement('a');
      a.href = canvas.toDataURL('image/png');
      a.download = `mbti64-team-${new Date().toISOString().slice(0,10)}.png`;
      a.click();
    });
}
```

- [ ] **Step 3: 動作確認する**

1. メンバーを3人追加する
2. 「JSON出力」→ ダウンロードされたファイルを開いてデータが正しいこと
3. 「PNG保存」→ 画像が正しくキャプチャされること

- [ ] **Step 4: コミット**

```powershell
git add team.html
git commit -m "feat: add PNG and JSON export"
```

---

## Task 11: 最終統合テスト + デプロイ

**Files:**
- Modify: `C:\Users\norih\mbti64\team.html`（バグ修正があれば）

- [ ] **Step 1: ローカルでエンドツーエンドテストを実施する**

以下のシナリオをすべて手動で確認する:

| # | テスト | 期待結果 |
|---|---|---|
| 1 | 7人のメンバーを追加する（全サブタイプを含む） | サイドバーに全員表示・相性ドット更新 |
| 2 | 不正なコード（`ABCD-E`）を入力して追加 | エラーメッセージ表示・追加されない |
| 3 | 全4タブを切り替える | それぞれ正しいコンテンツが表示 |
| 4 | Aタイプを2人追加する | 右パネルに警告ボックスが表示 |
| 5 | 65点以下のペアを作る（例: INTJ-A と ESFP-D） | 要注意ペアに表示 |
| 6 | シミュレーターでコードを入力する | スコア変化とペア別相性が表示 |
| 7 | ページをリロードする | 再開バナーが表示・再開後にデータ復元 |
| 8 | JSONエクスポートする | 正しいJSONがダウンロードされる |
| 9 | PNGエクスポートする | 全体がキャプチャされた画像がダウンロードされる |
| 10 | 全員を削除する | 空状態メッセージが表示される |

- [ ] **Step 2: コンソールエラーがないことを確認する**

DevTools の Console タブを開いた状態で全操作を行い、赤いエラーがないこと。

- [ ] **Step 3: GitHub Pages にデプロイする**

```powershell
cd "C:\Users\norih\mbti64"
git add team.html
git commit -m "feat: complete MBTI64 Team Builder implementation"
git push
```

- [ ] **Step 4: 公開URLで動作確認する**

約1〜2分後に `https://norihikokawabata-oss.github.io/mbti64/team.html` にアクセスし、ローカルと同じ動作をすることを確認する。

---

## セルフレビュー結果

### 仕様カバレッジ確認

| 仕様セクション | 対応タスク |
|---|---|
| 3カラムレイアウト (WCAG AA) | Task 1 |
| メンバー入力・バリデーション | Task 2 |
| 相性計算アルゴリズム | Task 3 |
| 相性マトリクス | Task 4 |
| レーダーチャート | Task 5 |
| チーム分析・右パネル | Task 6 |
| シミュレーター | Task 7 |
| 仕事アドバイス | Task 8 |
| localStorage保存・復元 | Task 9 |
| PNG/JSONエクスポート | Task 10 |
| コミュニケーションガイド（インサイトボックス） | Task 5（getInsightText）+ Task 6（conflictHTML）|
| サブタイプ凡例 | Task 2（renderSidebar）|
| スコア凡例バー | Task 4（renderMatrix）|
| フェーズ適性 | Task 6（renderRightPanel）|

### 型・関数名の整合性

- `calcCompat(code1, code2)` → Task 3 で定義、Task 4/5/6/7 で使用 ✓
- `calcTeamScore(memberList)` → Task 3 で定義、Task 6/7 で使用 ✓
- `calcMetrics(memberList)` → Task 6 で定義、Task 8 で使用 ✓
- `scoreToCell(score)` → Task 4 で定義、Task 7 で使用 ✓
- `getBaseType(mbtiCode)` / `getSubtype(mbtiCode)` → Task 2 で定義、全タスクで使用 ✓
- `renderAll()` → Task 9 で定義、全 add/remove イベントから呼ぶ ✓
- `renderCurrentTab()` → Task 9 で定義、`renderMainArea()` 末尾から呼ぶ ✓
