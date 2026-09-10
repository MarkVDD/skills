import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/printable-design/scripts'))
from validate_mesh import inspect_mesh


class MeshChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'part.stl'
        self.box = trimesh.creation.box([10, 20, 4])
        self.box.apply_translation([0, 0, 2])

    def check_mesh(self, mesh, **kwargs):
        mesh.export(self.path)
        return inspect_mesh(self.path, **kwargs)

    def test_valid_solid_on_bed(self):
        r = self.check_mesh(self.box, expected_size=[10, 20, 4], on_bed=True)
        self.assertTrue(r['passed'])
        self.assertEqual(r['connected_solids'], 1)
        self.assertEqual(len(r['sha256']), 64)

    def test_missing_face(self):
        self.box.update_faces(np.arange(len(self.box.faces)-1))
        self.assertFalse(self.check_mesh(self.box)['passed'])

    def test_inverted_normals(self):
        self.box.invert()
        self.assertFalse(self.check_mesh(self.box)['passed'])

    def test_wrong_units(self):
        self.box.apply_scale(25.4)
        self.assertFalse(self.check_mesh(self.box, expected_size=[10, 20, 4])['passed'])

    def test_two_unintended_solids(self):
        other = self.box.copy()
        other.apply_translation([30, 0, 0])
        assembly = trimesh.util.concatenate([self.box, other])
        self.assertFalse(self.check_mesh(assembly)['passed'])
        self.assertTrue(self.check_mesh(assembly, expected_solids=2)['passed'])

    def test_floating_part(self):
        self.box.apply_translation([0, 0, 1])
        self.assertFalse(self.check_mesh(self.box, on_bed=True)['passed'])

    def test_scene_instances_are_counted(self):
        scene = trimesh.Scene()
        scene.add_geometry(self.box, node_name='first')
        scene.add_geometry(self.box, node_name='second', transform=trimesh.transformations.translation_matrix([30, 0, 0]))
        self.path = self.path.with_suffix('.3mf')
        scene.export(self.path)
        r = inspect_mesh(self.path, expected_solids=2, expected_size=[40, 20, 4])
        self.assertTrue(r['passed'])


if __name__ == '__main__':
    unittest.main()
