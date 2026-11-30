---
name: mbti64-userguide
description: >
  MBTI 64分類診断アプリのユーザーズガイドPDFを生成・更新するスキル。
  「ユーザーズガイドを作って」「ガイドを更新して」「PDFを再生成して」
  「マニュアルを作って」などの指示が来たら即座にこのスキルを使用すること。
  index.html を解析して機能を把握し、HTML形式のガイドを作成してPlaywrightでPDF出力する。
---

# MBTI 64分類診断 — ユーザーズガイド生成スキル

## 概要

このスキルは以下の流れでユーザーズガイドPDFを生成する:

```
① index.html を読んで機能・データを把握
       ↓
② userguide.html を作成（A4・11ページ構成のデザインガイド）
       ↓
③ Playwright で PDF 出力（A4サイズ・背景色あり）
       ↓
④ MBTI64_UserGuide.pdf を保存
```

---

## ステップ① — index.html を解析して把握すべき情報

以下のキーワードで `index.html` を検索し、現在の状態を把握してから執筆する:

| 把握すべき内容 | 検索キーワード |
|---|---|
| 質問数・軸構成 | `const Q = [`, `const AXES = [` |
| 16タイプ名 | `const BASE = {` |
| サブタイプ説明 | `const SUB = {` |
| 機能一覧 | `CELEB`, `FASHION`, `FORTUNE_MSG`, `COMPAT` |
| アクセスURL | `github.io`, `localhost:3333` |
| 十二支配置ロジック | `ZD_NAMES`, `placeResultZodiacs` |

---

## ステップ② — userguide.html の構成

`C:\Users\norih\mbti64\userguide.html` に出力する。

### ページ構成（全11ページ）

| ページ | 内容 |
|---|---|
| 表紙 | タイトル・URL・基本情報・十二支アイコン列 |
| 目次 | 全章のページ番号付き一覧 |
| Chapter 1 | アプリ概要（機能一覧表・動作環境） |
| Chapter 2 | アクセス方法（URL・QRコード・ローカルサーバー） |
| Chapter 3 | 診断の受け方（ステップ・4択の意味・UI説明） |
| Chapter 4 | 結果画面の見方（タイプコード・5タブ解説） |
| Chapter 4続 | 軸グラフの見方（6軸の説明） |
| Chapter 5 | 64タイプの仕組み（サブタイプA/B/C/D・全タイプ一覧） |
| Chapter 6 | 結果の共有方法（画像・URL・再表示） |
| Chapter 7 | 十二支アイコンについて（配置ルール・一覧） |
| Chapter 8 | よくある質問（FAQ 7項目） |

### デザイン仕様

- **サイズ**: A4（`width: 210mm; min-height: 297mm`）
- **テーマカラー**: 紫（`#7c3aed`）× ピンク（`#ec4899`）グラデーション
- **フォント**: `'Noto Sans JP'`（本文）、`'Noto Serif JP'`（見出し）— Google Fonts CDN
- **表紙背景**: `linear-gradient(160deg, #1a0533, #2d1b69, #4c1d95, #6b21a8)`
- **本文背景**: 白（`#ffffff`）または淡紫（`#faf5ff`）
- **ページ番号**: 右下に配置

### 重要なCSSクラス

```css
.page          /* 各ページの枠（page-break-after: always） */
.cover         /* 表紙（暗い紫背景・中央揃え） */
.chapter-tag   /* 章番号バッジ（紫グラデーション） */
.chapter-h1    /* 章タイトル（.grad でグラデーションテキスト） */
.step          /* ステップ説明（番号付き丸ボタン＋本文） */
.tab-card      /* タブ説明カード（アイコン＋タイトル＋説明） */
.axis-row      /* 軸説明行（文字バッジ＋軸名＋説明） */
.subtype-card  /* サブタイプカード（2×2グリッド） */
.faq-item      /* FAQ項目（Q行＋A行） */
.access-box    /* URLボックス（暗い紫背景・等幅フォント） */
.hint          /* 黄色ヒントボックス */
.note          /* 青色注意ボックス */
```

---

## ステップ③ — PDF 出力

### ローカルサーバーが必要

PDF出力前に `http://localhost:3333` が動いていることを確認する。
動いていない場合は起動する:

```powershell
Start-Process "cmd" -ArgumentList "/k npx serve -p 3333 `"C:\Users\norih\mbti64`""
Start-Sleep -Seconds 4
```

### Playwright で PDF 生成

```javascript
// mcp__plugin_playwright_playwright__browser_run_code_unsafe で実行
async (page) => {
  await page.goto('http://localhost:3333/userguide.html', { waitUntil: 'networkidle' });
  await page.waitForTimeout(2000);  // フォント読み込み待ち
  const pdf = await page.pdf({
    path: 'C:\\Users\\norih\\mbti64\\MBTI64_UserGuide.pdf',
    format: 'A4',
    printBackground: true,
    margin: { top: '0mm', right: '0mm', bottom: '0mm', left: '0mm' }
  });
  return `PDF generated: ${pdf.length} bytes`;
}
```

### 出力先
```
C:\Users\norih\mbti64\MBTI64_UserGuide.pdf
```

---

## 更新時の注意事項

### アプリが更新された場合の更新ポイント

| 更新内容 | ガイドで変更すべき箇所 |
|---|---|
| 質問数の変更 | Chapter 3「全◯問」の記載 |
| タブの追加・削除 | Chapter 4「5つのタブ」セクション |
| URLの変更 | 表紙・Chapter 2・アクセスボックス・qr.html |
| 機能追加 | Chapter 1「主な機能」テーブル |
| 十二支配置変更 | Chapter 7「結果画面での配置」テーブル |

### QRコードの更新

`userguide.html` 内のQRコードSVGは GitHub Pages URL に固定されている。
URLが変わった場合は以下で再生成:

```powershell
cd C:\Users\norih\mbti64
node -e "
const QRCode = require('./node_modules/qrcode');
const url = 'https://norihikokawabata-oss.github.io/mbti64/';
QRCode.toString(url, {type:'svg', margin:1}, (err, svg) => { console.log(svg); });
"
```

生成したSVGを `userguide.html` の `.qr-wrap` 内に貼り替える。

---

## 完了確認チェックリスト

- [ ] `userguide.html` が `C:\Users\norih\mbti64\` に保存されている
- [ ] ローカルサーバー（port 3333）が起動している
- [ ] PDF が `C:\Users\norih\mbti64\MBTI64_UserGuide.pdf` に出力されている
- [ ] PDF のファイルサイズが 1MB 以上（フォント・背景色が正常に含まれている目安）
- [ ] エクスプローラーでPDFを開いて表紙・目次・本文を目視確認する
