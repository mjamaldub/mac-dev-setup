#!/usr/bin/env bash
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
export SUBLIME_PACKAGES="$T/Packages" BACKUP_ROOT="$T/backup" NEO_CRM_DIR="$T/neo-crm"
mkdir -p "$NEO_CRM_DIR"  "$SUBLIME_PACKAGES/User" "$BACKUP_ROOT"
echo old > "$SUBLIME_PACKAGES/User/old.txt"

bash "$REPO/scripts/install.sh"
ls "$BACKUP_ROOT"/sublime-user-backup-*/old.txt >/dev/null
[ "$(readlink "$SUBLIME_PACKAGES/User/Preferences.sublime-settings")" = "$REPO/User/Preferences.sublime-settings" ]
[ "$(readlink "$SUBLIME_PACKAGES/SublimeSetup")" = "$REPO/plugins" ]
[ "$(readlink "$NEO_CRM_DIR/neo-crm.sublime-project")" = "$REPO/projects/neo-crm.sublime-project" ]
a="$(readlink "$SUBLIME_PACKAGES/User/Preferences.sublime-settings") $(readlink "$SUBLIME_PACKAGES/SublimeSetup")"

sleep 1  # backup dir names have 1s resolution
bash "$REPO/scripts/install.sh"
b="$(readlink "$SUBLIME_PACKAGES/User/Preferences.sublime-settings") $(readlink "$SUBLIME_PACKAGES/SublimeSetup")"
[ "$a" = "$b" ]
[ -f "$SUBLIME_PACKAGES/User/old.txt" ]
rm "$NEO_CRM_DIR/neo-crm.sublime-project"; echo mine > "$NEO_CRM_DIR/neo-crm.sublime-project"
bash "$REPO/scripts/install.sh" | grep -q "regular file"
[ "$(cat "$NEO_CRM_DIR/neo-crm.sublime-project")" = mine ]
echo "install test OK"
