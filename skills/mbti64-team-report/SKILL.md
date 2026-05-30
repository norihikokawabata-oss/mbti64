---
name: mbti64-team-report
description: |
  MBTI64コードからチーム相性分析PDFレポートを自動生成するスキル。
  「チームを分析して」「MBTI64でレポートを作って」「メンバーの相性を確認したい」
  「チーム分析のPDFをください」「ワークショップ前にメンバー構成を分析して」
  「採用候補をチームに加えたらどうなる」など、MBTI64コードが絡む分析依頼には
  積極的にこのスキルを使うこと。メンバー名とMBTI64コード（例: 田中 INTJ-A）を
  テキストで受け取るだけで相性マトリクス・特性分析・個別アドバイス・要注意ペアを
  含む日本語PDFが生成される。
---

# MBTI64 チーム分析レポート生成スキル

## 概要

メンバーのMBTI64コードを受け取り、Pythonスクリプトで分析してPDFレポートを生成する。
reportlab（日本語CIDフォント）を使った見やすいレポートが1コマンドで作れる。

## 入力パース

以下のすべての形式を受け付ける（柔軟にパースすること）：

```
田中 INTJ-A
山田 ENFP-B
佐藤 ISTP-C
```

```
田中:INTJ-A, 山田:ENFP-B, 佐藤:ISTP-C
```

```json
[{"name":"田中","code":"INTJ-A"},{"name":"山田","code":"ENFP-B"}]
```

パース後は `名前:コード` をカンマ区切りで結合した文字列にする：
`--members "田中:INTJ-A,山田:ENFP-B,佐藤:ISTP-C"`

## 実行手順

1. **メンバーデータをパース**して `名前:コード` 形式に変換する

2. **出力先を決める**
   - ユーザー指定があればそこに
   - なければカレントディレクトリに `team_report_YYYYMMDD.pdf`

3. **スクリプトを実行**する（スキルのディレクトリを `<SKILL_DIR>` に置き換える）:
   ```powershell
   python "<SKILL_DIR>/scripts/generate_report.py" `
     --members "田中:INTJ-A,山田:ENFP-B,佐藤:ISTP-C" `
     --output "C:\path\to\team_report_20260525.pdf"
   ```
   Windows では PowerShell のバッククォート継続、Mac/Linux ではバックスラッシュ。

4. **成功したらPDFを開く**（Windows）:
   ```powershell
   Start-Process "C:\path\to\team_report_20260525.pdf"
   ```

5. **ユーザーに伝える**: 何人のメンバーを分析し、どこにPDFを保存したか

## エラー対応

| エラー | 対処 |
|--------|------|
| メンバーが1人以下 | 「2人以上のメンバーが必要です」と伝える |
| 不正なMBTI64コード | 有効形式は `XXXX-Y`（例: INTJ-A）。16種のベースタイプ + A/B/C/D |
| `reportlab` 未インストール | `pip install reportlab` を実行してから再試行 |
| その他のエラー | エラーメッセージをユーザーに見せてデバッグを手伝う |

## スキルディレクトリの特定

インストール先（どちらでも可）：
- グローバル: `C:\Users\norih\.claude\skills\mbti64-team-report\scripts\generate_report.py`
- プロジェクト内ソース（正）: `C:\Users\norih\mbti64\skills\mbti64-team-report\scripts\generate_report.py`

スクリプトの変更はプロジェクト内ソースを編集し、グローバル側にコピーして同期する。

```powershell
# 同期コマンド
Copy-Item "C:\Users\norih\mbti64\skills\mbti64-team-report\scripts\generate_report.py" `
  "C:\Users\norih\.claude\skills\mbti64-team-report\scripts\generate_report.py"
```

## レポートの内容

生成されるPDFは以下の7セクション構成：
1. 表紙（チーム名・日付・メンバー一覧）
2. チーム総合スコア・4特性（安定性/多様性/意思決定/創造性）
3. 相性マトリクス（全ペアのスコア表）
4. サブタイプ分布（A/B/C/D の人数）
5. 個別メンバー分析（強み・配慮点・推奨役割）
6. チームアドバイス（会議・意思決定・コンフリクト予防）
7. 要注意ペア（65点未満のペアと対処法）
