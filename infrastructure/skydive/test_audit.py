import json
import subprocess
import unittest
from unittest.mock import patch
import audit


class AuditTest(unittest.TestCase):
    def setUp(self):
        self.graph = {'Nodes':[], 'Edges':[]}
        self.links = []
        self.xml = {}
        def node(kind,name):
            self.graph['Nodes'].append(dict(ID=name,Metadata=dict(Name=name,Type=kind)))
        def edge(rel,a,b):
            self.graph['Edges'].append(dict(Parent=a,Child=b,Metadata=dict(RelationType=rel)))
        for j,net in enumerate(audit.NETWORKS):
            bridge = f'br{j}'
            self.xml[net] = f'<network><bridge name="{bridge}"/></network>'
            self.links.append(dict(ifname=bridge,linkinfo=dict(info_kind='bridge')))
            node('bridge',bridge)
        for i,vm in enumerate(audit.ROUTERS):
            node('libvirt',vm)
            nics=[]
            for j,net in enumerate(audit.NETWORKS):
                tap,br=f'vnet{4*i+j}',f'br{j}'
                source=f'network="{net}"' if i else f'bridge="{br}"'
                nics.append(f'<interface><source {source}/><target dev="{tap}"/></interface>')
                self.links.append(dict(ifname=tap,master=br))
                node('tun',tap)
                edge('vlayer2',tap,vm)
                edge('layer2',br,tap)
            self.xml[vm] = '<domain id="8"><devices>'+''.join(nics)+'</devices></domain>'

    def result(self):
        def fake(cmd,**kwargs):
            if cmd[0]=='virsh':
                self.assertEqual(cmd[1],'--readonly')
                self.assertIn(cmd[4],('net-dumpxml','dumpxml'))
                output=self.xml[cmd[-1]]
            else:
                self.assertEqual(cmd,['ip','-j','-d','link','show'])
                output=json.dumps(self.links)
            return subprocess.CompletedProcess(cmd,0,stdout=output.encode())
        with patch.object(audit.subprocess,'run',fake):
            return audit.compare(self.graph,*audit.inspect_host('/fake/test-ro'))

    def test_complete(self):
        r=self.result()
        self.assertEqual((r['result'],r['paths_verified'],r['routers_complete']),('PASS',40,10))

    def test_swapped_edges(self):
        a,b=self.graph['Edges'][1],self.graph['Edges'][3]
        a['Parent'],b['Parent']=b['Parent'],a['Parent']
        r=self.result()
        self.assertEqual((r['result'],r['paths_verified']),('PARTIAL',38))
        self.assertNotIn('vnet',json.dumps(r))

    def test_wrong_master(self):
        self.links[-1]['master']='br0'
        self.assertEqual(self.result()['paths_verified'],39)

    def test_stopped(self):
        self.xml[audit.ROUTERS[0]]='<domain/>'
        self.assertEqual(self.result()['paths_verified'],36)

    def test_missing_node(self):
        self.graph['Nodes'].pop()
        self.assertEqual(self.result()['paths_verified'],39)

    def test_empty(self):
        self.graph={}
        self.assertEqual(self.result()['result'],'PARTIAL')

    def test_inactive_is_not_a_missing_network(self):
        for vm in audit.ROUTERS:
            self.xml[vm] = '<domain/>'
        r = self.result()
        self.assertEqual(r['reasons'], {'inactive_router': 10})
        self.assertEqual((r['result'], r['paths_skipped'], r['paths_verified']),
                         ('PARTIAL', 40, 0))

    def test_saved_layout(self):
        def fake(cmd, **kwargs):
            self.assertEqual(cmd[:2], ['virsh', '--readonly'])
            self.assertEqual(cmd[-1], '--inactive')
            name = cmd[-2]
            if name == audit.ROUTERS[-1]:
                raise subprocess.TimeoutExpired(cmd, 10)
            xml = self.xml[name].replace(' id="8"', '')
            if name == audit.ROUTERS[1]:
                xml = xml.replace('kvm-mgmt', 'private-other')
            return subprocess.CompletedProcess(cmd, 0, stdout=xml.encode())
        with patch.object(audit.subprocess, 'run', fake):
            r = audit.inventory('/fake/test-ro', set())
        self.assertEqual((r['active_at_start'], r['definitions_unavailable']), (0, 1))
        self.assertEqual(r['layout_matches'], 8)
        self.assertEqual(r['unique_attachments']['kvm-mgmt'], 8)
        self.assertEqual(r['unique_attachments']['kvm-hnet'], 9)
        self.assertNotIn('private-other', json.dumps(r))
