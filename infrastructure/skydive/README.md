# DevLab · Skydive 0.28.0

Live, foreground evaluation on a dedicated, trusted single-user Linux x86_64 lab host. This package runs the upstream analyzer and agent on the same host. It does not configure VMs, networks, firewall, system services or guest credentials. Run from a real terminal and keep the password private.

## Worker instructions

1. Confirm the intended hypervisor and available resources. Use a regular account with access to a read-only libvirt UNIX socket and Python 3.9+, virsh and HTTPS access to GitHub. No Docker or sudo needed. Remove any existing port forwarding to the chosen ports before starting. If ports are busy, leave existing services alone.
2. Run the preflight and optional smoke test from this directory. The smoke test starts real processes without enabling the libvirt probe, checks HTTP access and host discovery, then stops both. A host-only result does not verify VM discovery.

    python3 run.py --check
    python3 run.py --smoke
    python3 run.py --live

3. The first run downloads the official Linux amd64 executable (about 156 MiB) to ~/.cache/devlab-skydive/skydive-0.28.0. The SHA256 in run.py pins the exact artifact observed during testing. The release API did not supply an independent digest. For offline use place the same executable in that path with mode 0700. Do not run other builds with this socket configuration.
4. Use this tunnel from your workstation, replacing KVM_HOST with your trusted SSH destination. Alternatively forward remote TCP 8082 through VS Code Remote SSH with local port 18082 and private visibility.

    ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:18082:127.0.0.1:8082 KVM_HOST

5. Browse to http://127.0.0.1:18082 in a private window. Sign in as viewer with the temporary password printed by --live. Use the Topology view. Compare the graph to these independent read operations.

    virsh --readonly --connect qemu:///system list --name
    virsh --readonly --connect qemu:///system domiflist VM_NAME
    bridge link show

Check at least one active router and trace each target interface to its actual bridge. Compare all four attachments with the expected network names using virsh net-info. A network name can differ from its bridge name. Check all running routers before declaring complete coverage. Skydive can omit stopped domains and inactive network definitions. Verify dangling references separately using the offline viewer. Never infer IOS XE port numbering or reachability from the diagram.

6. Report sanitized counts of host, domain, bridge and vlayer2 links, missing domains and mismatches. Do not share session passwords, logs, internal addresses or raw XML. A PARTIAL result permits inspection only. Compare the virsh result to the Skydive probe on modern modular libvirt. This build uses go-libvirt over a UNIX socket and requires lifecycle events. It may not work with every daemon. Do not switch to a writable socket to work around a failure.
7. Ctrl+C in the launcher stops the processes and clears the temporary directory on normal exit. Close the tunnel separately. After a crash check for orphan processes and private runtime data. No autostart is installed.

## Boundaries

Analyzer TCP/UDP 8082, agent TCP 8081 and embedded etcd TCP 12379/12380 use loopback. Only forward analyzer TCP 8082. The viewer has the built-in guest role. The internal agent uses a separate random cluster credential. Credentials are in a private temporary directory. The older embedded etcd is accessible locally without login, so this is unsuitable for shared or untrusted hosts. Do not expose these ports, publish the UI or use this as a production service. Prefer a dedicated unprivileged user without access to writable hypervisor sockets.

The 0.28.0 build registers flow and injection handlers internally even when no capture is requested. The launcher does not request captures or packet injection. OVS-related initialization errors are expected without OVSDB. Avoid granting extra capabilities. The guest access checks cover anonymous graph access and the viewer's GET access to capture and injection resources. They are not a full security audit.

The unit tests run with python3 -m unittest -v. For source review see the upstream [release](https://github.com/skydive-project/skydive/releases/tag/v0.28.0), [probe](https://github.com/skydive-project/skydive/blob/v0.28.0/topology/probes/libvirt/golibvirt.go) and [policy](https://github.com/skydive-project/skydive/blob/v0.28.0/rbac/policy.csv).

## DEVLAB-SKY-002 • read-only acceptance

Run the foreground viewer from a private interactive terminal. The launcher prints a C8000V audit after startup. Press Enter to recheck after discovery converges. Share only the JSON after the C8000V audit label. Never copy the session password line. This task does not change the existing UI worker assignment.

The reference layout is kvm-c8k01 through kvm-c8k10 with exactly four interfaces each, one on each of kvm-mgmt, kvm-hnet, kvm-inet01 and kvm-inet02. Each path needs an active domain XML target, the same bridge master in Linux, and matching Skydive vlayer2 and layer2 edges. PASS covers this reference layout only. It does not validate guest routing, FTD policy, packet forwarding or the other VMs. PARTIAL includes a changed inventory, shared or missing names, unavailable domains, unsupported bridge types or incomplete discovery. PENDING means a required data source could not be checked. The reads are sequential, so repeat if the host changed during the check. Do not start a VM or change network membership to obtain PASS.

## DEVLAB-SKY-003 • saved layout inspection

The [first host report](https://github.com/git-rupavlov/DevLab/pull/11#issuecomment-7868604256) found all ten targets powered off and differences in saved management attachments. Keep the four-network reference unchanged until the operator confirms the intended layout.

For an assigned read-only inspection, record the reviewed SHA and run the following in a clean checkout on the designated hypervisor as a regular user.

    python3 -m unittest -v
    python3 run.py --inventory

This reads the active list and persistent XML via the read-only socket. It works with guests off and requires no Skydive process, download or free ports. Share only the aggregate JSON, UTC time and revision. Keep XML and any alternate network names local. Do not start guests or edit attachments.

- Compare definitions_read and definitions_unavailable before interpreting layout_matches. Unavailable includes transient or inaccessible definitions.
- unique_attachments counts routers with exactly one saved NIC on each reference network. Direct bridge sources require a unique match among the resolved reference bridges. Investigate unresolved_interfaces locally before treating a shortfall as drift.
- active_at_start is a separate point-in-time count. Saved configuration alone cannot verify live links. During --live, paths_skipped counts paths on inactive or unreadable domains. These remain in the denominator of 40. Only complete live coverage earns PASS.
