# One-command FULL installer for animate-anything (Windows PowerShell).
# By default installs: 6 Skills + Playwright/Chromium/ffmpeg + local animate-anything MCP + Higgsfield MCP.
#
# Usage:
#   irm https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.ps1 | iex
# With options:
#   & ([scriptblock]::Create((irm https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.ps1))) --target all

$ErrorActionPreference = "Stop"

$RepoOwner = "bhedanikhilkumar-code"
$RepoName = "animate-anything"
$Branch = if ($env:ANIMATE_ANYTHING_BRANCH) { $env:ANIMATE_ANYTHING_BRANCH } else { "main" }
$ArchiveUrl = "https://github.com/$RepoOwner/$RepoName/archive/refs/heads/$Branch.zip"

$PythonCmd = $null
if (Get-Command py -ErrorAction SilentlyContinue) {
    $PythonCmd = "py"
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    $PythonCmd = "python"
} elseif (Get-Command python3 -ErrorAction SilentlyContinue) {
    $PythonCmd = "python3"
}

if (-not $PythonCmd) {
    Write-Error "Python 3 is required. Install Python 3.8+ from https://www.python.org/downloads/ and try again."
    exit 1
}

$TempDir = Join-Path ([System.IO.Path]::GetTempPath()) ("animate-anything-" + [guid]::NewGuid().ToString("N"))
$ZipPath = Join-Path $TempDir "repo.zip"

try {
    New-Item -ItemType Directory -Path $TempDir | Out-Null
    Write-Host "Downloading $RepoOwner/$RepoName ($Branch)..."
    Invoke-WebRequest -Uri $ArchiveUrl -OutFile $ZipPath -UseBasicParsing
    Expand-Archive -Path $ZipPath -DestinationPath $TempDir -Force

    $ExtractedDir = Join-Path $TempDir "$RepoName-$Branch"
    $Installer = Join-Path $ExtractedDir "install.py"
    if (-not (Test-Path $Installer)) {
        throw "Expected install.py not found in downloaded archive."
    }

    $ModeFlags = @("--skills-only", "--mcp-only", "--uninstall", "--remove-mcp", "--list", "--update", "--full")
    $HasMode = $false
    foreach ($a in $args) {
        if ($ModeFlags -contains $a) {
            $HasMode = $true
            break
        }
    }

    if ($HasMode) {
        & $PythonCmd $Installer @args
    } else {
        & $PythonCmd $Installer --full @args
    }
} finally {
    if (Test-Path $TempDir) {
        Remove-Item -Recurse -Force $TempDir
    }
}
