# DEVLAB-SKY-002 — Verify live Skydive topology

Assigned to `kvm-remote` for one foreground evaluation on `x99-kvm-srv01`. This assignment takes effect on publication to main. It is separate from DEVLAB-APP-001. The main observer only records revisions. A worker session must pick up this task explicitly.

## Revision and scope

Use [PR #11](https://github.com/git-rupavlov/DevLab/pull/11) at `08c78fe87d0fa0dc3972f5ab4d276ec793a40e10` only. Follow the [pinned runbook](https://github.com/git-rupavlov/DevLab/blob/08c78fe87d0fa0dc3972f5ab4d276ec793a40e10/infrastructure/skydive/README.md). Preserve all other checkouts and services. Check PR #11 for an existing report for this revision before starting. Avoid duplicate sessions.

Verify the repository origin and fetch main. Record the published SHA and confirm this assignment is present and unchanged. Verify the hostname and the PR head. Use a separate, clean, detached worktree. From the existing DevLab checkout run the following in one shell, stopping on failure.

```bash
(
  set -eu
  test "$(hostname -s)" = x99-kvm-srv01
  git fetch origin main
  git rev-parse origin/main
  git show origin/main:agents/tasks/active/skydive.md
  git fetch origin refs/pull/11/head
  pin=08c78fe87d0fa0dc3972f5ab4d276ec793a40e10
  test "$(git rev-parse FETCH_HEAD)" = "$pin"
  workdir=$(mktemp -d)
  git worktree add --detach "$workdir/checkout" "$pin"
  cd "$workdir/checkout"
  test "$(git rev-parse HEAD)" = "$pin"
  test -z "$(git status --porcelain)"
  cd infrastructure/skydive
  python3 -m unittest -v
  python3 run.py --check
)
```

## Live verification

Proceed only on the designated trusted single-user lab host with a regular account, an accessible read-only libvirt socket and free runbook ports. Use the worktree path printed by Git or locate it with `git worktree list`. In its `infrastructure/skydive` directory run `python3 run.py --smoke` and, on success, `python3 run.py --live` in a private interactive terminal. The launcher can cache the pinned binary and create temporary runtime files. Embedded etcd is accessible locally without authentication.

Keep listeners on loopback. Do not change permissions, VM state, firewall, network attachments or service configuration. No capture, injection, autostart, public exposure or merge. If blocked, report the failed step without changing the host to make it pass.

Compare the live graph with the runbook checks. Press Enter to repeat after convergence. Expect ten routers and forty verified paths. Record partial coverage honestly. Leave a successful foreground session available to the operator while attended. Stop with Ctrl+C at the end of the session. Report whether it is still running. The operator reads the temporary password only in the private terminal.

## Feedback required

Post one sanitized result on [PR #11](https://github.com/git-rupavlov/DevLab/pull/11) including blocked or partial outcomes. Include DEVLAB-SKY-002, worker ID, UTC time, main SHA, inspected SHA, preflight, tests, smoke, live status, router and path counts, mismatch categories, browser verification or pending, loopback port and next action. If GitHub commenting is unavailable, return the report in the assigning thread. Never post credentials, screenshots, raw logs, addresses, XML or private paths.
