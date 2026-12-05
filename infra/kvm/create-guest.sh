#!/usr/bin/env bash
set -euo pipefail

# Run on the Ubuntu KVM host. Each invocation creates a fresh independent disk.
if [[ $# != 3 || ! $1 =~ ^devlab-(control|linux01)$ ]]; then
  echo "Usage: sudo bash $0 devlab-{control|linux01} UBUNTU_QCOW2 SSH_PUBLIC_KEY" >&2
  exit 2
fi
name=$1
image=$(realpath -e "$2")
key=$(realpath -e "$3")
net=${LAB_NETWORK:-default}
disk="/var/lib/libvirt/images/$name.qcow2"
uri=qemu:///system
[[ $EUID == 0 ]] || { echo "Run on the KVM host with sudo" >&2; exit 1; }
for tool in virsh virt-install qemu-img ssh-keygen; do command -v "$tool" >/dev/null; done
ssh-keygen -lf "$key" >/dev/null
virsh -c "$uri" net-info "$net"
if virsh -c "$uri" dominfo "$name" >/dev/null 2>&1 || [[ -e "$disk" ]]; then
  echo "$name or its disk already exists. Inspect it before retrying." >&2
  exit 1
fi
# Reserve the path exclusively, including concurrent invocations.
(set -C; : > "$disk")
qemu-img convert -f qcow2 -O qcow2 "$image" "$disk"
qemu-img resize "$disk" 16G
seed=$(mktemp)
trap 'rm -f -- "$seed"' EXIT
pub=$(awk 'NR==1 {print $1, $2}' "$key")
[[ $pub =~ ^(ssh-ed25519|ssh-rsa|ecdsa-sha2-nistp(256|384|521))\ [A-Za-z0-9+/=]+$ ]] || { echo "Unsupported public key" >&2; exit 1; }
cat >"$seed" <<EOF
#cloud-config
hostname: $name
users:
  - name: lab
    groups: [sudo]
    sudo: ["ALL=(ALL) NOPASSWD:ALL"]
    shell: /bin/bash
    ssh_authorized_keys:
      - $pub
ssh_pwauth: false
EOF
virt-install --connect "$uri" --name "$name" --virt-type kvm --memory 2048 --vcpus 2 \
  --import --disk "path=$disk,format=qcow2,bus=virtio" --network "network=$net,model=virtio" \
  --os-variant ubuntu24.04 --graphics none --noautoconsole --cloud-init "user-data=$seed"
