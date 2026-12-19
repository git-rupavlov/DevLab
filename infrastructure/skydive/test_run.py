import json
import unittest
from unittest.mock import patch
import run


class Readiness(unittest.TestCase):
    def result(self, domains, edges, smoke=False):
        nodes=[{'Metadata':{'Type':'host','Name':'demo'}}]
        nodes += [{'Metadata':{'Type':'libvirt','Name':n}} for n in domains]
        links=[{'Metadata':{'RelationType':t}} for t in edges]
        with patch.object(run,'get',return_value=(200,json.dumps(dict(Nodes=nodes,Edges=links)))):
            return run.health('test',{'vm1','vm2'},smoke)[0]

    def test_host_only(self):
        self.assertTrue(self.result([],[],True))
        self.assertFalse(self.result([],[]))

    def test_no_tap_edges(self):
        self.assertFalse(self.result(['vm1','vm2'],['ownership']))

    def test_missing_domain(self):
        self.assertFalse(self.result(['vm1'],['vlayer2']))

    def test_guest_link(self):
        self.assertTrue(self.result(['vm1','vm2'],['vlayer2']))

    def test_no_root(self):
        with patch.object(run.os,'geteuid',return_value=0):
            with self.assertRaises(ValueError):
                run.preflight(True)

    def test_inventory_without_viewer(self):
        with patch.object(run.os, 'geteuid', return_value=1000), \
             patch.object(run.os, 'umask'), \
             patch.object(run, 'libvirt_connection', return_value=('sock', set())), \
             patch.object(run.audit, 'inventory', return_value={}) as inventory, \
             patch.object(run, 'binary') as binary, patch('builtins.print'):
            run.run(run.argparse.Namespace(inventory=True))
            inventory.assert_called_once_with('sock', set())
            binary.assert_not_called()
