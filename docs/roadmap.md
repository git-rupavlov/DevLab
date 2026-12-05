# Implementation roadmap

## Milestone 0 — Define the lab

- Record target platforms, software versions, access methods, and safety boundaries.
- Choose execution host and dependency management.
- Confirm repository hygiene and secret handling.

**Done when:** one Cisco lab target and one Linux target are identified, or their absence is explicitly recorded.

## Milestone 1 — Read-only baseline

- Add sanitized Ansible inventory and group variables.
- Implement Linux facts/service/disk snapshot.
- Implement Cisco facts and interface/health snapshot using the supported transport.
- Add offline fixtures or mocks and a concise operator guide.

**Done when:** commands are repeatable, target-limited, and produce redacted evidence.

## Milestone 2 — Testing and CI

- Add linting, formatting, syntax checks, and offline unit tests.
- Pin dependencies and document a reproducible setup.
- Add CI checks that do not require device credentials.

## Milestone 3 — Low-risk changes

- Choose a reversible lab change (for example, a description or a managed Linux file).
- Add pre-checks, diff/check mode, explicit target confirmation, backup, rollback, and post-checks.
- Record a full troubleshooting/change case.

## Milestone 4 — MCP integrations

- Begin with repository/documentation read access.
- Add a dedicated lab-only invocation path with narrow tools and auditable actions.
- Exercise failure handling and permission boundaries before any write-capable integration.

## Milestone 5 — Expand platforms

- Add Cisco ACI, FMC/FTD, ISE, and additional Linux families as access and versions are confirmed.
- Keep platform-specific workflows separate and version-tested.
- Publish reusable runbooks and sanitized examples.
