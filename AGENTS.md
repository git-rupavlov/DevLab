# DevLab worker instructions

Read this file on checkout. Work from the branch or commit named in your assignment. For a PR, record its head SHA before starting so another worker can reproduce your result.

## Publishing and consuming changes to main

DevLab uses a VTP-style distribution model implemented with Git. The domain is the git-rupavlov/DevLab repository. The maintainer acts as the publisher and merges reviewed worker PRs into main. Workers act as clients of the published baseline and can propose the next change on task branches. The published revision is the full commit SHA of origin/main. Determine revision order using Git ancestry.

At task start and before handoff or promotion:

1. Verify origin points to the assigned DevLab repository, then run `git fetch origin`. If fetch fails, report the last known revision as stale.
2. Read current coordination instructions with `git show origin/main:AGENTS.md` and record `git rev-parse origin/main`. For an assigned PR or pinned deployment, separately record `git rev-parse HEAD` for the revision actually inspected or deployed.
3. For new work, branch from the fetched baseline with `git switch -c <task-branch> origin/main` in a clean checkout. For an existing shared task branch, coordinate with its owner and merge the fetched baseline when integration is needed. Preserve local changes and other workers' commits.
4. To update a clean local main, switch to main and run `git merge --ff-only origin/main`. If histories diverge, stop and report both SHAs. Never force-push main or discard local work to synchronize it.
5. Submit changes through a PR. Before merging, the publisher checks the current main and PR head, resolves conflicts and reviews the combined change. After merge, workers pick up the published SHA on their next fetch. Keep running lab jobs pinned through completion. Deployment is a separate assignment.

Include the observed main SHA and actual task SHA in the handoff so the maintainer can identify stale workers. Synchronization is pull-based at these checkpoints.

## Worker notification setup

On each Ubuntu worker, install the observer from the reviewed checkout as the worker user:

```bash
install -Dm755 ops/workers/watch-main.sh ~/.local/bin/devlab-watch-main
mkdir -p ~/.config/systemd/user
install -m644 ops/workers/devlab-main.{service,timer} ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now devlab-main.timer
journalctl --user -u devlab-main.service
```

The user systemd manager must be running for polling to operate. Every two minutes the observer checks the published SHA and logs changes in the journal. Intermediate commits between polls can be inspected with Git. The checkout and active jobs stay pinned until their normal synchronization checkpoint.

A repository administrator can apply `ops/github/main-ruleset.json` in GitHub Settings → Rules → Rulesets using Import, or create it once with `gh api --method POST repos/git-rupavlov/DevLab/rulesets --input ops/github/main-ruleset.json`. Check for an existing rule of the same name before creating it. The rule requires a PR, permits a solo maintainer to merge, and blocks force pushes and deletion of main.

## Current KVM baseline

