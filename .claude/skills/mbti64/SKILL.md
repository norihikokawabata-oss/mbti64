---
name: mbti64
description: >
  MBTI 64分類診断アプリ（C:\Users\norih\mbti64\）の開発・保守・運用スキル。
  このアプリへのあらゆる作業（機能追加・デザイン変更・質問修正・キャラクター変更・
  十二支修正・デプロイ・QRコード更新・サーバー起動など）を行う際に必ず使用すること。
  「アプリを直して」「診断を変更して」「デプロイして」「サーバーを起動して」
  「QRを更新して」などの指示が来たら即座にこのスキルを参照する。
---

# MBTI 64分類診断 — 開発・保守スキル

## プロジェクト概要

| 項目 | 内容 |
|---|---|
| **メインファイル** | `C:\Users\norih\mbti64\index.html`（単一HTMLファイル） |
| **永続URL** | https://norihikokawabata-oss.github.io/mbti64/ |
| **GitHubリポジトリ** | https://github.com/norihikokawabata-oss/mbti64 |
| **ローカルサーバー** | `npx serve -p 3333 C:\Users\norih\mbti64\` |
| **QRページ** | `C:\Users\norih\mbti64\qr.html` |
| **起動スクリプト** | `C:\Users\norih\mbti64\start.ps1` |
| **ユーザーズガイド** | `C:\Users\norih\mbti64\MBTI64_UserGuide.pdf` |

---

## アーキテクチャ

**すべてのロジックは `index.html` の1ファイルに集約されている。**
外部ライブラリへの依存なし（Google Fontsのみ）。変更は常に `index.html` を直接編集する。

### 主要なJSオブジェクト

| オブジェクト | 役割 | 場所のヒント |
|---|---|---|
| `AXES[]` | 6軸の定義（E/I, S/N, T/F, J/P, 主導/支援, 挑戦/慎重） | `const AXES = [` で検索 |
| `Q[]` | 32問の質問データ（`ax`, `t`, `a`/`b`/`c`/`d`, `w`, `rev`） | `const Q = [` で検索 |
| `BASE{}` | 16MBTIタイプの説明（`name`, `desc`, `love`, `work`, `rel`） | `const BASE = {` で検索 |
| `SUB{}` | A/B/C/Dサブタイプの説明 | `const SUB = {` で検索 |
| `COMPAT{}` | 16タイプ相性データ | `const COMPAT = {` で検索 |
| `CELEB{}` | 有名人マッチング（タイプごと3名） | `const CELEB = {` で検索 |
| `FASHION{}` | ファッション提案＋カラーパレット | `const FASHION = {` で検索 |
| `FORTUNE_MSG{}` | 運勢メッセージ（7パターン×3カテゴリ） | `const FORTUNE_MSG = {` で検索 |
| `ZD[]` | 十二支SVGアイコン12体 | `const ZD = [` で検索 |
| `ZD_NAMES[]` | 十二支の名前 | `const ZD_NAMES = [` で検索 |
| `CHARS{}` | キャラクターSVG（A/B/C/D/W） | `const CHARS = {` で検索 |

### 主要な関数

| 関数 | 役割 |
|---|---|
| `startQuiz()` | 診断開始・初期化 |
| `renderQ()` | 質問画面描画（十二支配置含む） |
| `pick(choice)` | 選択肢選択・次問へ進む |
| `calcResult()` | スコア集計・タイプ判定 |
| `displayResult(scores, maxW)` | 結果画面描画 |
| `placeResultZodiacs()` | 結果画面の十二支配置（5タブに12体分配） |
| `getDailyFortune(mbti)` | 日付×タイプで今日の運勢生成 |
| `switchTab(idx)` | 結果タブ切り替え |
| `welcomeCharSVG()` | ウェルカム画面キャラクターSVG |
| `charSVG(...)` | 汎用キャラクターSVG生成 |

---

## 4択スコアリングの仕組み

```
leftWeights = [1.0, 0.67, 0.33, 0.0]  // A→Dの左軸寄与率
```
- **A** = 強く左軸（例: 強くE）
- **B** = やや左軸
- **C** = やや右軸
- **D** = 強く右軸（例: 強くI）
- `q.rev = true` のコントロール質問はA↔D反転して集計

サブタイプ判定（5軸目・6軸目）:
- 5軸（主導/支援）が左 AND 6軸（挑戦/慎重）が左 → **A（統率型）**
- 5軸が左 AND 6軸が右 → **B（調和型）**
- 5軸が右 AND 6軸が左 → **C（探求型）**
- 5軸が右 AND 6軸が右 → **D（慎重型）**

---

## 十二支（ZD）の配置ルール

### 質問画面
```javascript
// 4問ごとに12体ローテーション（A/B/C/D各選択肢に1体ずつ）
const zStart = (cur * 4) % 12;
['oz-a','oz-b','oz-c','oz-d'].forEach((id, i) => {
  el.innerHTML = ZD[(zStart + i) % 12];
});
```

### 結果画面（5タブに12体を分配）
```javascript
const dist = [[0,1,2],[3,4],[5,6],[7,8],[9,10,11]];
// tab0(性格)=3体, tab1(恋愛)=2体, tab2(仕事)=2体, tab3(相性)=2体, tab4(運勢)=3体
```

---

## キャラクターシステム

```javascript
const CHARS = {
  A: () => charSVG('#d8b4fe','#7c3aed','#a855f7','#ede9fe', ACC.crown),   // 紫・王冠
  B: () => charSVG('#fda4af','#e11d48','#f472b6','#fce7f3', ACC.hearts),  // ピンク・ハート
  C: () => charSVG('#7dd3fc','#0369a1','#38bdf8','#e0f2fe', ACC.wand),    // 水色・杖
  D: () => charSVG('#c4b5fd','#5b21b6','#818cf8','#eef2ff', ACC.book),    // 藤色・本
  W: welcomeCharSVG,  // ウェルカム画面専用（白髪アニメ風カジュアル）
};
```

質問画面では軸に応じてキャラクターが変わる:
```javascript
const axCharMap = ['A','B','C','D','A','C']; // ax 0-5 → CHARS key
```

---

## デプロイ手順（GitHub Pages）

### 方法A：ウェブUIでアップロード（推奨・コマンド不要）
1. https://github.com/norihikokawabata-oss/mbti64 を開く
2. 「Add file」→「Upload files」
3. `C:\Users\norih\mbti64\index.html` をドラッグ＆ドロップ
4. 「Commit changes」をクリック
5. 約1〜2分後に https://norihikokawabata-oss.github.io/mbti64/ に反映

### 方法B：GitHub CLI（要設定済みPAT）
```powershell
cd C:\Users\norih\mbti64
git add index.html
git commit -m "Update app"
git push
```

---

## ローカル開発サーバー

```powershell
# 起動（ポート3333）
npx serve -p 3333 "C:\Users\norih\mbti64"

# または start.ps1 を実行（QRコード自動生成＋ブラウザ起動）
cd C:\Users\norih\mbti64
.\start.ps1
```

アクセスURL: http://localhost:3333

---

## QRコード更新手順

`qr.html` 内のQRコードSVGを更新する場合:

```powershell
cd C:\Users\norih\mbti64
npm install qrcode --save-dev  # 初回のみ
node -e "
const QRCode = require('./node_modules/qrcode');
QRCode.toString('https://norihikokawabata-oss.github.io/mbti64/', {type:'svg', margin:1}, (err, svg) => {
  // svg を qr.html に埋め込む
  console.log(svg);
});
"
```

---

## よくある変更パターン

### 質問を変更する
`Q[]` 配列内の該当オブジェクトを編集。
- `ax`: 0〜5（軸番号）
- `t`: 質問文
- `a`/`b`/`c`/`d`: 選択肢テキスト
- `w`: 重み（省略時1）
- `rev: true`: コントロール質問（A↔D反転）

### タイプ説明文を変更する
`BASE{}` または `SUB{}` の該当フィールドを編集。

### 有名人を追加・変更する
`CELEB{}` の該当タイプキーの配列を編集（最大3名推奨）。

### ウェルカムキャラクターを変更する
`welcomeCharSVG()` 関数内のSVGを編集。

### 配色テーマを変更する
CSSの `:root` 変数（`--pmp`, `--plp`, `--pk` 等）を編集。

---

## 注意事項

- `index.html` は**1ファイルですべてが完結**している。外部JSファイルは存在しない。
- 変更後は**必ず `http://localhost:3333` でローカル確認**してからデプロイする。
- GitHub Pagesへの反映には**1〜2分かかる**。
- `qr.html` の QRコードは GitHub Pages URL（永続）を指している。
- ローカルの `start.ps1` で生成されるQRはローカルIP（一時的）を指している。
