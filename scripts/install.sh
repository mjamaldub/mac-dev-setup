#!/usr/bin/env bash
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
PKGS="${SUBLIME_PACKAGES:-$HOME/Library/Application Support/Sublime Text/Packages}"
BACKUP_ROOT="${BACKUP_ROOT:-$HOME}"
NEO_CRM_DIR="${NEO_CRM_DIR:-$HOME/project/neo-crm}"

mkdir -p "$PKGS/User"
cp -R "$PKGS/User" "$BACKUP_ROOT/sublime-user-backup-$(date +%Y%m%d-%H%M%S)"
for f in "$REPO"/User/*; do
  ln -sfn "$f" "$PKGS/User/$(basename "$f")"
done
ln -sfn "$REPO/plugins" "$PKGS/SublimeSetup"
PROJ="$NEO_CRM_DIR/neo-crm.sublime-project"
if [ -e "$PROJ" ] && [ ! -L "$PROJ" ]; then
  echo "skip: $PROJ is a regular file"
elif [ -d "$NEO_CRM_DIR" ]; then
  ln -sfn "$REPO/projects/neo-crm.sublime-project" "$PROJ"
else
  echo "skip: $NEO_CRM_DIR not found"
fi
echo "installed from $REPO into $PKGS"
