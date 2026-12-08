# Cisco device provisioning

## Supported design paths

| Mechanism | Role in DevLab |
|---|---|
| Classic ZTP / DHCP Option 67 | Implemented bootstrap delivery foundation |
| KVM configuration drive | Planned adapter for virtual IOS XE; verify platform format |
| Cisco PnP | Investigation; platform/controller-dependent |
| Secure ZTP / RFC 8572 | Planned for supported platforms; ownership trust required |
| NETCONF / RESTCONF | Planned Day-1 configuration |
| gNMI | Planned telemetry and supported model-driven changes |

Classic ZTP is not authenticated by itself. Use a protected lab VLAN and never distribute credentials over HTTP. Platform and software version determine available methods; do not assume SZTP support on every IOS XE device.

## Deploy ZTP HTTP

```bash
cd infrastructure/ztp
export ZTP_BIND_IP=YOUR_ASSIGNED_LAB_IP
bash deploy.sh
sudo podman pod start kvm-ztp-pod
curl -f "http://$ZTP_BIND_IP:8080/scripts/bootstrap.py"
```

Replace the placeholder before executing. The diagnostic bootstrap prints version, inventory and interface state only; it does not persist changes. Test from another authorized host, not just the service guest.

## Day-0 acceptance

1. Boot a disposable device with no startup configuration after approval and backup.
2. Observe DORA and Option 67, including the correct URL.
3. Verify HTTP GET, successful status and complete response.
4. Verify Python start/end markers on console.
5. Record software version and sanitized evidence. Only then mark bootstrap passed.

The lab observed DHCP allocation and automatic Option 67 discovery. The C8000V attempted HTTP retrieval but could not open the bootfile; execution remains pending. Do not erase a configured router to repeat this test unless it is explicitly designated disposable.

References: [RFC 8572](https://www.rfc-editor.org/rfc/rfc8572.html), [Cisco IOS XE programmability guide](https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/prog/configuration/1718/b-1718-programmability-cg/zero-touch-provisioning.html).
