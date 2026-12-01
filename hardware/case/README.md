# Case

An open printed tray. The faceplate is its lid: four M3 screws through the panel's
corner holes into inserts in the 6mm walls. The main board has no mounting holes: it hangs
from the six pot nuts and the five 3.5mm jack nuts (design-state "Panel mounting").

| file | what |
|---|---|
| `mkcase.py` | reads both `.kicad_pcb` files and `kicad/tools/place.py`, writes `case-params.scad`, and fails if the fit is off |
| `case-params.scad` | **generated**: faceplate outline, panel screws, board outline and tab, every jack's x |
| `case.scad` | the model. Hole profiles and heights, each with the doc or drawing it came from |
| `vuulgaris-case.stl` | the export JLC3DP quoted |

Rebuild after any change to either board's outline, the jacks, or `place.py`'s transform:

```bash
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3 hardware/case/mkcase.py
```

```bash
cd hardware/case && openscad -o vuulgaris-case.stl case.scad
```

`mkcase.py` checks: faceplate 298.29 x 137.81; board top edge 1mm inside the jack wall; the
USB-C tab flush with the wall's outer face; 6mm of air behind the board (the slide travel);
the board centred left-right; nine jacks, all on the bottom side; every panel screw over a
wall.

## The stack (z up from the case bottom)

| | z | source |
|---|---|---|
| floor | 0 - 3 | assumption |
| air under the main board | 3 - 18 | faceplate README, J12: ~15mm for the header, plug and ribbon |
| jack axes | 11.5 | both drawings: barrel axis 6.5 from the seating plane; jacks are on the board's bottom side |
| main board | 18 - 19.6 | |
| faceplate underside = wall top | 29.6 | faceplate README s2: 10mm board top to faceplate |

## Holes

| | profile, from the outer face in | source |
|---|---|---|
| J2-J6, PJ-376 | 11.5 pocket 3.0 deep, 6.2 through, 7.6 for the last 1.4 | design-state "Enclosure TODO". The TODO named J2-J5; J6 is the same part, so it gets the pocket too |
| J7-J10, PJ-603 | 10.5 for 4.2, then 12.2 | design-state, PCB-held 1/4" jacks |
| J11 tab | 13.5 x 5.5 slot | design-state "The USB-C sits on a tab" |
| Patch SM USB-C | 14 wide window, right wall, open to the faceplate | pin-allocation.md: pcb (282.5, 85.2). **Its height on the module is not drawn anywhere here, so the window runs from just above the board to the faceplate. Check it with a real cable.** |
| panel screws | 3.6 x 5.0 | JLC3DP's M3*4*3 insert. Their default M3*5.8 wants 7.0 deep, which at the front-right screw comes within 0.3mm of the J11 slot |

## Printing it

JLC3DP instant quote, 2026-11-29, 251.86 cm3:

| | per case |
|---|---|
| 9600 resin, white, sanded | $24.18 (same each at 50) |
| the same with 4 fitted M3*4*3 inserts | $26.29, needs a 2D drawing of the hole positions |
| Imagine Black resin | $45.35 on a 40%-off promo, list $69.47 |
| Black Resin | $62.92 |
| FDM ABS, black | $78.32 |
| MJF PA12 nylon, dyed black | $97.47 |

Shipping to the US, JLC adds 40% duty on 3D prints at checkout: $26.29 lands at $36.81.

9600 resin's heat deflection is 56C and it yellows in UV: indoor, away from a sunny window.

In-house FDM: ~197g of PETG, ~$4.53 a case with inserts, ~10 hours. **It needs a 300 x 300
bed**: 298.4 x 137.9 does not fit 256 x 256 (Bambu A1/P1/X1) or 250 x 220 at any angle.

## Not done

- Nothing has been printed or test-fitted.
- No feet, no vents. The DKM10E-12 is 87% efficient at 10W, so about 1.3W of heat at full load.
- Horizontal holes are round. On FDM, a teardrop top on the 10.5 and 12.2 bores would print cleaner.
