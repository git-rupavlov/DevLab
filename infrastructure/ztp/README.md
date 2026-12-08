# Independent ZTP service

Rootful Podman pod `kvm-ztp-pod`, bridge network `kvm-ztp-net`, host TCP 8080 mapped to container TCP 80. Nginx serves read-only bind mounts. DHCP remains a separate service.

Set ZTP_BIND_IP to the assigned host address and run `bash deploy.sh`. Inspect the pod's port mapping before starting it with `sudo podman pod start kvm-ztp-pod`. Test with curl from the host and a separate client using http://HOST:8080/scripts/bootstrap.py. Configure the firewall only for the authorized lab network; inspect active zones and Podman forwarding. Do not expose credentials or private configs over HTTP. The initial script prints diagnostics only and does not change or save configuration.

The lab observed Nginx 1.30.8 and local HTTP 200; remote IOS XE bootstrap transfer remains unresolved. The mutable image tag is not a reproducible version pin; record digest on deployment. Stop pod to roll back. Quadlet examples are staged, not validated.
