# DEVLAB-SKY-003 — Read saved C8000V attachments

Assigned to `kvm-remote` on `x99-kvm-srv01` upon publication to main. The [SKY-002 report](https://github.com/git-rupavlov/DevLab/pull/11#issuecomment-7868604256) is PARTIAL. The viewer was stopped. Do not repeat that session.

Follow [worker sync](../../../ops/workers/sync.md). Check [PR #13](https://github.com/git-rupavlov/DevLab/pull/13) for an existing SKY-003 report at this pin before running. Execute once as the regular worker account in a separate clean checkout. Stop on any failed gate.

```bash
(
  set -eu
  test "$(hostname -s)" = x99-kvm-srv01
  test "$(id -u)" != 0
  pin=1f023312f7ce93b28f0fed5189d0196a9cd56832
  git fetch origin refs/pull/13/head
  test "$(git rev-parse FETCH_HEAD)" = "$pin"
  workdir=$(mktemp -d)
  git worktree add --detach "$workdir/checkout" "$pin"
  cd "$workdir/checkout"
  test "$(git rev-parse HEAD)" = "$pin"
  test -z "$(git status --porcelain)"
  cd infrastructure/skydive
  cat README.md
  python3 -m unittest -v
  python3 run.py --inventory
)
```

Return one sanitized report on PR #13 or in the assigning thread. Include SKY-003, worker ID, UTC time, observed main SHA, inspected pin, test result and aggregate inventory JSON or the failed gate. Keep XML, alternate network names, credentials and host details local. This check covers saved attachments only. Keep live verification pending. No viewer startup, package installation, VM state, permissions, service or network changes.
