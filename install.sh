#!/usr/bin/env bash
# Install the starter into ONE project's .claude folder. Never touches your global ~/.claude.
#
#   ./install.sh /path/to/project            # dry run: lists what it would copy
#   ./install.sh /path/to/project --apply    # copies files that do not exist yet
#
# It never overwrites a file. Prompts stay ON. To turn them off later, on top of the safety hooks:
#   python3 scripts/enable_no_prompts.py --project /path/to/project --apply
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
project="${1:-}"
apply="${2:-}"
if [ -z "$project" ] || [ ! -d "$project" ]; then
  echo "usage: ./install.sh /path/to/project [--apply]" >&2
  exit 2
fi
project="$(cd "$project" && pwd)"
case "$project" in
  "$HOME" | "$HOME/.claude" | "$HOME/.claude/"*)
    echo "refused: install into a project folder, not your home or global config" >&2
    exit 2
    ;;
esac

target="$project/.claude"
copied=0
skipped=0
copy() { # $1 source file, $2 destination file
  if [ -e "$2" ]; then
    echo "keep   $2 (exists, not overwritten)"
    skipped=$((skipped + 1))
  else
    echo "add    $2"
    copied=$((copied + 1))
    if [ "$apply" = "--apply" ]; then
      mkdir -p "$(dirname "$2")"
      cp "$1" "$2"
    fi
  fi
}

for f in "$here"/starter/hooks/*.py; do copy "$f" "$target/hooks/$(basename "$f")"; done
for f in "$here"/starter/references/*.md; do copy "$f" "$target/references/$(basename "$f")"; done
copy "$here/starter/settings.json" "$target/settings.json"
copy "$here/starter/CLAUDE.md" "$project/CLAUDE.md"

if [ "$apply" = "--apply" ]; then
  echo "done: $copied added, $skipped kept. Prompts are still on."
  echo "check the floor: python3 -m unittest discover -s \"$here/tests\""
else
  echo "dry run: $copied would be added, $skipped kept. Add --apply to copy."
fi
if [ "$skipped" -gt 0 ]; then
  echo "note: existing files were kept. enable_no_prompts.py adds any missing hook entries to your settings."
fi
