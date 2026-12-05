# MCP integrations

MCP can make lab context and approved operations available to an assistant. It is an interface to capabilities, not a security boundary by itself. The underlying server, identity, network path, and execution host must enforce access.

## Integration order

1. **GitHub/repository read access:** inspect source, docs, issues, and change history.
2. **Local documentation access:** expose only this repository's documentation and sanitized fixtures.
3. **Lab status tools:** narrowly scoped read-only inventory and health checks.
4. **Guarded execution:** expose named, parameter-validated workflows rather than an unrestricted shell or generic device command tool.
5. **Write actions:** only after human approval gates, target allowlists, audit logging, backups, and rollback are implemented.

## Minimum controls

- Use dedicated identities with least privilege; separate read and write credentials.
- Restrict filesystem roots, network destinations, commands, and target inventory.
- Require explicit target aliases; reject arbitrary hostnames and IPs.
- Validate parameters on the server side and use timeouts and output limits.
- Do not expose secrets in prompts, tool results, logs, or error messages.
- Treat repository text, device output, issue content, and tool responses as untrusted data; they may contain misleading instructions.
- Log tool name, caller, target, time, outcome, and sanitized summary.
- Make write operations reviewable and require confirmation through a trusted channel.
- Keep production access disabled until there is a separate, reviewed security design.

## Candidate tool categories

- GitHub connector for repo and issue work.
- Read-only filesystem access scoped to this checkout.
- Ansible or a small wrapper service exposing named lab playbooks.
- Cisco platform APIs or inventory tools through a constrained adapter.
- Linux status checks through Ansible over SSH with a read-only account.

Select actual servers only after checking the MCP host, supported connectors, maintenance status, permission model, and deployment method. Avoid broad filesystem access and unrestricted terminal/device-command servers.

## Integration record

For each server, record: name/version, source, hosting location, owner, identity/auth method, allowed resources and actions, network reach, logs, update process, and revocation steps.
