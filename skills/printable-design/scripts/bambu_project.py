"""Export and reload/slice a single-material STL using native Bambu Studio.

Requires explicit, fully resolved machine/process/filament JSON profiles. Never
sends a print job. Leaves an existing destination intact unless validation passes.
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

import numpy as np
from validate_mesh import inspect_mesh, load_mesh


def read_profile(path):
    data = json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(data, dict) or data.get('inherits') or data.get('include'):
        raise ValueError(f'{path.name}: supply a fully resolved profile, without inherits/include')
    return data


def check_slice(result, support_free=False):
    if result.get('return_code') != 0 or not result.get('sliced_plates'):
        raise ValueError('Slicer result did not report a successful plate')
    for plate in result['sliced_plates']:
        if plate.get('warning_message'):
            raise ValueError(f"Slicing warning requires review: {plate['warning_message']}")
        if not plate.get('objects') or not plate.get('filaments'):
            raise ValueError('Slicer returned an empty plate')
        if support_free and not plate.get('feature_type_times'):
            raise ValueError('Missing toolpath feature evidence for support-free validation')
        if support_free and any('support' in key.lower() and value > 0
                                for key, value in plate.get('feature_type_times', {}).items()):
            raise ValueError('Support toolpaths found')


def build(args):
    source = args.input.resolve()
    destination = args.output.resolve()
    if source.suffix.lower() != '.stl' or destination.suffix.lower() != '.3mf':
        raise ValueError('This helper accepts a single-material STL and outputs native .3mf')
    if destination.exists() and not args.overwrite:
        raise ValueError('Destination exists; choose a new path or explicitly pass --overwrite')
    source_report = inspect_mesh(source, expected_solids=args.expected_solids, on_bed=True)
    if not source_report['passed']:
        raise ValueError('Source mesh checks failed: ' + json.dumps(source_report['checks']))
    profiles = {kind: read_profile(getattr(args, kind).resolve()) for kind in ('machine', 'process', 'filament')}
    if args.support_free:
        profiles['process']['enable_support'] = '0'
    destination.parent.mkdir(parents=True, exist_ok=True)
    # Fresh directory prevents an old result.json from making a failed run pass.
    with tempfile.TemporaryDirectory(prefix='bambu-verify-', dir=destination.parent) as temp:
        work = Path(temp)
        for kind, profile in profiles.items():
            (work / (kind + '.json')).write_text(json.dumps(profile), encoding='utf-8')

        def run(*options):
            result = subprocess.run([str(args.bambu.resolve()), *map(str, options)],
                                    cwd=work, capture_output=True, text=True,
                                    errors='replace', timeout=args.timeout)
            if result.returncode:
                raise RuntimeError(f'Bambu exited {result.returncode}: {result.stderr[-3000:]} {result.stdout[-3000:]}')

        candidate = work / 'candidate.3mf'
        run('--load-settings', str(work/'machine.json')+';'+str(work/'process.json'),
            '--load-filaments', work/'filament.json', '--arrange', '1',
            '--export-3mf', candidate, source)
        if not candidate.is_file():
            raise RuntimeError('Native exporter produced no project')
        with zipfile.ZipFile(candidate) as archive:
            config = json.loads(archive.read('Metadata/project_settings.config'))
            if not config.get('printer_settings_id') or not config.get('filament_settings_id'):
                raise ValueError('Missing embedded printer or filament configuration')
            if args.support_free and str(config.get('enable_support')).lower() not in ('0', 'false'):
                raise ValueError('Embedded configuration still enables supports')
        # No external profile arguments here: test the embedded project itself.
        run('--slice', '0', '--outputdir', work, candidate)
        result = json.loads((work/'result.json').read_text(encoding='utf-8'))
        check_slice(result, args.support_free)
        exported = inspect_mesh(candidate, expected_solids=args.expected_solids, on_bed=True)
        if not exported['passed']:
            raise ValueError('Reimported 3MF failed mesh checks')
        before, after = load_mesh(source), load_mesh(candidate)
        if not np.isclose(before.volume, after.volume, rtol=1e-5):
            raise ValueError('Native export changed mesh volume')
        # Arrangement may rotate XY. Z height must be preserved independently.
        if not np.isclose(before.extents[2], after.extents[2], atol=0.01, rtol=0):
            raise ValueError('Native export changed the print height')
        if len(before.faces) != len(after.faces):
            raise ValueError('Native export changed triangle count; inspect the conversion')
        report = {
            'passed': True, 'native_export': True, 'reloaded_and_sliced': True,
            'external_profiles_on_reload': False, 'support_free_requested': args.support_free,
            'input_sha256': source_report['sha256'],
            'output_sha256': hashlib.sha256(candidate.read_bytes()).hexdigest(),
            'printer': config.get('printer_settings_id'),
            'process': config.get('print_settings_id'), 'filament': config.get('filament_settings_id'),
            'mesh': exported, 'slice_result': result,
            'gui_open_tested': False, 'physical_print_tested': False,
        }
        shutil.copyfile(candidate, destination)
        destination.with_suffix('.validation.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
        return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('output', type=Path)
    for name in ('bambu', 'machine', 'process', 'filament'):
        parser.add_argument('--'+name, type=Path, required=True)
    parser.add_argument('--expected-solids', type=int, default=1)
    parser.add_argument('--timeout', type=int, default=180, help='Maximum seconds per Bambu invocation')
    parser.add_argument('--support-free', action='store_true')
    parser.add_argument('--overwrite', action='store_true')
    args = parser.parse_args()
    try:
        report = build(args)
    except Exception as exc:
        print(json.dumps({'passed': False, 'error': str(exc)}, indent=2))
        return 1
    print(json.dumps({'passed': True, 'output': str(args.output), 'printer': report['printer']}, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
