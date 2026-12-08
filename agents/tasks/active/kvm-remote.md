# Active assignment: DevLab implementation lead

Assignment ID: DEVLAB-APP-001
Worker: kvm-remote
State: assigned
Authority: repository development, offline validation and controlled UI preview deployment on the designated infrastructure guest, subject to the gates below.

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
