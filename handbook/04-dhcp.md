# DHCP infrastructure

**Status:** Kea 2.2.0 lab address allocation observed. Committed deployment scripts and Quadlet templates are not yet runtime-validated.

The DHCP pod is independent of ZTP. Direct broadcast clients require host network access and a scoped interface. For remote subnets, configure an authorized relay and appropriate scopes; raw socket and UDP relay behavior must be validated separately.

## Example network

| Field | Documentation value |
|---|---|
| Server | 192.0.2.5/26 |
| Gateway | 192.0.2.1 |
| Subnet | 192.0.2.0/26 |
| Pool | 192.0.2.10–192.0.2.62 |
| Broadcast | 192.0.2.63 |
| Bootstrap | http://192.0.2.5:8080/scripts/bootstrap.py |

These are reserved documentation addresses, not a deployable network. Verify free addresses and replace the interface, pool and URL in your local configuration.

```bash
cd infrastructure/dhcp
sudo mkdir -p /srv/kvm-dhcp/config
sudo cp config/kea-dhcp4.conf.example /srv/kvm-dhcp/config/kea-dhcp4.conf
sudoedit /srv/kvm-dhcp/config/kea-dhcp4.conf
bash deploy.sh
```

Only after verifying no competing DHCP server exists and the pool is authorized:

```bash
sudo podman pod start kvm-dhcp-pod
sudo podman logs -f kvm-dhcp-kea
```

Kea stores persistent leases under /srv/kvm-dhcp/leases. The image entrypoint creates /run/kea for PID and logging files. Use the rootful image store and validate configuration before starting. Roll back by stopping the DHCP pod; retain leases and configuration. Do not start a second DHCP server on a shared management network without authorization.

Source: [DHCP implementation](https://github.com/git-rupavlov/DevLab/tree/main/infrastructure/dhcp).
