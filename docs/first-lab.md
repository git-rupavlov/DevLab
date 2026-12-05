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

The initial guests use a lab administrator account for bootstrap. The snapshot itself runs without sudo. Cisco nodes, an exercise traffic network, Podman packaging and MCP tools are later layers.
