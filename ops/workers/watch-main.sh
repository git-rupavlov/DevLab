#!/usr/bin/env bash
# Run as the worker user from any directory. Emits one event per newly observed tip.
set -eu
url=https://github.com/git-rupavlov/DevLab.git
state_dir=${XDG_STATE_HOME:-"$HOME/.local/state"}/devlab
umask 077
mkdir -p "$state_dir"
exec 9>"$state_dir/watch.lock"
flock -n 9 || exit 0
tip=$(GIT_TERMINAL_PROMPT=0 timeout 45 git ls-remote --exit-code "$url" refs/heads/main)
sha=${tip%%[[:space:]]*}
[[ $sha =~ ^[0-9a-f]{40}$ ]]
state="$state_dir/main.sha"
previous=unobserved
if [[ -f $state ]]; then read -r previous < "$state"; fi
if [[ $previous != "$sha" ]]; then
  printf 'DevLab main previous=%s current=%s\n' "$previous" "$sha"
  printf '%s\n' "$sha" > "$state.tmp"
  mv "$state.tmp" "$state"
fi
