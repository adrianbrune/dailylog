# Startet die lokale Ernährungs-Oberfläche (falls nötig) und öffnet sie im Browser.
# Aufruf: powershell -ExecutionPolicy Bypass -File start.ps1 [-Reiter analyse] [-KeinBrowser] [-Neustart]
param(
    [string]$Reiter = "",
    [switch]$KeinBrowser,
    [switch]$Neustart,
    [string]$Ordner = "C:\Users\adrian\repos\dailylog",
    [int]$Port = 8765
)
$ErrorActionPreference = "Stop"
$url = "http://127.0.0.1:$Port"
$app = Join-Path $Ordner "src"

function Test-Laeuft {
    try { Invoke-RestMethod "$url/api/stand" -TimeoutSec 2 | Out-Null; return $true } catch { return $false }
}

if (-not (Test-Path (Join-Path $app "gui.py"))) { Write-Output "FEHLER: gui.py nicht gefunden in $app"; exit 1 }

$py = $null
foreach ($k in "python", "py") { if (Get-Command $k -ErrorAction SilentlyContinue) { $py = $k; break } }
if (-not $py) { Write-Output "FEHLER: Python nicht gefunden (weder 'py' noch 'python')."; exit 1 }
Write-Output ("Python: " + (& $py --version 2>&1))

if ($Neustart -and (Test-Laeuft)) {
    $pids = (Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue).OwningProcess | Select-Object -Unique
    foreach ($p in $pids) { Stop-Process -Id $p -Confirm:$false; Write-Output "Alte Oberfläche beendet (PID $p)." }
    Start-Sleep -Milliseconds 800
}

if (Test-Laeuft) {
    Write-Output "Oberfläche läuft bereits: $url"
} else {
    # losgelöst starten, damit sie weiterläuft, wenn die Claude-Sitzung endet; Browser öffnet dieses Skript selbst
    $proc = Start-Process $py -ArgumentList "gui.py", "--port", "$Port", "--kein-browser", "--ordner", "`"$Ordner`"" -WorkingDirectory $app -WindowStyle Minimized -PassThru
    $ok = $false
    for ($i = 0; $i -lt 20; $i++) { Start-Sleep -Milliseconds 500; if (Test-Laeuft) { $ok = $true; break } }
    if (-not $ok) { Write-Output "FEHLER: Oberfläche antwortet nicht auf $url (PID $($proc.Id))."; exit 1 }
    Write-Output "Oberfläche gestartet: $url (PID $($proc.Id), Fenster minimiert; Schließen des Fensters beendet sie)"
}

try { Invoke-RestMethod "$url/api/analyse" -TimeoutSec 5 | Out-Null; Write-Output "Analyse-API: ok" }
catch { Write-Output "WARNUNG Analyse-API: $($_.Exception.Message) (alte Version läuft? Dann mit -Neustart aufrufen)" }

$ziel = if ($Reiter) { "$url/#$Reiter" } else { $url }
if (-not $KeinBrowser) { Start-Process $ziel; Write-Output "Im Browser geöffnet: $ziel" }
