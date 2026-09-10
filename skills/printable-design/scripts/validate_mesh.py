"""Read-only mesh checks. Coordinates and expected sizes are millimetres.

Merges coincident vertices on import (needed for STL triangle soup); never fills
holes, changes scale, or fixes normals. This is not a self-intersection, minimum
wall-thickness, fit, overhang, or physical-print test.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import trimesh


def load_mesh(path):
    scene = trimesh.load_scene(path, process=True)
    if not scene.geometry:
        raise ValueError('No mesh geometry found')
    # Bake every scene instance and transform, including repeated geometry.
    mesh = scene.to_geometry()
    if not isinstance(mesh, trimesh.Trimesh) or not len(mesh.faces):
        raise ValueError('Expected nonempty triangle mesh geometry')
    mesh.merge_vertices()
    return mesh


def inspect_mesh(path, expected_size=None, expected_solids=1, on_bed=False, tolerance=0.01):
    if expected_solids < 1 or tolerance <= 0 or not np.isfinite(tolerance):
        raise ValueError('Expected solids and tolerance must be positive')
    if expected_size is not None and (len(expected_size) != 3 or
            not np.all(np.isfinite(expected_size)) or np.any(np.array(expected_size) <= 0)):
        raise ValueError('Expected size must contain three positive finite dimensions')
    path = Path(path)
    mesh = load_mesh(path)
    if not np.isfinite(mesh.vertices).all():
        raise ValueError('Non-finite vertex coordinates')
    components = mesh.split(only_watertight=False)
    edge_counts = np.bincount(mesh.edges_unique_inverse)
    checks = {
        'watertight': bool(mesh.is_watertight),
        'consistent_normals': bool(mesh.is_winding_consistent),
        'positive_volume_per_component': all(bool(p.is_volume) for p in components),
        'two_faces_per_edge': bool(np.all(edge_counts == 2)),
        'nondegenerate_faces': bool(np.all(mesh.nondegenerate_faces())),
        'expected_solid_count': len(components) == expected_solids,
    }
    if expected_size is not None:
        checks['expected_size'] = bool(np.allclose(mesh.extents, expected_size, atol=tolerance, rtol=0))
    if on_bed:
        checks['on_bed'] = bool(abs(mesh.bounds[0, 2]) <= tolerance)
    return {
        'file': path.name, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
        'passed': all(checks.values()), 'checks': checks,
        'bounds_mm': mesh.bounds.tolist(), 'size_xyz_mm': mesh.extents.tolist(),
        'connected_solids': len(components), 'triangles': len(mesh.faces),
        'volume_mm3': float(mesh.volume), 'tolerance_mm': tolerance,
        'not_checked': ['self_intersections', 'minimum_wall_thickness', 'cavity_dimensions',
                        'part_fit', 'overhangs', 'slicing', 'physical_printing'],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('--expected-size', nargs=3, type=float, metavar=('X', 'Y', 'Z'))
    parser.add_argument('--expected-solids', type=int, default=1)
    parser.add_argument('--on-bed', action='store_true')
    parser.add_argument('--tolerance', type=float, default=0.01)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    if args.report and args.report.resolve() == args.input.resolve():
        parser.error('Report must not overwrite the input mesh')
    try:
        report = inspect_mesh(args.input, args.expected_size, args.expected_solids, args.on_bed, args.tolerance)
    except Exception as exc:
        report = {'passed': False, 'error': str(exc)}
    content = json.dumps(report, indent=2, allow_nan=False)
    if args.report:
        args.report.write_text(content + '\n', encoding='utf-8')
    print(content)
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
