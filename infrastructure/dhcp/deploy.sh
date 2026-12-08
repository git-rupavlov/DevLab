#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
root=/srv/kvm-dhcp
sudo mkdir -p "$root"/{config,leases}
if ! sudo test -f "$root/config/kea-dhcp4.conf"; then
  echo "Install and customize config/kea-dhcp4.conf.example at $root/config/kea-dhcp4.conf first." >&2
  exit 1
fi
if sudo grep -q '192\.0\.2\.' "$root/config/kea-dhcp4.conf"; then
  echo "Replace documentation addresses before deployment." >&2; exit 1
fi
sudo podman build -t localhost/ztp-kea:1.1 -f Containerfile .
sudo podman run --rm --network host --pull=never -v "$root/config:/etc/kea:ro,z" localhost/ztp-kea:1.1 -t /etc/kea/kea-dhcp4.conf
sudo podman pod exists kvm-dhcp-pod || sudo podman pod create --name kvm-dhcp-pod --network host
if sudo podman container exists kvm-dhcp-kea; then
  echo "Existing DHCP container preserved. Inspect and replace explicitly if required."
else
  sudo podman create --name kvm-dhcp-kea --pod kvm-dhcp-pod --pull=never --cap-add NET_RAW --cap-add NET_BIND_SERVICE -v "$root/config:/etc/kea:ro,z" -v "$root/leases:/var/lib/kea:Z" localhost/ztp-kea:1.1
fi
echo "DHCP not started. Verify scope, interface and absence of competing DHCP before pod start."