The Ubuntu/KVM and Ansible implementation is tracked in [PR #1](https://github.com/git-rupavlov/DevLab/pull/1). Open the PR to see its current state and revision. The [first lab runbook at the initial Cisco baseline](https://github.com/git-rupavlov/DevLab/blob/9b46bb8394c4bece6b26bae3b72d0f2f07d51955/docs/first-lab.md) is a stable reference. Follow the copy of `docs/first-lab.md` in the revision you are reviewing or deploying.

### Active assignment for vs-core

On the Ubuntu KVM host, perform the read-only readiness inspection for PR #1. Record both the fetched main SHA and the inspected PR head. Compare available RAM, disk space, KVM access, required tools, cloud image, active libvirt network and guest name availability with the runbook. Report a sanitized **ready**, **blocked**, or **pending** result in the assigning thread. If both guest names are already present, report their status before proposing any action.

After a ready result, proceed with the assigned first lab deployment on the designated lab host: provision the two new guests per the runbook, run the Linux snapshot, and compare kernel and root filesystem observations with the target. Preserve existing guests and report collisions or partial builds. Install the main observer from the reviewed main revision on the worker, record its first journal entry, then report any later SHA transition when observed. Keep Cisco validation pending until a target is designated.

## vs-core kvm-remote worker

1. **Repository inspection.** Record the branch and `git rev-parse HEAD`. Read the runbook, provisioning script, inventory example and playbook together. An assignment to “look into the repo” calls for an inspection report. VM creation, package installation and lab runs are separate tasks.
2. **Host readiness, when assigned.** On the Ubuntu hypervisor, inspect available memory and image storage, the KVM device, installed virtualization tools, the active libvirt management network, and existing domain or disk names. Compare them with the runbook. Report a missing prerequisite and its impact.
3. **Deployment, when assigned.** Use the named lab guests and the verified cloud image specified in the runbook. Preserve existing domains and disks. If provisioning stops midway, inspect the domain and disk before retrying. Keep real inventory and keys on the controller.
4. **Linux validation, when assigned.** Run the health play against the explicit target alias. Record the recap and compare kernel and root filesystem observations with the target console. A pass requires the intended host to execute tasks with failed=0, unreachable=0 and changed=0. A skipped or unmatched host is pending.
5. **Cisco validation, when assigned.** Use the designated IOS XE lab alias and read-only account. Compare one interface's administrative and line protocol state with the device console. If no target is available, mark Cisco pending independently of Linux.

## Workers changing code or documentation

Read the relevant playbook and runbook before editing. Work on the assigned branch and preserve other workers' changes. Refresh the branch head before pushing. If a change affects a command, dependency or expected result, update its runbook in the same change. Use lab aliases and sanitized examples in Git.

## Handoff

Return the following in the assigning thread or requested report location:

- Task, branch, exact commit and execution environment.
- Actions actually performed and the target alias, if applicable.
- Result for each step: **passed**, **failed**, or **pending**. Include a short observation or sanitized recap for each executed check.
- For a blocker, give the failing step, its impact and the next concrete action.

Keep credentials, private addresses and raw configurations out of public reports. Distinguish a source review from an observed result on the hypervisor or a guest.

## DHCP and ZTP service workers
Read [provisioning architecture](docs/provisioning/architecture.md), both service runbooks and the IOS XE test before changing these services. DHCP and ZTP are independent pods. Deployment requires an explicit lab-host assignment and verified scope ownership, interface, port availability and absence of competing DHCP. Keep actual addresses and captures local; use documentation addresses in Git. Preserve existing pods, leases and configuration. Do not auto-start DHCP during checkout or worker synchronization. Report DHCP, HTTP transfer, Python execution and persistence as independent results. The C8000V HTTP bootstrap failure remains open; do not claim end-to-end success.

## Active application implementation handoff
The designated kvm-remote worker is assigned the application implementation lead role. Read [agent registry](agents/registry.json) and [active assignment](agents/tasks/active/kvm-remote.md) at the published main revision before starting new work. Follow its implementation phases, authorization gates and reporting contract. This supersedes the older application-readiness-only scope for this task; existing KVM safety rules remain in force. The Git observer does not execute assignments. Continue offline implementation and testing while approval or deployment is blocked. The maintainer remains responsible for publishing reviewed changes.

## UI workers
Read [UI architecture](docs/ui-architecture.md) and [UI runbook](ui/README.md). Run npm install, npm test and npm run build on the assigned worker; report actual results and commit the reviewed lockfile through a PR. Verify the browser views, device/range filters, chart zoom and CSV. Demo data must remain labeled; no live claims or device changes. Deployment to kvm-ui-pod is a separate assignment. Preserve all existing pods and services.

## Documentation workers
Maintain the public Markdown chapters under handbook/ as the shared web documentation source; never hand-edit generated HTML. Update the relevant chapter and engineering runbook in the same PR as a behavior change. Run the Python generator and unittest suite, inspect search and navigation, and verify UI embedding. Use sanitized examples and explicit implemented/observed/planned status. GitHub Pages publishes static documentation only; never include private inventory or live API endpoints. Confirm Pages deployment separately from merge.
