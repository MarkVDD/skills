# Modeling and dimensional checks

Read for containers, mating parts, or multicolor solids. Numbers illustrate
calculations; they are not defaults for every design.

## Containers

```text
external width = 2 * outer wall + lanes * clear lane width
                 + (lanes - 1) * divider thickness
clear length = external length - 2 * end wall
overall height = base thickness + internal depth
```

For full-length lanes, check a horizontal section above floor fillets for one
outer boundary and the requested number of cavities. Check that every cavity
reaches the intended end walls. A section through the base should be solid;
probe internal dimensions and wall thicknesses in the source kernel.
The external bounding box alone cannot verify a compartment layout.

State how fillets change usable space. A floor fillet of radius r reduces the
flat floor's length and width by 2r, with rounded corners. Upper rounds can widen
the mouth locally. Nominal wall thickness applies away from
rounds and corner transitions. Choose corner radii together so rounding does not
unintentionally thin the outer wall.

## Lids and mating parts

Track assembled and print orientations separately. Specify clearance per side
versus total. Check assembled interference volumes and intended ledge overlap
or engagement. Shared boundaries can be intentional; unintended overlapping
volumes are not a substitute for fit. For friction, snap, press, or sliding fits,
use a fit coupon when necessary and obtain measured feedback rather than promise
a universal tolerance.

## Multicolor

Preview colors do not establish filament assignments. Keep decorations as named
parts of one assembly where appropriate. Verify part count, filament slots,
placement, and contact between parts. Do not independently drop raised details
to the bed. Offer a combined single-material STL when useful.

The Bambu helper handles single-material STL only. For multipart projects use the
slicer's native assembly workflow and verify assignments after reloading and
slicing; do not flatten parts to fit the helper.

## Orientation

The flat underside should sit at Z=0. Inspect downward-facing features, bridges,
thin walls, first-layer contact, and enclosed voids. Outside bottom rounds can
reduce bed contact; preserve a flat base when requested. Small inward cleaning
fillets differ from large unsupported outer rounds.

Use several actual-mesh views when a single perspective hides features. Inspect
sliced bottom layers, thin dividers, top edges, bridges, and supports. Disabled
supports alone do not prove support-free printability. Record material, nozzle,
layer height, and bed assumptions with slicer estimates.
