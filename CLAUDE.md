# CLAUDE.md

このファイルは `C:\Users\norih\mbti64\` プロジェクト専用の指示ファイル。
グローバル設定（`~/.claude/CLAUDE.md` および `~/CLAUDE.md`）はすべて引き続き有効。

---

## プロジェクト概要

**MBTI 64分類診断** — MBTIの16タイプに独自2軸（行動スタイル・思考傾向）を加えて64タイプに分類する自己理解Webアプリ。

| 項目 | 内容 |
|---|---|
| **メインファイル** | `index.html`（単一HTMLファイル・外部JS依存なし） |
| **永続URL** | https://norihikokawabata-oss.github.io/mbti64/ |
| **GitHubリポジトリ** | https://github.com/norihikokawabata-oss/mbti64（`main`ブランチ＝公開ブランチ） |
| **ホスティング** | GitHub Pages（静的配信・同時アクセス無制限） |
| **質問数** | 32問・4択・6軸測定 |

詳細なアーキテクチャ・データ構造・スコアリングロジックは `.claude/skills/mbti64/SKILL.md` を参照すること。

### MBTI64 Team Builder（`team.html`）

診断アプリと対をなす、チームの相性を分析するツール。

| 項目 | 内容 |
|---|---|
| **メインファイル** | `team.html`（単一HTMLファイル、3カラムレイアウト） |
| **永続URL** | https://norihikokawabata-oss.github.io/mbti64/team.html |
| **構成** | サイドバー（メンバー管理）／メインエリア（4タブ：レーダー・相性マトリクス・シミュレーター・アドバイス）／右パネル（チーム分析） |

#### MBTI64コードとサブタイプ

- コード表記：`XXXX-Y`（例：`INTJ-A`）。`X`はMBTI16ベースタイプ、`Y`はサブタイプ
- サブタイプは5軸目（主導/支援）×6軸目（挑戦/慎重）の組み合わせ
  - **A（統率型）**：主導・挑戦　**B（調和型）**：主導・慎重
  - **C（探求型）**：支援・挑戦　**D（慎重型）**：支援・慎重

#### 相性スコア計算

```
最終スコア = ベーススコア + サブタイプ修正値（0〜100に丸め）

ベーススコア（COMPATデータの best/good/care による）：
  best=92点／good=78点／care=58点／その他=70点

サブタイプ修正値：
  A×D, D×A = -10点（決定権の衝突）　A×A = -5点（リーダー気質の衝突）
  B×C, C×B = +8点（理想的補完関係）　B×B/C×C/D×D = +5点
```

このロジックは `team.html` 内の `COMPAT` / `SUBTYPE_MODIFIERS` / `calcCompat()` と、スキル `skills/mbti64-team-report/scripts/generate_report.py` の**両方に実装されている（二重管理）**。片方を直したら必ず両方を同期すること。

#### レイアウト（フルスクリーン構成・重要）

`html → body → .app-wrap → .app-frame → .app-body` をフレックスチェーンで連結し、ビューポート全体（100vh×100vw）にエッジツーエッジ表示する。`.app-wrap` に `max-width` や `padding` を追加すると余白が生まれて画面いっぱいに表示されなくなるため、レイアウト変更時は注意する。`.sidebar` / `.right-panel` / `.main-area` は個別に `overflow-y:auto` を持ち、ページ全体はスクロールしない設計。

#### カラーパレット（パステルグリーン基調・2026-06-25変更）

```css
--bg:#e8f5e9; --main:#f1f8f2; --card2:#e8f5e9;
--border:#c8e6c9; --border2:#a5d6a7;
--accent:#6d28d9;  /* アクセントは紫のまま */
```

#### XSS対策

ユーザー入力（メンバー名）を `innerHTML` に挿入する箇所は必ず `escHtml()` でエスケープすること。

---

## 利用可能なSkills

### プロジェクトローカル（`.claude/skills/`）

| Skill名 | 用途 |
|---|---|
| `mbti64` | アプリ保守・開発スキル。機能追加・デザイン変更・デプロイ・QR更新・サーバー起動など全般 |
| `mbti64-userguide` | ユーザーズガイドPDF生成スキル。`index.html`解析→HTML作成→Playwright PDF出力 |

### グローバル（`~/.claude/skills/`）

| Skill名 | 用途 |
|---|---|
| `mbti64-team-report` | MBTI64コード（`名前:コード` 形式テキスト）からチーム相性分析PDFを自動生成。**ソースは本リポジトリの `skills/mbti64-team-report/`**、変更時はグローバル側に同期する |

```powershell
# generate_report.py 編集後の同期コマンド
Copy-Item "C:\Users\norih\mbti64\skills\mbti64-team-report\scripts\generate_report.py" `
  "C:\Users\norih\.claude\skills\mbti64-team-report\scripts\generate_report.py"
```

---

## デプロイ手順

