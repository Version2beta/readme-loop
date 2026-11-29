#!/usr/bin/env bash
# Install a self-contained copy; never replace an existing skill.
set -euo pipefail
usage='Usage: bash scripts/install.sh --claude|--pi|--codex'
if [ "${1:-}" = --help ] && [ "$#" = 1 ]; then
  echo "$usage"
  echo 'Copies into the selected user skill directory; refuses existing paths.'
  exit 0
fi
if [ "$#" != 1 ]; then
  echo "$usage" >&2
  exit 2
fi
case "$1" in
  --claude) skill_path=.claude/skills; invocation=/readme-loop ;;
  --pi) skill_path=.pi/agent/skills; invocation=/skill:readme-loop ;;
  --codex) skill_path=.agents/skills; invocation='$readme-loop' ;;
  *) echo "$usage" >&2; exit 2 ;;
esac
: "${HOME:?HOME must be set}"
source_dir=$(cd "$(dirname "$0")/.." && pwd)
parent="$HOME/$skill_path"
dest="$parent/readme-loop"

retry_with_backup() {
  printf 'Before retrying, inspect the path and move it, if present, to a backup outside the skills directory.\n'
  printf 'If it is a symbolic link, move the link, not its target. Then rerun: bash scripts/install.sh %s\n' "$1"
}

# Preflight an explicit package: never install the historical model runner.
docs=("$source_dir/SKILL.md" "$source_dir/README.md")
scripts=("$source_dir/scripts/install.sh" "$source_dir/scripts/check.py")
tests=("$source_dir/tests/test_install.py" "$source_dir/tests/test_check.py")
for entry in "${docs[@]}" "${scripts[@]}" "${tests[@]}"; do
  if [ ! -f "$entry" ]; then
    printf 'Missing package file: %s. Use a complete checkout or distribution and retry.\n' "${entry#"$source_dir/"}" >&2
    exit 1
  fi
done
if ! mkdir -p "$parent"; then
  printf 'Check that the parent path is a writable directory: %s\n' "$parent" >&2
  exit 1
fi
if ! mkdir "$dest"; then
  if [ -L "$dest" ] || [ -e "$dest" ]; then
    printf 'An existing path will not be overwritten: %s\n' "$dest" >&2
    retry_with_backup "$1" >&2
  else
    printf 'Check that the parent path is a writable directory: %s\n' "$parent" >&2
  fi
  exit 1
fi
# mkdir above claims a new directory atomically, including against symlinks.
if ! mkdir "$dest/scripts" "$dest/tests" ||
   ! cp "${docs[@]}" "$dest/" ||
   ! cp "${scripts[@]}" "$dest/scripts/" ||
   ! cp "${tests[@]}" "$dest/tests/"; then
  printf 'Copy failed; a partial installation may remain at %s.\n' "$dest" >&2
  printf 'Resolve the copy error first.\n' >&2
  retry_with_backup "$1" >&2
  exit 1
fi
printf 'Installed: %s\nStart a fresh agent session in your project, then use %s.\n' "$dest" "$invocation"
echo 'No model calls, settings changes, or implementation loop were run.'
