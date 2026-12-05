# Lab architecture

## Design

Keep the control plane separate from the managed systems:

- **Source of truth:** Git repository for sanitized inventory, playbooks, scripts, tests, and runbooks.
- **Execution host:** Linux VM or workstation with pinned Python and Ansible dependencies.
- **Targets:** isolated Cisco and Linux lab systems; use emulation or mocks when hardware is unavailable.
- **Secrets:** supplied at runtime through an approved secret manager or local environment excluded from Git.
- **Assistant/MCP layer:** optional tool interface for reading documentation, searching the repository, and invoking narrowly scoped lab actions.

```text
Operator → Git review → Automation runner → Lab targets
     ↘ Assistant/MCP → approved read tools and guarded workflows
```

The assistant must not hold or infer unrestricted production access. The runner enforces the actual credentials, target allowlist, and privilege boundaries.

## Initial workflow

1. Select an explicit inventory group and confirm it is a lab target.
2. Run read-only checks and save sanitized output.
3. Review proposed changes and their diff.
4. Apply only after a human approves the change and a rollback path is ready.
5. Verify behavior independently and record evidence.

## Platform strategy

- Start with IOS XE using Ansible network collections or Python libraries appropriate to the device/API.
- Start Linux management with Ansible over SSH.
- Prefer structured APIs and idempotent modules when supported; use CLI parsing only when necessary.
- Keep vendor-specific logic behind small roles/modules and shared data models.
- Add ACI, FMC/FTD, ISE, and other Cisco platforms only after documenting versions, access, licensing, and a safe test target.

## Decisions to record

Use short decision records in `docs/decisions/` for choices that affect the design: execution environment, inventory format, secrets, transport, MCP server, and change approval.
