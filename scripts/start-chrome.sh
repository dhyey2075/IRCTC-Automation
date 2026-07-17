#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PROFILE_DIR="${IRCTC_PROFILE_DIR:-$ROOT_DIR/.browser-profile}"
CDP_PORT="${IRCTC_CDP_PORT:-9222}"

mkdir -p "$PROFILE_DIR"

CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
if [[ ! -x "$CHROME" ]]; then
  echo "Google Chrome not found at: $CHROME"
  exit 1
fi

echo "Starting Chrome with remote debugging on port $CDP_PORT"
echo "Profile: $PROFILE_DIR"
echo "Leave this Chrome window open, log in to IRCTC, then run: python main.py"

exec "$CHROME" \
  --remote-debugging-port="$CDP_PORT" \
  --user-data-dir="$PROFILE_DIR" \
  "https://www.irctc.co.in/eticket/train-search"
