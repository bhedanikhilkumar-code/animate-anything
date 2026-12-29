#!/usr/bin/env bash
set -euo pipefail

# One-command FULL installer for animate-anything (macOS / Linux / Git Bash).
# By default installs: 6 Skills + Playwright/Chromium/ffmpeg + local animate-anything MCP + Higgsfield MCP.
#
# Usage:
#   curl -fsSL https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.sh | bash
#   curl -fsSL https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.sh | bash -s -- --target all
#   curl -fsSL https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-install.sh | bash -s -- --skills-only

REPO_OWNER="bhedanikhilkumar-code"
REPO_NAME="animate-anything"
BRANCH="${ANIMATE_ANYTHING_BRANCH:-main}"
ARCHIVE_URL="https://github.com/${REPO_OWNER}/${REPO_NAME}/archive/refs/heads/${BRANCH}.tar.gz"

if ! command -v python3 >/dev/null 2>&1; then
  echo "Error: python3 is required. Install Python 3.8+ from https://www.python.org/downloads/ and try again." >&2
  exit 1
fi

if ! command -v curl >/dev/null 2>&1; then
  echo "Error: curl is required to download animate-anything." >&2
  exit 1
fi

if ! command -v tar >/dev/null 2>&1; then
  echo "Error: tar is required to unpack animate-anything." >&2
  exit 1
fi

TMPDIR_PATH="$(mktemp -d)"
cleanup() {
  rm -rf "${TMPDIR_PATH}"
}
trap cleanup EXIT

echo "Downloading ${REPO_OWNER}/${REPO_NAME} (${BRANCH})..."
curl -fsSL "${ARCHIVE_URL}" | tar -xz -C "${TMPDIR_PATH}"

EXTRACTED_DIR="${TMPDIR_PATH}/${REPO_NAME}-${BRANCH}"
if [[ ! -f "${EXTRACTED_DIR}/install.py" ]]; then
  echo "Error: Expected install.py not found in downloaded archive." >&2
  exit 1
fi

# Default to --full unless the caller explicitly picked a mode flag
HAS_MODE=0
for arg in "$@"; do
  case "$arg" in
    --skills-only|--mcp-only|--uninstall|--remove-mcp|--list|--update|--full)
      HAS_MODE=1
      ;;
  esac
done

if [[ "${HAS_MODE}" -eq 0 ]]; then
  python3 "${EXTRACTED_DIR}/install.py" --full "$@"
else
  python3 "${EXTRACTED_DIR}/install.py" "$@"
fi
