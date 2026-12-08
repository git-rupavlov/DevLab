# Independent DHCP service

Rootful Podman pod `kvm-dhcp-pod`, host networking, Kea DHCPv4, UDP 67. The original lab used Debian bookworm Kea 2.2.0 on an AlmaLinux Podman 6.1.4 host. The build uses a mutable base tag and package repository; record resolved versions/digests on deployment.

Copy the example to /srv/kvm-dhcp/config/kea-dhcp4.conf and substitute the assigned interface, subnet, gateway, verified free pool and ZTP URL. The example uses RFC 5737 addresses only. Do not copy shell heredoc delimiters into JSON. Keep real network values local.

Run `bash deploy.sh` to build, validate and create the container without starting DHCP. Check existing pod network and mounts if reusing objects. Confirm the broadcast domain is authorized, no conflicting DHCP exists (including libvirt), and pool does not overlap static allocations. Then explicitly run:

```bash
sudo podman pod start kvm-dhcp-pod
sudo podman logs -f kvm-dhcp-kea
```

Check persistent leases under /srv/kvm-dhcp/leases. For a replacement, stop the pod and remove only the named container after backing up configuration and leases; rerun deploy.sh. Never delete leases to troubleshoot. Rollback: stop the pod, restore reviewed configuration/image and restart only if authorized.

Quadlet examples are staged, not validated; see quadlet/README.md.
