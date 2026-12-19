# Codex worker synchronization

Use https://github.com/git-rupavlov/DevLab.git and branch main. Reuse the assigned clone. If none exists, clone into a new directory with `git clone --branch main https://github.com/git-rupavlov/DevLab.git DevLab` and enter it. Never repoint another repository.

## Check in

Run from the repository root at session start, resume, before new work, after observing a new revision and before handoff. This example is for kvm-remote. Other workers read their own assignment from the registry.

```bash
(
  set -eu
  case "$(git remote get-url origin)" in
    https://github.com/git-rupavlov/DevLab|https://github.com/git-rupavlov/DevLab.git|git@github.com:git-rupavlov/DevLab.git) ;;
    *) echo 'Unexpected origin. Stop.' >&2; exit 1 ;;
  esac
  git fetch origin refs/heads/main:refs/remotes/origin/main
  published=$(git rev-parse refs/remotes/origin/main)
  echo "published=$published checkout=$(git rev-parse HEAD)"
  git show "$published:AGENTS.md"
  git show "$published:agents/registry.json"
  git show "$published:agents/tasks/active/kvm-remote.md"
  git show "$published:agents/tasks/active/skydive.md"
  git status --short --branch
  if test "$(git branch --show-current)" = main && test -z "$(git status --porcelain)"; then
    git merge-base --is-ancestor HEAD "$published" || { echo 'Local main ahead or diverged. Stop.' >&2; exit 1; }
    git merge --ff-only "$published"
  fi
)
```

On failure, report the failed step and stale SHA. Preserve changes, task branches and detached worktrees. Never reset, stash, rebase or force-push to synchronize. Start new work from the fetched SHA in a separate worktree. Check explicit PR pins independently. Inspect instructions for your own scope before acting.

## Regular checks

Check the existing user timer with the commands below. If absent, use the observer installation in the root AGENTS.md from a reviewed main checkout.

```bash
systemctl --user is-active devlab-main.timer
systemctl --user list-timers --all devlab-main.timer
journalctl --user -u devlab-main.service -n 10 --no-pager
```

The timer polls GitHub about every two minutes while the user manager runs. It records new main SHAs only. It cannot wake Codex, fetch into your checkout or authorize execution. During active sessions check the observer at safe task boundaries and repeat check-in on changes. Finish pinned jobs at their assigned revision. Report observed main and actual task SHA separately.
