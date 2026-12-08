# DevLab overview

DevLab is an experimental infrastructure control plane for Cisco networks, Linux and virtualized infrastructure. Its purpose is to make discovery, configuration, provisioning, telemetry and troubleshooting repeatable, testable and reviewable.

## Project goals

- A common operator interface for network devices, Linux hosts and independently deployed infrastructure services.
- Day-0 discovery and bootstrap; Day-1 intended configuration; Day-2 observation, compliance and controlled remediation.
- A Git-backed development workflow with reproducible builds and independently verifiable evidence.
- Support for vendor-specific adapters without exposing unrestricted device commands to the browser or assistant.

## Current baseline

| Capability | Evidence / status |
|---|---|
| Git worker coordination | Published instructions and observer scripts |
| DHCP | Lab IOS XE address allocation observed |
| ZTP | Local HTTP endpoint and automatic bootfile discovery observed; remote download failed |
| UI | v0.1 source in review; fixtures only, runtime tests pending |
| API, telemetry storage, topology, authentication | Planned |
| Production operation | Out of scope |

Read the architecture before deployment. An accepted Git change is not proof of running infrastructure. This public handbook contains sanitized examples, not private inventories or credentials.
