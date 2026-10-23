#!/usr/bin/env bash
# Run the SublimeSetup in-editor tests (UnitTesting package) in the running Sublime; exit 0 on OK.
set -euo pipefail
OUT="${TMPDIR:-/tmp}/sublime-setup-tests.txt"
SUBL="/Applications/Sublime Text.app/Contents/SharedSupport/bin/subl"
rm -f "$OUT"
"$SUBL" --command "unit_testing {\"package\": \"SublimeSetup\", \"output\": \"$OUT\", \"capture_console\": true, \"reload_package_on_testing\": false}"
for _ in $(seq 1 120); do
  grep -q '^UnitTesting: Done\.$' "$OUT" 2>/dev/null && break
  sleep 1
done
cat "$OUT"
grep -q '^OK' "$OUT"
