# ============================================================
# MBTI 64分類診断 - QRコード配布起動スクリプト
# ============================================================
# 使い方:
#   PowerShell で実行: .\start.ps1
#   または右クリック → PowerShell で実行
# ============================================================

param(
  [int]$Port = 3333
)

$ErrorActionPreference = 'Continue'
$Dir = $PSScriptRoot

# ── バナー ───────────────────────────────────────────────────
Clear-Host
Write-Host ""
Write-Host "  ╔══════════════════════════════════════════╗" -ForegroundColor Magenta
Write-Host "  ║   MBTI 64分類診断  QRコード配布ツール   ║" -ForegroundColor Magenta
Write-Host "  ╚══════════════════════════════════════════╝" -ForegroundColor Magenta
Write-Host ""

# ── 1. ローカル IP 取得 ──────────────────────────────────────
Write-Host "  [1/4] ネットワーク情報を取得中..." -ForegroundColor Cyan

$ip = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object {
  $_.PrefixOrigin -in @('Dhcp','Manual') -and
  $_.IPAddress -notmatch '^127\.' -and
  $_.IPAddress -notmatch '^169\.254\.'
} | Sort-Object -Property {
  if ($_.InterfaceAlias -match 'Wi.?Fi|wlan|Wireless') { 0 } else { 1 }
} | Select-Object -First 1).IPAddress

if (-not $ip) {
  $ip = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object {
    $_.IPAddress -notmatch '^127\.' -and $_.IPAddress -notmatch '^169\.254\.'
  } | Select-Object -First 1).IPAddress
}

if (-not $ip) {
  Write-Host "  [警告] LAN の IP が見つかりません。スマホと同じ Wi-Fi に接続してください。" -ForegroundColor Yellow
  $ip = "localhost"
}

$appUrl = "http://${ip}:${Port}"
Write-Host "  → アプリ URL: $appUrl" -ForegroundColor Yellow
Write-Host ""

# ── 2. QR コード SVG 生成 ────────────────────────────────────
Write-Host "  [2/4] QR コードを生成中 (npx qrcode)..." -ForegroundColor Cyan

$svgPath  = Join-Path $Dir "qr_code.svg"
$svgBlock = $null

try {
  & cmd /c "npx --yes qrcode -t svg -o `"$svgPath`" `"$appUrl`"" 2>&1 | Out-Null
  if (Test-Path $svgPath) {
    $raw = Get-Content $svgPath -Raw -Encoding UTF8
    $raw = $raw -replace '<\?xml[^>]+\?>\s*', ''
    $raw = $raw -replace '<!DOCTYPE[^>]+>\s*', ''
    # SVG を 220px に固定
    $raw = $raw -replace '<svg ([^>]+)width="[^"]*"', '<svg $1width="220"'
    $raw = $raw -replace '<svg ([^>]+)height="[^"]*"', '<svg $1height="220"'
    $svgBlock = $raw.Trim()
    Write-Host "  → SVG 生成: 成功" -ForegroundColor Green
  } else {
    Write-Host "  → SVG 生成: ファイルが作成されませんでした" -ForegroundColor Yellow
  }
} catch {
  Write-Host "  → SVG 生成: エラー ($($_.Exception.Message))" -ForegroundColor Yellow
}

# ── 3. qr.html を生成 ────────────────────────────────────────
Write-Host "  [3/4] QR ページを生成中..." -ForegroundColor Cyan

