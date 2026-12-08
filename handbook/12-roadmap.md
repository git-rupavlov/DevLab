# Roadmap and release status

## Near term

1. Validate UI dependency installation, commit lockfile, run tests and browser checks.
2. Validate handbook generation, public Pages deployment and embedded documentation.
3. Resolve the C8000V bootstrap HTTP transfer problem.
4. Validate DHCP and ZTP deployment scripts and Quadlet reboot persistence.
5. Implement a read-only FastAPI adapter with real inventory/service state and authenticated access.

## Next phases

- KVM-native Day-0 configuration, identity-aware provisioning and supported secure onboarding.
- NETCONF/YANG Day-1 engine and intended-state reconciliation.
- VictoriaMetrics, PostgreSQL, telemetry collection and event overlays.
- Interactive topology, dashboard templates, saved queries and controlled device actions.
- Platform expansion to additional Cisco and Linux families after version-specific testing.

## Definition of done

A feature needs a reviewed implementation, documented prerequisites, repeatable tests, clear evidence, rollback where relevant, and a documented status. Git publication and deployment are separate. A fixture is never represented as live telemetry. No roadmap date is guaranteed.

## Release history

- Infrastructure baseline: DHCP/ZTP source published through PR #4.
- UI v0.1: initial fixture-based frontend proposed through PR #5.
- Web handbook: initial documentation and shared static publishing integration in review.

Track actual releases through the repository's reviewed commits and release records.
