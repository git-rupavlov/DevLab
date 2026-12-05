# First lab on Ubuntu KVM

Build two Ubuntu guests on the existing x86-64 KVM host. The controller runs Ansible and the target runs SSH. The first exercise uses only the management network.

## On the KVM host

Use a verified Ubuntu 24.04 LTS amd64 **QCOW2 cloud image** (the official server-cloudimg-amd64.img is QCOW2). Obtain it from https://cloud-images.ubuntu.com/noble/current/ and verify it against the signed checksums. Allow 4 GiB guest RAM plus host overhead and up to 32 GiB of disk across both guests. Install virt-install, qemu-utils, libvirt clients, osinfo-db and a cloud-init ISO builder such as genisoimage. Use an active libvirt NAT network with DHCP and outbound package access. Check with `sudo virsh net-list`.

From the repository checkout run the following. Substitute the absolute paths to the downloaded image and your operator public key. If using another network, prefix each invocation with `sudo env LAB_NETWORK=network-name` in place of sudo.

```bash
sudo bash infra/kvm/create-guest.sh devlab-control /path/noble-server-cloudimg-amd64.img ~/.ssh/id_ed25519.pub
sudo bash infra/kvm/create-guest.sh devlab-linux01 /path/noble-server-cloudimg-amd64.img ~/.ssh/id_ed25519.pub
sudo virsh net-dhcp-leases default
```

Connect from the KVM host to each guest as lab using its lease address and the matching operator key. Wait for `cloud-init status --wait`. Confirm SSH host fingerprints through a trusted host-side channel before accepting them. If a build stops, inspect `virsh list --all` and the named disk before retrying. The script refuses to overwrite an existing guest or disk.

## On the controller

Install packaged tools and generate a dedicated controller key.

```bash
sudo apt-get update
sudo apt-get install -y ansible-core git
ssh-keygen -t ed25519 -f ~/.ssh/devlab -C devlab-controller
cat ~/.ssh/devlab.pub
```

Using your existing operator session on devlab-linux01, append that single public key line to the lab user's ~/.ssh/authorized_keys. On the controller, connect once with `ssh -i ~/.ssh/devlab lab@TARGET_IP`. Add the key to your ssh-agent for Ansible if you chose a passphrase.

```bash
git clone --branch stack/kvm-baseline https://github.com/git-rupavlov/DevLab.git
cd DevLab
mkdir -p ~/.config/devlab
cp inventory/linux.example.yml ~/.config/devlab/hosts.yml
```

Edit ansible_host in the private copy to match the target lease. Then run:

```bash
ansible-playbook -i ~/.config/devlab/hosts.yml --private-key ~/.ssh/devlab playbooks/linux-health.yml --limit devlab-linux01
```

## Learning and interview walkthrough

Show the inventory alias, predict which guest's kernel will be reported, then run the playbook. Compare the summary with `uname -r` and `df -hP /` in the target SSH session. A successful recap should show changed=0 and unreachable=0. If SSH times out, check the lease and controller route. For permission denied, inspect the remote username and installed public key. If SSH succeeds but fact collection fails, check Python 3 on the target.

The initial guests use a lab administrator account for bootstrap. The snapshot itself runs without sudo. The optional IOS XE workflow below can target an existing lab router. Provisioning a Cisco node, the exercise traffic network, Podman packaging and MCP remain later layers.

## KVM worker handoff

Inspect branch `stack/kvm-baseline` (draft PR #1). For a repository review, report the inspected Git SHA, whether the host meets the documented requirements, and any mismatches in the image path, libvirt network, or available resources. A review does not require provisioning guests.

For a live run, record the SHA actually deployed, guest aliases, Ansible version and sanitized Linux play recap. Acceptance is failed=0, unreachable=0, changed=0 and matching kernel and root filesystem observations from the target. Mark unexecuted steps as pending. Keep actual addresses, keys and detailed device output on the controller.

## Optional IOS XE interface snapshot

Use one reachable IOS XE lab alias and an account permitted to run `show ip interface brief`. This workflow uses the network CLI over SSH. On the Ubuntu 24.04 controller, use a separate Python environment for the Cisco collections. Keep the system Ansible installation for the Linux baseline.

```bash
sudo apt-get install -y python3-venv
python3 -m venv ~/.venvs/devlab-network
source ~/.venvs/devlab-network/bin/activate
python -m pip install 'ansible==12.0.0' ansible-pylibssh
ansible-galaxy collection list cisco.ios
cp -i inventory/iosxe.example.yml ~/.config/devlab/iosxe.yml
```

Set the host address and username in the private copy. Open an SSH session from the controller and verify the lab router's host key against its console fingerprint. From the repository root run:

```bash
ansible-playbook -i ~/.config/devlab/iosxe.yml playbooks/iosxe-health.yml --limit devlab-r1 --ask-pass
```

For a walkthrough, predict the administrative and line protocol states of one interface, run the snapshot, and compare the selected row to the console output. An interface with both states up establishes link status. Use a separate endpoint check to demonstrate application reachability.
