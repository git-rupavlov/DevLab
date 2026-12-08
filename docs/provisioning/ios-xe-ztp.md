# IOS XE day-zero test
1. Verify the approved isolated scope and HTTP endpoint from a second host. Start both pods only on the assigned lab host.
2. Capture DHCP and HTTP on the assigned interface: `sudo tcpdump -ni INTERFACE -s0 -vvv 'udp port 67 or udp port 68 or tcp port 8080'`. Follow both container logs.
3. Manual DHCP test: configure ip address dhcp on the intended lab interface and no shutdown. Verify lease and ping the ZTP host. Confirm Option 67 in DHCP ACK.
4. On a disposable C8000V only, with permission, boot without startup config. Back up anything needed first; erasing startup-config and reloading is destructive. Avoid console input while autoinstall runs.
5. Verify automatic address acquisition, bootfile URL, HTTP GET/200 with complete body, and both script markers on console. An HTTP GET alone is not proof of execution.
6. If transfer fails, test manual copy http://HOST:8080/scripts/bootstrap.py bootflash:bootstrap.py, check Nginx status/bytes and capture both directions. No need to alter DHCP until evidence warrants it.

Observed lab result: manual DHCP succeeded; blank-config C8000V obtained IPv4 and bootfile URL automatically, attempted HTTP GET, then reported Couldn't open bootfile and Guestshell destroyed successfully. Script execution is pending. Local HTTP 200 was verified earlier. Do not mark ZTP complete.