if ($svgBlock) {
  $qrDisplay = "<div class=`"qr-wrap`">$svgBlock</div>"
} else {
  $qrDisplay = @"
<div class="qr-wrap no-qr">
  <div>
    <p>QR コードの生成に失敗しました</p>
    <p>下記の URL を手動で入力してください</p>
  </div>
</div>
"@
}

$htmlContent = @"
<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>QRコード | MBTI 64分類診断</title>
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body {
  min-height: 100vh;
  background: linear-gradient(135deg, #1a0533 0%, #2d1b69 50%, #1a0533 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: -apple-system, BlinkMacSystemFont, 'Hiragino Maru Gothic ProN',
    'Hiragino Sans', 'Yu Gothic UI', Meiryo, sans-serif;
  color: #fff;
}
.card {
  background: rgba(255,255,255,.09);
  backdrop-filter: blur(24px);
  border: 1px solid rgba(255,255,255,.16);
  border-radius: 28px;
  padding: 44px 36px;
  max-width: 440px;
  width: 92%;
  text-align: center;
}
.badge {
  display: inline-block;
  background: linear-gradient(135deg, #a855f7, #ec4899);
  font-size: .72rem;
  font-weight: 700;
  padding: 5px 14px;
  border-radius: 20px;
  letter-spacing: .08em;
  margin-bottom: 16px;
}
h1 { font-size: 1.35rem; color: #f9a8d4; margin-bottom: 6px; font-weight: 700; }
.sub { font-size: .83rem; color: #c4b5fd; margin-bottom: 28px; }
.qr-wrap {
  background: #fff;
  border-radius: 18px;
  padding: 16px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 24px;
  box-shadow: 0 12px 40px rgba(0,0,0,.35);
  min-width: 252px;
  min-height: 252px;
}
.qr-wrap svg { width: 220px; height: 220px; display: block; }
.no-qr {
  color: #9ca3af;
  font-size: .8rem;
  line-height: 1.8;
  text-align: center;
}
.url-box {
  background: rgba(255,255,255,.07);
  border: 1px solid rgba(255,255,255,.14);
  border-radius: 12px;
  padding: 12px 18px;
  font-family: 'Courier New', Courier, monospace;
  font-size: .95rem;
  color: #e9d5ff;
  margin-bottom: 16px;
  word-break: break-all;
  letter-spacing: .04em;
  cursor: text;
  user-select: all;
}
.btn {
  background: linear-gradient(135deg, #a855f7, #ec4899);
  color: #fff;
  border: none;
  border-radius: 12px;
  padding: 11px 28px;
  font-size: .9rem;
  cursor: pointer;
  font-family: inherit;
  font-weight: 600;
  transition: transform .12s, box-shadow .12s;
  box-shadow: 0 4px 16px rgba(168,85,247,.4);
}
.btn:hover { box-shadow: 0 6px 22px rgba(168,85,247,.6); }
.btn:active { transform: scale(.97); }
.note {
  margin-top: 22px;
  font-size: .78rem;
  color: #a78bfa;
  line-height: 1.8;
}
.note strong { color: #f9a8d4; }
</style>
</head>
<body>
<div class="card">
  <div class="badge">📱 スマホで読み取ってください</div>
  <h1>MBTI 64分類診断</h1>
  <p class="sub">QRコードを読み取ってアプリを起動</p>

  $qrDisplay

  <div class="url-box" id="url-text">$appUrl</div>
  <button class="btn" id="copy-btn" onclick="copyUrl()">URLをコピー</button>

  <p class="note">
    <strong>同じ Wi-Fi</strong> に接続したスマホで<br>
    上の QR を読み取ると診断がスタートします<br><br>
    診断 URL: $appUrl
  </p>
</div>
<script>
function copyUrl() {
  var url = '$appUrl';
  var btn = document.getElementById('copy-btn');
  if (navigator.clipboard) {
    navigator.clipboard.writeText(url).then(function() {
      btn.textContent = 'コピーしました！';
      setTimeout(function() { btn.textContent = 'URLをコピー'; }, 2000);
    });
  } else {
    var ta = document.createElement('textarea');
    ta.value = url;
    document.body.appendChild(ta);
    ta.select();
    document.execCommand('copy');
    document.body.removeChild(ta);
    btn.textContent = 'コピーしました！';
    setTimeout(function() { btn.textContent = 'URLをコピー'; }, 2000);
  }
}
</script>
</body>
</html>
"@

$htmlPath = Join-Path $Dir "qr.html"
[System.IO.File]::WriteAllText($htmlPath, $htmlContent, [System.Text.Encoding]::UTF8)
Write-Host "  → qr.html: 生成完了" -ForegroundColor Green
Write-Host ""

# ── 4. サーバー起動 & ブラウザ表示 ──────────────────────────
Write-Host "  [4/4] サーバーを起動中 (ポート $Port)..." -ForegroundColor Cyan

$serverCmd = "title MBTI64-Server && echo. && echo   MBTI 64分類診断サーバー起動中 (Port $Port) && echo   停止: このウィンドウを閉じてください && echo. && npx serve -p $Port `"$Dir`""
Start-Process "cmd" -ArgumentList "/k $serverCmd"

Write-Host "  → サーバーウィンドウを起動しました" -ForegroundColor Green
Write-Host "  → ブラウザ起動まで 3 秒待機..." -ForegroundColor Gray
Start-Sleep -Seconds 3

$qrPageUrl = "http://localhost:${Port}/qr.html"
Start-Process $qrPageUrl

Write-Host ""
Write-Host "  ══════════════════════════════════════════════" -ForegroundColor Magenta
Write-Host "  ✅ 準備完了！" -ForegroundColor Green
Write-Host "  ══════════════════════════════════════════════" -ForegroundColor Magenta
Write-Host ""
Write-Host "  スマホで QR コードを読み取ってください" -ForegroundColor White
Write-Host "  アプリ URL: $appUrl" -ForegroundColor Yellow
Write-Host ""
Write-Host "  QR ページ (ブラウザ): $qrPageUrl" -ForegroundColor Cyan
Write-Host ""
Write-Host "  終了: 'MBTI64-Server' ウィンドウを閉じてください" -ForegroundColor Gray
Write-Host ""
