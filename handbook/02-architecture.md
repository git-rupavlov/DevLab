# Architecture

## Logical layers

```text
Operator / browser
       |
React UI ---- bundled public handbook
       |
FastAPI (planned)
       |
Inventory / events      Time-series query
PostgreSQL (planned)    VictoriaMetrics (planned)
       |                        |
Provisioning orchestrator   Collectors (planned)
       |                        |
DHCP / ZTP / KVM / PnP / SZTP adapters
       |
Cisco IOS XE / Linux / virtual lab targets
```

Git is the source of truth for reviewed code and sanitized desired-state examples. Actual runtime inventory, secrets and device-specific configuration remain in authorized storage. Ansible/Python workers execute named workflows under explicit target and privilege boundaries. The frontend is not an execution engine.

## Deployment model

Rootful Podman on the designated AlmaLinux infrastructure guest. KVM/libvirt supplies isolated lab guests. Each service has its own lifecycle, storage and network exposure.

| Service | Network / port | Status |
|---|---|---|
| kvm-dhcp-pod | host, UDP 67 | lab operation observed |
| kvm-ztp-pod | dedicated bridge, TCP 8080 to 80 | local HTTP verified |
| kvm-ui-pod | loopback TCP 8090 to 80 | preview instructions |
| kvm-api-pod | private backend, TBD | planned |
| kvm-db-pod | private database, TBD | planned |
| kvm-tsdb-pod | private metrics, TBD | planned |
| kvm-telemetry-pod | scoped collection, TBD | planned |

Use isolated provisioning segments; host networking is an exception for direct DHCP broadcasts. Other services should use private bridge networks unless an explicit L2 requirement exists. Never infer service health from its presence in Git.

## Architecture decisions

- ADR-001: independent DHCP and ZTP pods; no shared lifecycle dependency.
- ADR-002: React/TypeScript/Vite and ECharts; static fixture UI before live API.
- ADR-003: one Markdown handbook rendered to static HTML for both public Pages and the local UI.
- ADR-004: public documentation contains RFC 5737 addresses and sanitized aliases; deployment values remain local.

Record alternatives, rationale, risks, owners and superseding decisions whenever the architecture changes.
