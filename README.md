# DevLab

A practical lab for building, troubleshooting, and documenting infrastructure automation across **Cisco networking and Linux**.

The lab is designed to turn operational work into repeatable, testable, and reviewable workflows. Start safely with a simulated or isolated environment, then promote proven automation deliberately.

## Goals

- Automate common network and Linux operations with Python, Ansible, and vendor APIs.
- Keep inventory, configuration, and documentation under version control without committing secrets.
- Build a reusable troubleshooting method: symptoms, evidence, hypotheses, tests, root cause, fix, and verification.
- Integrate MCP tools where they improve discovery, documentation, and controlled operations.
- Demonstrate production-minded practices: least privilege, change review, backups, idempotency, and rollback.

## Scope

- **Networking:** Cisco IOS XE first; Cisco ACI, FMC/FTD, ISE, and other platforms can be added as lab access permits.
- **Linux:** Ubuntu/Debian and RHEL-family systems; SSH, system services, networking, package management, logging, and hardening.
- **Automation:** Ansible and Python, with Git as the source of truth.
- **MCP:** assistant-facing, explicitly scoped access to repository content and approved lab operations. MCP is an interface layer, not a substitute for authorization or change control.

## Suggested learning path

1. Read [the architecture](docs/architecture.md) and [operating principles](docs/best-practices.md).
2. Record your available lab devices and constraints in [the lab inventory](docs/lab-inventory.md).
3. Follow the [roadmap](docs/roadmap.md) from read-only discovery to controlled changes.
4. Use the [troubleshooting record](docs/troubleshooting-template.md) for each issue.
5. Review [MCP integration guidance](docs/mcp-integrations.md) before connecting tools.

## Repository layout

```text
inventory/             sanitized example inventories; never store credentials
playbooks/             Ansible playbooks and roles
python/                Python automation and shared libraries
configs/               sanitized desired state and examples
docs/                  architecture, runbooks, decisions, troubleshooting
tests/                 offline tests and mock data
```

Directories will be added as the first working workflows are implemented.

## Safety baseline

- Default to read-only discovery.
- Use lab targets until a workflow has tests, review, and a rollback plan.
- Never commit passwords, tokens, private keys, customer configurations, or unredacted command output.
- Require explicit target selection and show intended changes before applying them.
- Keep credentials in an approved secret store or local environment excluded from Git.
- Log actions and results while redacting sensitive data.

## First milestone

Create a sanitized lab inventory, choose one reachable Cisco target and one Linux target (physical, virtual, or emulated), then implement a read-only health snapshot for each. The platform-specific choices are recorded in the lab inventory before any device-changing workflow is added.

## DevLab UI
The [UI preview](ui/README.md) provides the initial read-only dashboard. See [UI architecture](docs/ui-architecture.md). All current UI data is simulated; provisioning and telemetry integration are pending.

## Public engineering handbook
Authoritative public web handbook chapters live in [handbook/](handbook/). Generate locally with python3 tools/build_handbook.py. The UI bundles the same static output; GitHub Actions publishes it to GitHub Pages after configuration and merge. Expected URL: https://git-rupavlov.github.io/DevLab/ (publication not yet verified).
