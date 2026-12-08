# Installation and lab readiness

## Prerequisites

An authorized Linux execution host, KVM/libvirt where virtualization is required, a designated AlmaLinux service guest, rootful Podman, Git, and an isolated Cisco IOS XE lab target. Node 22 and npm are required for frontend development. Record installed versions, available memory/disk, network interfaces, active routes, port conflicts and recovery access.

```bash
git clone https://github.com/git-rupavlov/DevLab.git
cd DevLab
git rev-parse HEAD
ip -br addr
ip -4 route
sudo podman version
sudo podman pod ps
sudo ss -lntup
```

The above host checks are read-only. Do not execute them against an unassigned system. Do not create or replace existing VMs, networks or pods merely because they share an example name.

## Deployment sequence

1. Confirm KVM bridge and network ownership, including existing DHCP.
2. Review and customize the DHCP example locally.
3. Build and create DHCP container without starting the service.
4. Create and test the independent ZTP HTTP endpoint.
5. Confirm authorized DHCP scope and activate it explicitly.
6. Verify manual DHCP, automatic ZTP discovery, HTTP transfer and script execution separately.
7. Deploy the UI preview only after dependency install, tests and build pass.

See the DHCP, ZTP and UI chapters for commands. Keep a local rollback plan and persistent lease backup. Automatic startup is not enabled by these manual pod instructions. Quadlet migration is a separately reviewed activity.
