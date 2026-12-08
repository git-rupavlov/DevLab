# Security and operations

## Boundaries

- Dedicated lab identities, scoped sudo and SSH host-key verification.
- Separate read-only and write-capable accounts; explicit target allowlists.
- Isolated DHCP broadcast domains and protected bootstrap paths.
- Secrets injected at runtime; no credentials, private addresses, serials or raw customer configurations in public Git or Pages.
- No unauthenticated operational API exposed publicly; public documentation is static.

## Operational workflow

Inspect active pod/container status and logs on the assigned host. Back up lease and configuration directories before replacement. Confirm ports, firewall zones and SELinux labeling. Do not disable SELinux or firewalls to mask a fault.

```bash
sudo podman pod ps
sudo podman ps --pod
sudo podman logs --tail 50 kvm-dhcp-kea
sudo podman logs --tail 50 kvm-ztp-nginx
```

Use a dedicated maintenance window for Quadlet migration. Preserve volume data and inspect generated systemd units before starting. Avoid simultaneous manual and Quadlet ownership of identically named resources.

## Incident handling

Record symptom, time, target/version, evidence, hypotheses, test results, cause, correction, rollback and verification. Mark unconfirmed causes as hypotheses. Redact captures and logs before publication. A successful command is not evidence of end-to-end availability.

Future controls: authenticated API, RBAC, audit history, secrets backend, backup/restore drills, retention and monitoring. None is claimed operational yet.
