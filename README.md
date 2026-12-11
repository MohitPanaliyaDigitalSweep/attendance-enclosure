# Attendance enclosure

`enclosure.forma` is the master script (base + lid + fit-reference parts).
`_print.forma`, `_base.forma` and `_lid.forma` are generated variants that delete the
reference parts (and the other printed part) for the print-only exports.

Assumptions:
- Ø2.6 M3 pilot holes run through the bosses and the floor; tap/drill to size after printing.
- Lid screws are M3.2 clearance through the Ø8 corner pillars and Ø3.4 through the lid.
- Reference R307 box keeps the exact 45 x 20 x 23 envelope but has small side/end notches
  so it clears the 2 mm guide rails and back stop; the sloped window is not modeled.
- STL coordinates are millimetres (STL has no unit field); the 3MF declares millimeter units.
- The only critique finding is the lid's inherent 30:1 thin-plate aspect ratio.

Exports (from this folder):
```
npx -y forma-3d eval --strict --critique --scene --out assembly.glb --render preview.png --draw blueprint.svg enclosure.forma
npx -y forma-3d eval --strict --scene --out enclosure_print.3mf _print.forma
npx -y forma-3d eval --strict --scene --out base.stl _base.forma
npx -y forma-3d eval --strict --scene --out lid.stl _lid.forma
```
