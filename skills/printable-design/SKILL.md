---
name: printable-design
description: Create or revise functional 3D-printable parts from dimensions or references. Deliver parametric source, validated STL, actual-geometry previews, and verified slicer projects when requested. Use for physical parts rather than image-only concepts.
---

# Printable Design

Produce editable geometry that matches the intended physical part. Use the user's
dimensions as acceptance criteria and validate the exported files themselves.

## 1. Define the part

Inspect references and existing source. Record units, overall dimensions, usable
space, wall/base thicknesses, part count, mating surfaces, and print orientation.
Use photos to interpret shape; derive scale from supplied measurements.

Resolve dimensions that affect fit or change the design. For containers,
`overall height = base thickness + internal depth`. State whether clearance is
per side or total. Preserve decisions already made and honor any requested
confirmation of provisional measurements. Work on a dimensioned draft while a
necessary answer is pending.

Before modeling, the dimensions must be internally consistent and each requested
feature must have a checkable outcome. Printer-specific claims additionally need
the intended process, usable bed, nozzle, material, and profile.

## 2. Build and inspect

Use the requested source format and an available modeling backend. Prefer a CAD
solid model for precise fits and fillets, constructive modeling for parameterized
primitives, or a robust mesh kernel for procedural geometry. Explain the source
format accurately: a Python mesh generator is not a CAD feature tree or STEP file.

For containers, fits, multiple parts, or support-free orientation, read
[modeling.md](references/modeling.md). It covers the checks specific to those cases.

Keep independent dimensions named and derive dependent geometry from them.
Assert valid parameter ranges. When promising adjustability, rebuild one plausible
parameter change to check that dependent dimensions update; restore the requested
values for delivery. Preserve existing source and unrelated edits when revising.

Inspect the solid before export. Check cavities, thickness, intersections, contact
surfaces, and print orientation against the dimensions established above.

## 3. Check the deliverables

Export in explicit units, reimport, and compare X/Y/Z bounds and intended component
count. For STL, record the intended unit because the format does not encode it.
Run `scripts/validate_mesh.py` for structural checks; use its `--help` for options.
Resolve helper paths from this skill's directory. Setup and examples are in
[README.md](README.md).

Structural validity is one check. Verify internal dimensions, clearances, minimum
thickness, and unintended intersections with the model's geometry tools. Repair
the source when checks fail, then re-export and repeat the affected checks.

Render the reimported geometry using CAD, the slicer, or `scripts/render_mesh.py`.
Inspect views that expose the relevant interiors, underside, and mating parts.
Label renders as previews; physical test claims require physical evidence.

If a Bambu project is requested, read [bambu-studio.md](references/bambu-studio.md).
Use the native exporter, then reload the final file without external settings and
verify opening or slicing. The bundled Bambu helper supports single-material STL;
use the appropriate native workflow for multipart or multicolor assemblies.
If the requested tool is unavailable, finish independent deliverables and identify
the exact unverified format or check.

## 4. Deliver with evidence

Show the actual geometry and final external/internal dimensions, including local
reductions from fillets or clearance. Complete any outstanding requested confirmation.

Include the editable source, dependencies and build command, requested export
files, and concise printing notes. Keep the source and exports at the same final
parameter values. Bind validation results to those files, using hashes when available.
Report mesh checks, slicer version/profiles/results, and physical testing separately.
Describe unresolved limits explicitly.

Keep task artifacts in their project directory. Share only the files needed for
the requested handoff, after checking them for personal paths and account data.
Publishing files or sending a print job requires authorization for that action.
