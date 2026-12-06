#!/usr/bin/env bash
# Creates the 3 lab VMs (Ubuntu 24.04 cloud image) with fixed IPs on libvirt's default network.
set -euo pipefail

IMG_DIR=/var/lib/libvirt/images
PUBKEY=$(cat ~/.ssh/id_ed25519.pub)

declare -A OCTET=([cp1]=11 [worker1]=21 [worker2]=22)       # last part of each IP
declare -A MEM_MB=([cp1]=4096 [worker1]=6144 [worker2]=6144)

sudo virsh net-start default 2>/dev/null || true             # libvirt's built-in NAT network
sudo virsh net-autostart default

for vm in cp1 worker1 worker2; do
    mac="52:54:00:00:00:${OCTET[$vm]}"
    ip="192.168.122.${OCTET[$vm]}"

    # fixed IP: libvirt's DHCP always hands this MAC address this IP
    sudo virsh net-update default add ip-dhcp-host \
        "<host mac='$mac' name='$vm' ip='$ip'/>" --live --config 2>/dev/null || true

    cat > "/tmp/$vm-user-data" <<EOF
#cloud-config
hostname: $vm
users:
  - name: ilias
    groups: [sudo]
    shell: /bin/bash
    sudo: ALL=(ALL) NOPASSWD:ALL
    ssh_authorized_keys:
      - $PUBKEY
ssh_pwauth: false
EOF

    sudo virt-install \
        --name "$vm" \
        --memory "${MEM_MB[$vm]}" --vcpus 2 \
        --disk "path=$IMG_DIR/$vm.qcow2,format=qcow2" --import \
        --os-variant ubuntu24.04 \
        --network "network=default,mac=$mac" \
        --cloud-init "user-data=/tmp/$vm-user-data" \
        --graphics none --noautoconsole
done