# DevLab control plane UI
Phase 1: static React/TypeScript preview with ECharts and deterministic, explicitly labeled fixtures. Views: overview, inventory, services, telemetry, provisioning. Range selection regenerates the actual sample window, rather than relabeling axes. CSV exports the selected device/time range. The bootstrap failure is represented as a reconstructed event sequence, not a live incident.

Phase 2: read-only FastAPI endpoints for inventory, service status, metrics and events. Use stable IDs, UTC timestamps, bounded time-range queries, explicit units and source metadata. VictoriaMetrics for time series and PostgreSQL for inventory/events. Use authenticated server-side access and never expose device credentials or raw container sockets to browsers. Treat disconnected or stale collectors as unknown, not healthy.

Phase 3: topology, configurable dashboards, access control, approved provisioning actions, audit trail and reconciliation. Each action needs an explicit target and authorization.

Keep UI as independent kvm-ui-pod. No deployment implied by merging code. See [UI runbook](../ui/README.md).
