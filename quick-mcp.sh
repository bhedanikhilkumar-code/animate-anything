#!/usr/bin/env bash
set -euo pipefail

# Ultra-short one-command MCP setup for animate-anything (macOS / Linux / Git Bash).
# Configures BOTH the local 'animate-anything' MCP server and remote 'higgsfield' MCP server.
#
# Usage:
#   curl -fsSL https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-mcp.sh | bash
#   curl -fsSL https://raw.githubusercontent.com/bhedanikhilkumar-code/animate-anything/main/quick-mcp.sh | bash -s -- --target all

REPO_OWNER="bhedanikhilkumar-code"
REPO_NAME="animate-anything"
BRANCH="${ANIMATE_ANYTHING_BRANCH:-main}"
ARCHIVE_URL="https://github.com/${REPO_OWNER}/${REPO_NAME}/archive/refs/heads/${BRANCH}.tar.gz"

if ! command -v python3 >/dev/null 2>&1; then
  echo "Error: python3 is required. Install Python 3.8+ from https://www.python.org/downloads/ and try again." >&2
  exit 1
fi

TMPDIR_PATH="$(mktemp -d)"
trap 'rm -rf "${TMPDIR_PATH}"' EXIT

echo "Downloading ${REPO_OWNER}/${REPO_NAME} (${BRANCH})..."
curl -fsSL "${ARCHIVE_URL}" | tar -xz -C "${TMPDIR_PATH}"

EXTRACTED_DIR="${TMPDIR_PATH}/${REPO_NAME}-${BRANCH}"
python3 "${EXTRACTED_DIR}/install.py" --mcp-only --setup-mcp "$@"
