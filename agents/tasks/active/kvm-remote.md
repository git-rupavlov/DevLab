# Active assignment: DevLab implementation lead

**Separate active task for this worker** — [DEVLAB-SKY-002 · Skydive verification](skydive.md). Follow its own scope and report on PR #11. The instructions below apply to the UI project.

Assignment ID: DEVLAB-APP-001
Worker: kvm-remote
State: assigned
Authority: repository development, offline validation and controlled UI preview deployment on the designated infrastructure guest, subject to the gates below.

## Current action — first UI preview, 2026-12-08

The maintainer authorizes a pre-merge preview of PR #8 **only at `14de7f8fa14c80187c654b16d07f55b9eb7b8146`** on `kvm-alm00`. For this preview, this pinned PR revision replaces the Phase B requirement that the application revision already be on main. All other Phase B gates apply. Fetch the assignment from main and use a separate clean checkout of this exact SHA on the designated guest. If the PR head changes, report the discrepancy.

1. Verify hostname, clean checkout and full SHA, passing CI, available space, rootless Podman context, and free loopback port 8090. Run `python3 ops/deploy/labctl.py doctor`, `status` and `plan` (same prefix for each). Stop for a resource collision.
2. Run `python3 ops/deploy/labctl.py build`, record the image ID, then run `python3 ops/deploy/labctl.py deploy-ui --confirm --image localhost/devlab-ui:14de7f8fa14c80187c654b16d07f55b9eb7b8146`.
3. Run `python3 ops/deploy/labctl.py verify-ui`. On failure, capture sanitized logs and stop only the newly created UI pod. On success leave the loopback preview available.
4. From an authorized workstation, forward a local port with `ssh -N -L 18090:127.0.0.1:8090 kvm-alm00` using the existing SSH route. Open http://127.0.0.1:18090 and exercise the dashboard and handbook per Phase A. Report browser checks separately from HTTP verification.
5. Post the observed main SHA, deployed SHA, image ID, HTTP/asset and browser results on PR #8 or in the assigning thread. If blocked, record the exact failed gate. PR #8 stays draft pending preview evidence.

## Start here

Read origin/main:AGENTS.md and this assignment after fetching. Record current main SHA. The last reported clean worker checkout and observer are already established; keep that checkout intact. Use a separate worktree for task branches. Do not treat observer notifications as automatic execution or approval.

Current dependency stack:
- PR #5: UI foundation, branch ui/dashboard-mvp, initial head e4712c561be9cca84d0c832039029a6d684844cf.
- PR #6: handbook, branch docs/web-handbook, initial head 369cc8e4ea7cca1d4ebc322659685fe4fc5329c2, based on PR #5.
- Fetch actual current PR heads and compare them before working; do not overwrite another contributor's changes.

## Phase A — take ownership of implementation

1. Read both PRs and their runbooks. Validate the stacked PR #6 in a separate worktree, preserving original branches; use a new integration task branch from the current main and integrate reviewed UI and handbook changes without dropping the new worker assignment. Do not force push.
2. Check Node 22, npm, Python 3, Git, Podman, disk and RAM. Use an isolated build container if host dependencies are missing; report before system-level installs.
3. Generate handbook and run Python tests. Run npm install, review and commit package-lock.json, npm test and npm run build. Make container build use npm ci and copy the lockfile. Check dependency vulnerabilities and fix material findings; do not blindly upgrade.
4. Browser smoke-test navigation, theme, actual time filters, charts, CSV, handbook search and links. Fix failures, including integration and packaging bugs. Report tests not executed as pending.
5. Implement lifecycle tooling according to agents/workflows/application.md and manifests/services.json. Add automated offline tests and CI. Update handbook and operational runbooks with every behavior change.
6. Open a single integration PR against main, referencing #5 and #6; preserve history and ask maintainer to review. Do not merge or close other PRs without explicit maintainer approval. If another PR is merged first, refresh baseline and reconcile.
7. Once integrated, implement the read-only backend in a separate PR according to agents/workflows/backend.md. Continue implementation within the approved scope without requiring a new prompt per code change.

## Phase B — controlled preview deployment

Deployment is assigned only for the UI preview on the existing designated AlmaLinux infrastructure guest (kvm-alm00), not the physical hypervisor. Before deployment confirm guest identity, access, resource readiness, approved revision published to main, successful tests, free loopback TCP 8090, and ownership of named resources. Do not create a replacement VM, change libvirt networks, modify DHCP/ZTP, or expose externally. If any gate fails, stop deployment, report and continue offline implementation where feasible.

Use versioned image and record exact Git SHA plus image ID/digest; preserve any existing UI and require a reviewed upgrade/rollback path before replacing it. The first deployment may create only kvm-ui-pod and kvm-ui-nginx, bind 127.0.0.1:8090, verify HTTP and handbook assets from the guest. Report SSH forwarding instructions, not private addresses in public Git. Stop the new UI pod if verification fails; do not touch unrelated services.

## Phase C — documentation publication

Verify static site output is sanitized. After maintainer merges integration, check Pages workflow run and expected public URL. If Pages source needs administrator configuration, report the exact action rather than bypassing permissions. Public Pages serves handbook only, never live inventory or API.

## Reporting and autonomy

Follow agents/workflows/reporting.md. Report results in the assigned conversation or sanitized PR comment. Maintain task progress through small commits/PRs; no secrets, private addresses or raw logs in Git. Continue independent development and offline tests while a deployment or approval is blocked. Stop on authorization ambiguity, conflicting changes, or destructive operations. The maintainer remains publisher; this assignment does not authorize self-merging, external access, DHCP changes or production actions.
