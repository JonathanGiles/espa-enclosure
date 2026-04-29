#!/bin/sh
# Launch the 3D assembly viewer in the default browser.
# Starts a local HTTP server (required for loading STL files).

PORT=8765
DIR="$(cd "$(dirname "$0")" && pwd)"
URL="http://localhost:$PORT/viewer.html"

echo "Serving at $URL"
echo "Press Ctrl+C to stop."

# Open browser (works on macOS and Linux)
if command -v open >/dev/null 2>&1; then
  open "$URL"
elif command -v xdg-open >/dev/null 2>&1; then
  xdg-open "$URL"
fi

cd "$DIR" && python3 -m http.server "$PORT"