### 推奨：GitHub Web UIアップロード（コマンド不要）
1. https://github.com/norihikokawabata-oss/mbti64 を開く
2. 「Add file」→「Upload files」→ `index.html` をドラッグ＆ドロップ
3. 「Commit changes」
4. 1〜2分で https://norihikokawabata-oss.github.io/mbti64/ に反映

### GitHub Pages設定の既知の落とし穴
Settings → Pages の **Branch が「None」のままだとPagesが無効化される。**
「main」に変更して Save するまでデプロイされない（2026-06-25 セッションで発覚・解決済み）。

---

## QRコード生成

CDN経由のQRCode.js（jsdelivr等）はローカル開発サーバー上で `ReferenceError: QRCode is not defined` が発生し不安定。
**ローカルに `npm install qrcode` してNode.jsでSVGを直接生成し、HTMLに埋め込む方式を使うこと。**

```powershell
cd C:\Users\norih\mbti64
node -e "
const QRCode = require('./node_modules/qrcode');
QRCode.toString('https://norihikokawabata-oss.github.io/mbti64/', {type:'svg', margin:1}, (err, svg) => console.log(svg));
"
```

生成したSVGを `qr.html` の `.qr-wrap` 内に貼り替える。

---

## ユーザーズガイドPDF生成

**HTML作成 → Playwright `page.pdf()`** の方式を採用する（reportlab等のPython直書きより日本語フォント・デザイン再現度が高いため）。

1. `index.html` を解析して機能・データを把握
2. `userguide.html`（A4・複数ページ構成）を作成
3. ローカルサーバー起動（`npx serve -p 3333 .`）
4. Playwrightで `userguide.html` を開き `page.pdf()` でPDF出力

手順の詳細は `.claude/skills/mbti64-userguide/SKILL.md` を参照。

### Team Builder操作マニュアル（`generate_manual.py`・reportlab方式）

`team.html` 側の操作マニュアルは reportlab/Platypus で直接PDF生成している（`MBTI64_TeamBuilder_Manual.pdf`）。

**既知の不具合と対策**：テーブルのヘッダー行に `Paragraph` オブジェクトを格納したまま `str(c)` で再ラップすると、Paragraphの内部リプレゼンテーション文字列がそのままセルに描画され `LayoutError`（行高が722pt超のフレームを超過）になる。**テーブルのヘッダー行は必ずプレーン文字列にする**（`Paragraph` を直接rowデータに入れない）。

日本語フォントは `HeiseiKakuGo-W5`（太字）/ `HeiseiMin-W3`（標準）のCIDフォントを使用。Unicodeの上付き・下付き文字や絵文字はビルトインフォントで描画できないため使わない。

---

## ローカル開発サーバー

```powershell
npx serve -p 3333 "C:\Users\norih\mbti64"
# または
.\start.ps1   # QRコード自動生成＋ブラウザ起動
```

---

## 同時アクセスに関する重要な前提

- **GitHub Pages版**：静的ファイルをCDN配信のため同時アクセス数は実質無制限。ローカルPCの電源状態と無関係に24時間稼働。
- **ローカルサーバー版**（`start.ps1`）：同一Wi-Fi内のみ。ホストPCがシャットダウンすると全員アクセス不可になる。

ユーザーへの説明時はこの違いを明確に区別すること。

---

## Git運用上の注意

- このリポジトリには**コミットメッセージを自動整形する仕組み**が存在する。指定した一言メッセージが詳細な箇条書きメッセージに変換されることがある（正常な動作）。
- `node_modules/` は `.gitignore` 済み。
- `.claude/settings.local.json` と `.superpowers/` も `.gitignore` 済み（個人設定・作業ディレクトリのため）。
- **push は必ずユーザーに確認してから実行する**（グローバルルールの「破壊的操作の実行前確認」に準拠）。

### 2リモート構成（2026-06-25〜）

| リモート名 | リポジトリ | 公開設定 | 用途 |
|---|---|---|---|
| `origin` | `mbti64` | Public | GitHub Pages公開用。`main` push で1〜2分後に反映 |
| `private` | `mbti64-private` | Private | ソース全体・スキルのバックアップ |

```powershell
# 公開側だけ反映
git push origin main
# バックアップも取る場合
git push origin main; git push private main
```

認証は `gh auth token` で取得したOAuthトークンをリモートURLに都度埋め込む方式（Windows Credential Managerの資格情報競合を回避するため）：

```powershell
$token = (gh auth token)
git remote set-url origin "https://oauth2:$token@github.com/norihikokawabata-oss/mbti64.git"
git remote set-url private "https://oauth2:$token@github.com/norihikokawabata-oss/mbti64-private.git"
```

---

## 関連ドキュメント

- Obsidian: `ClaudeCode設定/MBTI64アプリ・ユーザーズガイド作成とSkill化.md` に作業経緯の詳細ログあり
- Obsidian: `ClaudeCode設定/MBTI64 Team Builder PDF・スキル化セッション記録.md` に Team Builder側の作業経緯（PDF不具合修正・レイアウト修正・スキル化・Git運用）あり
- `docs/superpowers/` 配下にチームビルダー機能の設計仕様・実装プランあり
