# Printable Design

Turn dimensions, sketches, or reference photos into editable 3D-printable models.
The skill guides an agent through dimension checks, parametric modeling, actual
geometry previews, STL validation, and native slicer verification when available.

## Install and use

```sh
npx skills add MarkVDD/skills --skill printable-design
```

For an agent that supports explicit skill invocation:

```text
Use $printable-design to create a desk tray with four equal compartments.
Outside dimensions: 160 x 100 mm. Internal depth: 18 mm.
Use a 2 mm base and walls. Keep the dimensions parameterized.
Deliver editable source, STL, and a native Bambu project if available.
Show the actual geometry and explain which checks passed.
```

You can also request fitted boxes, holders, inserts, or revisions to existing
models. Supply dimensions and fit constraints; photos help establish shape but
do not reliably establish scale.

## Requirements

The agent needs access to local files and executable modeling tools. Use a CAD
application, OpenSCAD, or a procedural solid kernel appropriate to the requested
source format. The Python helpers below validate and render geometry; they do
not replace a modeling backend.

Python 3.12 is the tested runtime. From a repository checkout, create an environment
and install the helper dependencies without changing system packages:

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r skills/printable-design/requirements.txt
```

**macOS or Linux**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r skills/printable-design/requirements.txt
```

In the commands below, use your environment's Python executable. If the skill was
installed by an agent tool, resolve the scripts relative to its installed folder.

## Helpers

Validate a mesh with dimensions in millimetres, ordered X/Y/Z:

```sh
python skills/printable-design/scripts/validate_mesh.py part.stl --expected-size 160 100 20 --on-bed --report mesh-validation.json
```

The report checks watertightness, normals, positive component volumes, face/edge
structure, and the expected number of connected solids. `--on-bed` checks that
the lowest Z coordinate is approximately zero; it does not measure contact area
or prove every component is supported. Use `--expected-solids` for intentional
multiple components and `--tolerance` for the dimensional tolerance in millimetres.

Render an exported STL or 3MF with a software depth buffer:

```sh
python skills/printable-design/scripts/render_mesh.py part.stl preview.png
```

Export a single-material STL using an installed Bambu Studio executable and
complete, user-selected printer/process/filament profiles:

```sh
python skills/printable-design/scripts/bambu_project.py part.stl part_bambu.3mf --bambu /path/to/bambu-studio --machine machine.json --process process.json --filament filament.json --support-free
```

Quote paths containing spaces. The exporter rejects inherited/incomplete profile
files, reloads the exported project without external settings, slices it, and writes
`part_bambu.validation.json` with file hashes and results. It requires explicit
`--overwrite` to replace an existing destination. See the
[Bambu reference](references/bambu-studio.md) for profile preparation and limits.

## Validation and limitations

Run the regression suite from a checkout after installing the dependencies:

```sh
python -m unittest discover -s tests -v
```

Tests cover broken meshes, inverted normals, scale errors, unintended components,
scene instances, and missing or failed slice evidence. Native Bambu export has
been exercised with version 02.08.02.60 on Windows. Other native slicer versions
and operating systems require their own integration checks.

Mesh checks do not establish minimum wall thickness, cavity dimensions, absence
of self-intersections, fit, or physical print success. These require model-specific
checks and, where relevant, a physical test. A generic 3MF is a geometry container;
it is not automatically a valid Bambu project. A rendered preview is not a print photo.

The workflow is defined in [SKILL.md](SKILL.md); design-specific guidance lives in
[modeling.md](references/modeling.md). The repository's MIT license covers its
instructions and helpers, not an automatic license assignment for independent
models created with them.
