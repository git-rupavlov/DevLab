"""Read-only acceptance test for the ten-router DevLab layout."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
import subprocess
import xml.etree.ElementTree as ET

ROUTERS = tuple(f'kvm-c8k{i:02d}' for i in range(1, 11))
NETWORKS = ('kvm-mgmt', 'kvm-hnet', 'kvm-inet01', 'kvm-inet02')


def read_ports(sock, persistent=False):
    def xml(op, flag, name):
        uri = 'qemu+unix:///system?socket=' + sock
        result = subprocess.run(['virsh', '--readonly', '--connect', uri, op, flag, name,
                                 *(['--inactive'] if persistent else [])],
                                capture_output=True, timeout=10, check=True)
        return ET.fromstring(result.stdout)

    failures = (OSError, subprocess.SubprocessError, ET.ParseError)
    bridge_by_net = {}
    for net in NETWORKS:
        try:
            bridge = xml('net-dumpxml', '--network', net).find('bridge')
            if bridge is not None and bridge.get('name'):
                bridge_by_net[net] = bridge.get('name')
        except failures:
            continue
    interfaces, inactive = {}, set()
    for name in ROUTERS:
        try:
            domain = xml('dumpxml', '--domain', name)
        except failures:
            continue
        if not persistent and domain.get('id', '-1') == '-1':
            inactive.add(name)
            continue
        ports = []
        for nic in domain.findall('./devices/interface'):
            source, target = nic.find('source'), nic.find('target')
            net = source.get('network') if source is not None else None
            bridge = source.get('bridge') if source is not None else None
            if not net and bridge:
                candidates = [n for n in NETWORKS if bridge_by_net.get(n) == bridge]
                net = candidates[0] if len(candidates) == 1 else None
            ports.append((net, target.get('dev') if target is not None else None,
                          bridge or bridge_by_net.get(net)))
        interfaces[name] = ports
    return interfaces, inactive


def inventory(sock, active):
    definitions, _ = read_ports(sock, persistent=True)
    matches = Counter()
    complete = unresolved = 0
    for ports in definitions.values():
        counts = Counter(net for net, _, _ in ports)
        complete += int(counts == Counter(NETWORKS))
        unresolved += counts[None]
        matches.update(net for net in NETWORKS if counts[net] == 1)
    return dict(scope='persistent', routers_expected=len(ROUTERS),
                active_at_start=len(set(ROUTERS) & active),
                definitions_read=len(definitions),
                definitions_unavailable=len(ROUTERS) - len(definitions),
                layout_matches=complete, unresolved_interfaces=unresolved,
                unique_attachments={net: matches[net] for net in NETWORKS})


def inspect_host(sock):
    interfaces, inactive = read_ports(sock)
    result = subprocess.run(['ip', '-j', '-d', 'link', 'show'], capture_output=True,
                            timeout=10, check=True)
    links = json.loads(result.stdout)
    bridges = {p['ifname'] for p in links if p.get('linkinfo', {}).get('info_kind') == 'bridge'}
    return interfaces, {p['ifname']: p['master'] for p in links if p.get('master') in bridges}, inactive


def compare(graph, interfaces, masters, inactive):
    index, adjacency = defaultdict(list), defaultdict(set)
    for node in graph.get('Nodes') or []:
        m = node['Metadata']
        kind = m.get('Type')
        index[('tap' if kind in ('tun','tuntap') else kind, m.get('Name'))].append(node['ID'])
    for e in graph.get('Edges') or []:
        rel = e['Metadata'].get('RelationType')
        a, b = e['Parent'], e['Child']
        adjacency[(a, rel)].add(b)
        adjacency[(b, rel)].add(a)

    targets = Counter(t for ports in interfaces.values() for _,t,_ in ports if t)
    reasons, verified, complete = Counter(), 0, 0
    for vm in ROUTERS:
        if vm not in interfaces:
            reasons['inactive_router' if vm in inactive else 'unavailable_domain'] += 1
            continue
        ports = interfaces[vm]
        shape = Counter(n for n,_,_ in ports) == Counter(NETWORKS)
        if not shape:
            reasons['unexpected_inventory'] += 1
        passed = 0
        for net in NETWORKS:
            matches = [(t,b) for n,t,b in ports if n == net]
            if len(matches) != 1:
                reasons['missing_or_ambiguous_network'] += 1
                continue
            tap, bridge = matches[0]
            if not tap or targets[tap] != 1 or not bridge or masters.get(tap) != bridge:
                reasons['unconfirmed_host_attachment'] += 1
                continue
            ids = [index['libvirt', vm], index['tap', tap], index['bridge', bridge]]
            if any(len(x) != 1 for x in ids):
                reasons['missing_or_ambiguous_node'] += 1
                continue
            (v,), (t,), (b,) = ids
            if adjacency[t, 'vlayer2'] != {v} or b not in adjacency[t, 'layer2']:
                reasons['missing_or_inconsistent_edge'] += 1
                continue
            passed += 1
        complete += int(shape and passed == len(NETWORKS))
        verified += passed
    return dict(result='PASS' if complete == len(ROUTERS) else 'PARTIAL',
                observed_at=datetime.now(timezone.utc).isoformat(timespec='seconds'),
                routers_complete=complete, routers_expected=len(ROUTERS),
                paths_skipped=(len(ROUTERS)-len(interfaces))*len(NETWORKS),
                paths_verified=verified, paths_expected=len(ROUTERS)*len(NETWORKS),
                reasons=dict(reasons))
