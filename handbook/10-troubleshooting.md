# Troubleshooting

| Symptom | Evidence or likely cause | Action |
|---|---|---|
| localhost registry refused | Kea image missing from rootful store | Build locally; use sudo podman and --pull=never |
| Unable to open config | Wrong host bind mount | Store file in /srv/kvm-dhcp/config |
| Invalid DHCP range | Pool exceeds /26 boundary | Correct pool and validate |
| PID / lockfile failure | Missing /run/kea | Create runtime directory in entrypoint |
| HTTP 200 on host only | Local endpoint working | Test from remote lab client |
| Couldn't open bootfile | Router obtained URL; transfer failed | Inspect HTTP status/body, TCP and Nginx logs |

## ZTP transfer investigation

```bash
sudo podman logs -f kvm-ztp-nginx
sudo tcpdump -ni INTERFACE -s0 -vvv 'udp port 67 or udp port 68 or tcp port 8080'
```

Substitute the assigned interface. Capture only within the authorized lab. Confirm whether the GET reaches Nginx, whether a complete response returns, and which side terminates TCP. Compare manual IOS XE HTTP copy and, if authorized, a standard port 80 listener. A TCP reset alone does not establish a root cause. Do not alter Kea while DHCP and bootfile discovery are already verified.

## Validation checklist

DHCP allocation, Option 67, remote HTTP transfer, Python execution, desired configuration and reboot persistence are distinct tests. Record pass/fail/pending for each. Existing C8000V bootstrap transfer is unresolved.

[Detailed provisioning troubleshooting](https://github.com/git-rupavlov/DevLab/blob/main/docs/provisioning/troubleshooting.md).
