# Operating and automation practices

## Safety and change control

- Use least-privilege accounts and separate read-only from change-capable credentials.
- Allowlist lab hosts and device groups; fail closed if the target is missing or ambiguous.
- Make read-only the default. Change workflows must show the target, planned diff, impact, and rollback steps.
- Back up relevant state before a change and check that the backup is usable.
- Use staged changes, maintenance windows, peer review, and explicit verification for shared or production systems.
- Never let an assistant or MCP tool bypass the same approval gates as a human operator.

## Reliable automation

- Prefer idempotent desired-state tasks; repeated runs should converge without unintended side effects.
- Validate inputs, platform/version assumptions, and preconditions before touching a target.
- Separate discovery, planning, application, and post-change verification.
- Set timeouts, bounded retries, and clear failure messages. Avoid blind retries on non-idempotent operations.
- Support check/dry-run mode where the platform allows it.
- Pin dependencies and record tested versions. Upgrade deliberately.
- Test parsing and logic offline with fixtures or mocks before connecting to equipment.

## Secrets and data handling

- Never commit secrets, private keys, session cookies, or raw credentials.
- Keep customer and production data out of public examples. Sanitize hostnames, addresses, usernames, serial numbers, and configuration fragments.
- Redact secrets from logs and exceptions. Limit log retention and access.
- Do not use shared admin accounts when individual or automation identities are available.

## Network automation

- Prefer APIs, NETCONF/RESTCONF, or supported automation modules over fragile screen scraping and unstructured CLI parsing.
- Capture pre-change state and compare intended versus observed state.
- Treat routing, ACL, firewall, AAA, and management-plane changes as high impact.
- Validate control-plane and data-plane behavior after changes; a successful command response alone is not proof.
- Use serial/batch limits to reduce blast radius and preserve an out-of-band recovery path.

## Linux automation

- Use SSH host-key checking and scoped sudo rules.
- Manage service state, packages, files, and users declaratively where possible.
- Keep handlers and restarts focused; verify service health after restarts.
- Avoid broad shell commands when a native module is available.
- Record OS release and package versions so behavior can be reproduced.

## Git and documentation

- Use small, descriptive commits and reviewable changes.
- Store sanitized examples and document how to reproduce results.
- Every runbook should include prerequisites, exact commands, expected output, failure branches, rollback, and verification.
- Record incidents without blame: timeline, evidence, cause, contributing factors, correction, and prevention.
