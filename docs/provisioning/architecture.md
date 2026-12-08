# Provisioning architecture
Two independent rootful pods on an assigned AlmaLinux host: DHCP/Kea uses host network and UDP 67; ZTP/Nginx uses a dedicated bridge and host TCP 8080. DHCP Option 67 points to the HTTP bootstrap. Direct clients need L2 adjacency; routed clients require a configured relay and matching scope. Isolate provisioning traffic; classic ZTP is unauthenticated. Future adapters: KVM config drive, supported secure ZTP and PnP, followed by NETCONF/YANG and gNMI. These are plans, not deployed services.

- [DHCP](../../infrastructure/dhcp/README.md)
- [ZTP](../../infrastructure/ztp/README.md)
- [IOS XE test](ios-xe-ztp.md)
- [Troubleshooting](troubleshooting.md)
