# Native Bambu Studio projects

The helper was exercised with Bambu Studio 02.08.02.60 on Windows. Other versions
and platforms need their own checks. Inspect installed CLI help before relying
on options or result schemas.

## Workflow

Identify the executable and user-selected printer/process/filament profiles.
Export natively with complete profiles. Reload and slice the exported project
without external profiles: otherwise they can hide invalid embedded settings.
Inspect warnings, preview, layers, and reimported geometry; record the evidence.

For a single-material STL:

```sh
python scripts/bambu_project.py part.stl part_bambu.3mf \
  --bambu "/path/to/bambu-studio" \
  --machine machine.json --process process.json --filament filament.json \
  --support-free
```

Resolve scripts from this skill's directory. On PowerShell, use one line or its
native continuation syntax. Discover the executable's actual path. Use the
executable, not a Python-hosted DLL entry point: resource lookup can resolve to
Python's directory and break thumbnails. Wait for completion before inspecting
output files.

The helper uses `--load-settings`, `--load-filaments`, `--arrange`, and
`--export-3mf`; then `--slice 0` in a fresh temporary directory. It rejects missing
results, failed/empty plates, warnings, structural changes, and support toolpaths
when support-free was requested. It preserves an existing destination on
validation failure. Diagnose warnings instead of automatically suppressing them.

## Complete profiles

The helper requires resolved JSON objects; it rejects nonempty `inherits` or
`include`. Vendor leaf profiles often inherit files and are not complete alone.
Export complete settings with the installed slicer's supported facilities, or
resolve its installed profile graph explicitly: parent first, ordered includes,
then child overrides. Detect cycles and missing/ambiguous references. Inspect
the resulting machine and material selection before using it.

Keep machine, process, and filament profiles separate. Do not copy vendor
profiles into the public skill, or export account/cloud device configuration.
`--support-free` sets `enable_support=0` in a temporary process profile; it does
not change saved presets.

## Evidence and limitations

The output's `.validation.json` binds evidence to SHA-256 hashes and distinguishes
CLI reload/slicing from GUI opening and physical printing. Record the installed
version alongside it. Inspect the native thumbnail and affected layers.

The helper checks solid count, normals, volume, triangle count, and unchanged Z
height. Arrangement can rotate XY. It does not prove pointwise equivalence or
absence of self-intersections; add model-specific checks when necessary.

For multicolor assemblies, multiple materials, custom plate layouts, or incompatible
profiles, use the corresponding native workflow. Do not patch guessed settings
or label generic 3MF as verified. If a version-specific repair requires patching,
finish with native re-export and a fresh reload/slice of the final file.

[Bambu Studio source](https://github.com/bambulab/BambuStudio) is the official
implementation reference; installed CLI help establishes locally supported flags.
