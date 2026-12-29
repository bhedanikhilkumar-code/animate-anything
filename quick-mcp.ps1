# Ultra-short one-command MCP setup for animate-anything (Windows PowerShell).
# Configures BOTH the local 'animate-anything' MCP server and remote 'higgsfield' MCP server.
#
# Usage:
#   irm https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-mcp.ps1 | iex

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

$TempDir = Join-Path ([System.IO.Path]::GetTempPath()) ("animate-anything-mcp-" + [guid]::NewGuid().ToString("N"))
$ZipPath = Join-Path $TempDir "repo.zip"

try {
    New-Item -ItemType Directory -Path $TempDir | Out-Null
    Write-Host "Downloading $RepoOwner/$RepoName ($Branch)..."
    Invoke-WebRequest -Uri $ArchiveUrl -OutFile $ZipPath -UseBasicParsing
    Expand-Archive -Path $ZipPath -DestinationPath $TempDir -Force

    $Installer = Join-Path (Join-Path $TempDir "$RepoName-$Branch") "install.py"
    & $PythonCmd $Installer --mcp-only --setup-mcp @args
} finally {
    if (Test-Path $TempDir) {
        Remove-Item -Recurse -Force $TempDir
    }
}
