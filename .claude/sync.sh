#!/bin/bash
# Runs when a Claude chat opens in this folder, and when the owner comes back to an open chat.
# Brings the folder up to date with GitHub.
# It only moves forward: it never overwrites, merges, deletes, commits or pushes anything.
export GIT_TERMINAL_PROMPT=0
export GIT_SSH_COMMAND="ssh -o BatchMode=yes -o ConnectTimeout=5"

mode="${1:-open}"
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0

# On a message, check at most every 10 minutes, and only speak up if something needs attention.
stamp=$(git rev-parse --git-path claude-sync-stamp) || exit 0
if [ "$mode" = "message" ] && [ -n "$(find "$stamp" -mmin -10 2>/dev/null)" ]; then exit 0; fi
touch "$stamp" 2>/dev/null
say() { [ "$mode" = "message" ] || echo "$1"; }
refs() { git for-each-ref --format='%(refname) %(objectname)' refs/remotes/origin; }
before=$(refs)

if ! git fetch --quiet origin 2>/dev/null; then
  echo "Sync: could not reach GitHub, so this folder may be out of date. Tell the user."
  exit 0
fi

sync_folder() {
  local dir="$1" branch up
  branch=$(git -C "$dir" symbolic-ref --quiet --short HEAD) || return 0
  if [ -n "$(git -C "$dir" status --porcelain | grep -v '\.DS_Store$')" ]; then
    echo "Sync: $dir ($branch) has unsaved changes, so it was left alone. Save them on a branch as CLAUDE.md says, and tell the user."
    up=$(git -C "$dir" rev-parse --abbrev-ref '@{u}' 2>/dev/null) &&
      [ "$(git -C "$dir" rev-list --count "HEAD..$up")" != 0 ] &&
      echo "Sync: GitHub also has newer work on $branch. Save the local changes before mixing the two."
    return 0
  fi
  up=$(git -C "$dir" rev-parse --abbrev-ref '@{u}' 2>/dev/null) || { echo "Sync: $branch is not on GitHub yet. Tell the user."; return 0; }
  if git -C "$dir" merge --ff-only --quiet '@{u}' >/dev/null 2>&1; then
    say "Sync: $dir ($branch) has everything from GitHub."
    [ "$(git -C "$dir" rev-list --count "$up..HEAD")" = 0 ] || echo "Sync: $branch has saved work that is not on GitHub yet. Tell the user."
  else
    echo "Sync: $branch could not be updated without mixing two versions, so it was left alone. Tell the user."
  fi
}

here=$(git rev-parse --show-toplevel)
home=$(git worktree list --porcelain | sed -n '1s/^worktree //p')
sync_folder "$here"
[ "$home" = "$here" ] || sync_folder "$home"

# Keep main current even when another branch is open (refused by git if it would lose work).
git fetch --quiet origin main:main 2>/dev/null

# In an open chat, list the other device's branches only when GitHub has something new.
[ "$mode" = "message" ] && [ "$before" = "$(refs)" ] && exit 0
open=$(git for-each-ref --no-merged origin/main --sort=-committerdate --count=5 \
  --format='  %(refname:short) (%(committerdate:relative)): %(subject)' refs/remotes/origin/claude)
[ -z "$open" ] || printf 'Chat branches on GitHub that are not in main:\n%s\n' "$open"
exit 0
