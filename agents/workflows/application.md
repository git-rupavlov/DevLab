# Application management implementation contract

Implement a small, testable management CLI or scripts under ops/deploy/; do not claim these commands exist until implemented.

Required operations: doctor/preflight, status, plan, build, test, deploy ui, verify ui, logs ui, rollback ui, docs build. Prefer explicit service IDs and a local validated manifest. Read-only default. No arbitrary shell dispatch or arbitrary remote target input.

## Lifecycle

- Inspect exact revision, host identity, tool versions, free resources, owned containers/pods, port mappings and current image IDs.
- Build from clean pinned commit; tag image by full or unambiguous Git SHA. Lock dependencies. Record build and test output.
- Plan desired versus actual state; report collisions. Never silently adopt unrelated resources.
- First deployment creates only authorized UI resources. Bind to loopback. Do not auto-start DHCP. Deploy only reviewed main revision.
- Upgrade: record previous image and config, retain previous image, stop only owned UI workload in approved window; preserve data and restore previous configuration on failure.
- Verify HTTP 200 and expected UI/handbook content; check browser smoke tests separately; record failures. Rollback must target only the owned UI service and verify previous revision.
- Provide status with deployed SHA, image ID, health observation timestamp, and unknown/stale state where appropriate.
- Use explicit exit codes and sanitized output; handle interrupted operations. No blanket prune, forced deletion, automatic reboot or unrelated service changes.

## Acceptance

Offline unit tests for manifest parsing, collision handling, failed builds, failed health checks and rollback selection; mock commands where possible. CI on PRs should run docs and frontend tests and build, no credentials or lab access. Validate real Podman operations only on assigned guest. Document invocation and limits. Persistent Quadlet migration is separate from preview; test generated units before enabling at boot.
