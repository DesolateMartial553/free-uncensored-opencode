# Installer for native Windows (PowerShell). UNTESTED on real Windows: please report problems.
# Run from the repo folder:   powershell -ExecutionPolicy Bypass -File install\install.ps1
# Copies unc / kaggle-url into %LOCALAPPDATA%\Programs\free-uncensored-opencode, adds that folder to your
# user PATH, and puts the default rules in %USERPROFILE%\.config\opencode-unc\AGENTS.md (never overwritten).

$ErrorActionPreference = "Stop"
$Here = Split-Path -Parent $PSScriptRoot
$Dest = Join-Path $env:LOCALAPPDATA "Programs\free-uncensored-opencode"
$Conf = Join-Path $env:USERPROFILE ".config\opencode-unc"

# 1. Python 3.8+ (the "py" launcher from python.org, or "python")
$py = $null
if (Get-Command py -ErrorAction SilentlyContinue) { $py = "py" }
elseif (Get-Command python -ErrorAction SilentlyContinue) { $py = "python" }
if (-not $py) {
    Write-Host "Python not found. Install Python 3.8+ from https://www.python.org/downloads/ (tick 'Add python.exe to PATH'), then run this again." -ForegroundColor Red
    exit 1
}
& $py -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)"
if ($LASTEXITCODE -ne 0) { Write-Host "Python 3.8 or newer is needed." -ForegroundColor Red; exit 1 }
$pyExe = (Get-Command $py).Source             # full path, so the wrapper works from any folder
$pyArgs = if ($py -eq "py") { "-3" } else { "" }

# 2. Copy the scripts and create .cmd wrappers so you can type `unc` and `kaggle-url`
New-Item -ItemType Directory -Force -Path $Dest, $Conf | Out-Null
foreach ($name in @("unc", "kaggle-url")) {
    Copy-Item (Join-Path $Here "scripts\$name.py") (Join-Path $Dest "$name.py") -Force
    $wrapper = "@echo off`r`n`"$pyExe`" $pyArgs `"%~dp0$name.py`" %*`r`n"
    Set-Content -Path (Join-Path $Dest "$name.cmd") -Value $wrapper -Encoding ASCII -NoNewline
    Write-Host "installed $Dest\$name.cmd"
}

# 3. Default rules for the uncensored model (kept if you already have your own)
$agents = Join-Path $Conf "AGENTS.md"
if (Test-Path $agents) { Write-Host "kept your existing $agents" }
else { Copy-Item (Join-Path $Here "config\AGENTS.md") $agents; Write-Host "installed default rules to $agents" }

# 4. Add the install folder to your user PATH (no admin needed)
$userPath = [Environment]::GetEnvironmentVariable("Path", "User")
if (-not $userPath) { $userPath = "" }
if (-not ($userPath -split ";" | Where-Object { $_ -eq $Dest })) {
    [Environment]::SetEnvironmentVariable("Path", ($userPath.TrimEnd(";") + ";" + $Dest), "User")
    Write-Host "added $Dest to your user PATH (open a NEW terminal for it to take effect)"
}

# 5. OpenCode check
if (Get-Command opencode -ErrorAction SilentlyContinue) { Write-Host "OpenCode found: $(opencode --version)" }
else {
    Write-Host ""
    Write-Host "OpenCode is not installed yet. Install Node.js LTS from https://nodejs.org, then run:  npm install -g opencode-ai" -ForegroundColor Yellow
    Write-Host "(or with Scoop:  scoop install opencode). Then open a new terminal."
}
Write-Host ""
Write-Host "Done. Next: start the Kaggle notebook (docs\kaggle-setup.md), then in a NEW terminal run  kaggle-url  and  unc" -ForegroundColor Green
