# Troubleshooting record
| Symptom | Cause or evidence | Resolution/status |
|---|---|---|
| localhost registry refused | local Kea image missing from rootful store | Built local image; --pull=never |
| Unable to open config | bind mount points to /srv/kvm-dhcp/config, not host /etc/kea | Corrected host path |
| Invalid config | shell heredoc pasted into editor; pool outside /26 | JSON only; corrected range; validate -t exit 0 |
| PID and logger lockfile errors | missing /run/kea | v1.1 entrypoint creates runtime dir; DHCP subsequently observed working, actual running image not independently inspected |
| Local bootstrap HTTP 200 | Nginx endpoint functional locally | verified |
| Automatic bootfile download fails | C8000V receives URL; HTTP GET and TCP resets observed | unresolved; inspect response status/body, packet capture, manual copy, firewall and forwarding; compare standard port 80 if authorized |

Do not infer that TCP resets prove a specific root cause. Do not publish raw captures, private addresses or device credentials. Record exact device version and image digest in local evidence. Quadlet and reboot persistence remain pending.
