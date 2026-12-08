# API, data model and telemetry

**Status: design proposal, not implemented.**

FastAPI will expose read-only inventory, service status, metrics and events first. PostgreSQL will hold inventory, event and audit records; VictoriaMetrics will store time series. Collectors may use gNMI, NETCONF, SNMPv3, syslog or Prometheus exporters according to platform support.

## Proposed API contract

| Method / path | Purpose |
|---|---|
| GET /api/v1/devices | paginated inventory |
| GET /api/v1/services | observed service states |
| GET /api/v1/metrics | bounded time-series query |
| GET /api/v1/events | filtered historical events |
| GET /api/v1/health | API readiness, not proof of target health |

Use stable IDs, UTC timestamps, explicit metric units, source and observation timestamps. Separate desired state from observed state. Unknown and stale must be distinct from healthy. Do not convert missing samples to zero.

Example metric envelope:

```json
{"device_id":"lab-c8k-01","metric":"interface.rx_bps","unit":"bit/s","source":"fixture","samples":[{"time":"2026-12-06T12:00:00Z","value":12000000}]}
```

Compute rates from counters with reset/wrap handling; retain raw samples where useful. Bound query spans, sample counts and label cardinality. Define retention and aggregation policies after capacity measurements. Support overlaying deployment events with telemetry without implying causality.

Authenticate clients, enforce server-side authorization and never expose the Podman socket or device credentials to browsers. Change endpoints require separate design review and explicit approvals.
