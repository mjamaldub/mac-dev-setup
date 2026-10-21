#!/usr/bin/env bash
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
export SUBLIME_PACKAGES="$T/Packages" BACKUP_ROOT="$T/backup"
mkdir -p "$SUBLIME_PACKAGES/User" "$BACKUP_ROOT"
echo old > "$SUBLIME_PACKAGES/User/old.txt"

bash "$REPO/scripts/install.sh"
ls "$BACKUP_ROOT"/sublime-user-backup-*/old.txt >/dev/null
[ "$(readlink "$SUBLIME_PACKAGES/User/Preferences.sublime-settings")" = "$REPO/User/Preferences.sublime-settings" ]
[ "$(readlink "$SUBLIME_PACKAGES/SublimeSetup")" = "$REPO/plugins" ]
a="$(readlink "$SUBLIME_PACKAGES/User/Preferences.sublime-settings") $(readlink "$SUBLIME_PACKAGES/SublimeSetup")"

sleep 1  # backup dir names have 1s resolution
bash "$REPO/scripts/install.sh"
b="$(readlink "$SUBLIME_PACKAGES/User/Preferences.sublime-settings") $(readlink "$SUBLIME_PACKAGES/SublimeSetup")"
[ "$a" = "$b" ]
[ -f "$SUBLIME_PACKAGES/User/old.txt" ]
echo "install test OK"
