# MilkConduct: 3D-printable parts

Cup holder that keeps both probes at a fixed depth.

**Status:** CAD available: drafted in OpenSCAD and rendered to STL. Not sliced, printed or fit-checked.

Source: `cup_holder.scad` (OpenSCAD 2021.01 or later). Board and sensor sizes are nominal: measure yours and edit the source before printing.

| File | Size X × Y × Z (mm) | Solid volume, before (cm³) | Revision 3 (cm³) | Saved |
|---|---|---|---|---|
| `stl/cup_holder.stl` | 68 × 68 × 4 | 13.6 | 9.6 | 29% |

**Revision 3 (2026-12-18):** a closed 2.4 mm web with a 4 mm rim, a 4 mm collar round both probe holes and four rounded ribs, instead of a solid 4 mm disc; chamfered bed edge and softened top edges. The diameter, both probe holes, their spacing and the 4 mm grip length that sets the probe depth are unchanged, and the underside is still flat. Volumes are solid volumes; actual filament depends on infill. Checks: `parts_check.json` with the Oasis parts checker (`tools/parts_check/parts_check.py` in the oasisagritech-site repo).

3D view: https://oasisagritech.org/designs/milkconduct/

Licence: CERN-OHL-P-2.0 (hardware).
