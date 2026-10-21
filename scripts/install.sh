#!/usr/bin/env bash
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
PKGS="${SUBLIME_PACKAGES:-$HOME/Library/Application Support/Sublime Text/Packages}"
BACKUP_ROOT="${BACKUP_ROOT:-$HOME}"

mkdir -p "$PKGS/User"
cp -R "$PKGS/User" "$BACKUP_ROOT/sublime-user-backup-$(date +%Y%m%d-%H%M%S)"
for f in "$REPO"/User/*; do
  ln -sfn "$f" "$PKGS/User/$(basename "$f")"
done
ln -sfn "$REPO/plugins" "$PKGS/SublimeSetup"
echo "installed from $REPO into $PKGS"
