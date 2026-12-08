#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${ZTP_BIND_IP:?Set ZTP_BIND_IP to the assigned host IPv4 address}"
if [[ "$ZTP_BIND_IP" == 192.0.2.* ]]; then echo "Use assigned lab IP" >&2; exit 1; fi
root=/srv/kvm-ztp
sudo mkdir -p "$root"/{scripts,configs,images}
if ! sudo test -e "$root/scripts/bootstrap.py"; then
  sudo install -m 0644 scripts/bootstrap.py "$root/scripts/bootstrap.py"
fi
sudo podman network exists kvm-ztp-net || sudo podman network create kvm-ztp-net
sudo podman pod exists kvm-ztp-pod || sudo podman pod create --name kvm-ztp-pod --network kvm-ztp-net --publish "$ZTP_BIND_IP:8080:80/tcp"
if ! sudo podman container exists kvm-ztp-nginx; then
  sudo podman pull docker.io/library/nginx:stable-alpine
  sudo podman create --name kvm-ztp-nginx --pod kvm-ztp-pod -v "$root/scripts:/usr/share/nginx/html/scripts:ro,z" -v "$root/configs:/usr/share/nginx/html/configs:ro,z" -v "$root/images:/usr/share/nginx/html/images:ro,z" docker.io/library/nginx:stable-alpine
fi
echo "Inspect existing pod port mapping and mounts before starting."
echo "sudo podman pod start kvm-ztp-pod"
