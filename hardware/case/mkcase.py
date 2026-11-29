#!/usr/bin/env python3
"""Write case-params.scad from the two boards, and check the fit.

Run with KiCad's Python (it needs pcbnew):

    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3 hardware/case/mkcase.py

Everything the case takes from a board is read here, never transcribed: the
faceplate outline and its four panel screws, the main board outline and its USB-C
tab, and the x of every jack. The board -> panel transform is read out of
kicad/tools/place.py, so the case moves when the placement does.

Panel frame: KiCad's, origin at the faceplate's top-left corner, x right, y down
toward the back. The jack wall is the TOP edge (panel y 0..6). case.scad flips y
so the model is not mirrored.
"""
import os, re, sys
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.dirname(HERE)
MAIN = f"{HW}/kicad/vuulgaris.kicad_pcb"
FACE = f"{HW}/faceplate/vuulgaris-faceplate.kicad_pcb"
PLACE = f"{HW}/kicad/tools/place.py"
OUT = f"{HERE}/case-params.scad"

# --- the transform, from place.py ---
src = open(PLACE).read()
ORG = tuple(float(v) for v in re.search(r"^ORG = \(([\d.]+), ([\d.]+)\)", src, re.M).groups())
OX, OY = (float(v) for v in re.search(r"^OX, OY = ([\d.]+), ([\d.]+)", src, re.M).groups())
def to_panel(x, y):
    return (x - ORG[0] + OX, y - ORG[1] + OY)

mm = pcbnew.ToMM

def edge_points(board):
    """Endpoints of every Edge.Cuts segment and arc; circles come back separately."""
    pts, circles = [], []
    for d in board.GetDrawings():
        if d.GetLayer() != pcbnew.Edge_Cuts:
            continue
        s = d.GetShape()
        if s == pcbnew.SHAPE_T_CIRCLE:
            c = d.GetCenter()
            circles.append((mm(c.x), mm(c.y), mm(d.GetRadius())))
        elif s in (pcbnew.SHAPE_T_SEGMENT, pcbnew.SHAPE_T_ARC):
            for p in (d.GetStart(), d.GetEnd()):
                pts.append((mm(p.x), mm(p.y)))
        else:
            sys.exit(f"unexpected Edge.Cuts shape {s}")
    return pts, circles

def segments(board):
    out = []
    for d in board.GetDrawings():
        if d.GetLayer() == pcbnew.Edge_Cuts and d.GetShape() == pcbnew.SHAPE_T_SEGMENT:
            a, b = d.GetStart(), d.GetEnd()
            out.append((mm(a.x), mm(a.y), mm(b.x), mm(b.y)))
    return out

# --- faceplate: outline and panel screws ---
fb = pcbnew.LoadBoard(FACE)
pts, circles = edge_points(fb)
fx0, fy0 = min(p[0] for p in pts), min(p[1] for p in pts)
W = max(p[0] for p in pts) - fx0
D = max(p[1] for p in pts) - fy0
screws = sorted((round(cx - fx0, 3), round(cy - fy0, 3)) for cx, cy, r in circles if abs(r - 1.7) < 0.01)
if len(screws) != 4:
    sys.exit(f"expected 4 panel-screw holes (r 1.7) on the faceplate, found {len(screws)}")

# --- main board: outline, tab, jacks ---
mb = pcbnew.LoadBoard(MAIN)
pts, _ = edge_points(mb)
bx0, by0 = min(p[0] for p in pts), min(p[1] for p in pts)
bx1, by1 = max(p[0] for p in pts), max(p[1] for p in pts)
# The tab is the outline's lowest y; the main top edge is the long horizontal run below it.
horiz = [(min(a, c), max(a, c), b) for a, b, c, d in segments(mb) if abs(b - d) < 1e-6]
tab = [h for h in horiz if abs(h[2] - by0) < 1e-6]
top = [h for h in horiz if h[2] > by0 + 1e-6 and h[2] < by0 + 20 and h[1] - h[0] > 50]
if len(tab) != 1 or not top:
    sys.exit(f"could not find the tab ({tab}) or the top edge ({top})")
tab_x0, tab_x1 = tab[0][0], tab[0][1]
top_y = top[0][2]

jacks, usbc = [], None
for f in mb.GetFootprints():
    ref, fpn = f.GetReference(), f.GetFPIDAsString().split(":")[-1]
    p = f.GetPosition()
    if "PJ-376" in fpn or "PJ-603" in fpn:
        if not f.IsFlipped():
            sys.exit(f"{ref} is on the top side: case.scad puts the jack axes below the board")
        jacks.append((ref, "PJ-603" if "PJ-603" in fpn else "PJ-376", to_panel(mm(p.x), mm(p.y))[0]))
    elif ref == "J11":
        usbc = to_panel(mm(p.x), mm(p.y))[0]
jacks.sort(key=lambda j: j[2])

P = dict(
    W=W, D=D,
    board_x0=to_panel(bx0, 0)[0], board_x1=to_panel(bx1, 0)[0],
    board_top=to_panel(0, top_y)[1], board_bot=to_panel(0, by1)[1],
    tab_x0=to_panel(tab_x0, 0)[0], tab_x1=to_panel(tab_x1, 0)[0], tab_y=to_panel(0, by0)[1],
    usbc_x=usbc,
    # Patch SM's own USB-C: pin-allocation.md, "pcb (282.5, 85.2)". The module has no
    # 3D model or pads that locate its connector, so this one number is transcribed.
    sm_usb_y=85.2 + OY,
)

# --- fit checks: what the docs say the case must do ---
WALL, GAP = 6.0, 1.0
fails = []
def check(ok, msg):
    if not ok: fails.append(msg)
check(abs(W - 298.29) < 0.01 and abs(D - 137.81) < 0.01, f"faceplate is {W:.2f} x {D:.2f}, docs say 298.29 x 137.81")
check(abs(P["board_top"] - (WALL + GAP)) < 0.01, f"board top edge at panel y {P['board_top']:.3f}, want {WALL + GAP} (wall + gap)")
check(abs(P["tab_y"]) < 0.01, f"tab reaches panel y {P['tab_y']:.3f}, want 0 (flush with the wall's outer face)")
check(abs(P["board_x0"] - WALL - (W - WALL - P["board_x1"])) < 0.02, "board not centred left-right in the cavity")
check(P["board_x0"] - WALL > 0.9, f"left side gap {P['board_x0'] - WALL:.3f} mm")
check(abs((D - WALL) - P["board_bot"] - 6.0) < 0.01, f"air behind the board {(D - WALL) - P['board_bot']:.3f}, want 6 (the slide travel)")
check(len(jacks) == 9, f"{len(jacks)} jacks, want 9")
for sx, sy in screws:
    in_wall = sy < WALL or sy > D - WALL or sx < WALL or sx > W - WALL
    check(in_wall, f"screw ({sx}, {sy}) is not over a wall")
check(abs(P["usbc_x"] - (P["tab_x0"] + P["tab_x1"]) / 2) < 0.5, "J11 is not centred on the tab")
if fails:
    sys.exit("FIT CHECK FAILED:\n  " + "\n  ".join(fails))

with open(OUT, "w") as o:
    o.write("// GENERATED by mkcase.py from the two .kicad_pcb files. Do not edit.\n")
    o.write("// Panel frame: origin at the faceplate's top-left, y toward the back.\n")
    for k, v in P.items():
        o.write(f"{k} = {v:.3f};\n")
    o.write("screws = [" + ", ".join(f"[{x:.3f}, {y:.3f}]" for x, y in screws) + "];\n")
    o.write("jacks = [" + ", ".join(f'["{r}", "{t}", {x:.3f}]' for r, t, x in jacks) + "];\n")

print(f"faceplate {W:.2f} x {D:.2f}; board panel x {P['board_x0']:.3f}..{P['board_x1']:.3f}, "
      f"y {P['board_top']:.3f}..{P['board_bot']:.3f}; tab {P['tab_x0']:.3f}..{P['tab_x1']:.3f}")
print("screws", screws)
print("jacks", [(r, t, round(x, 3)) for r, t, x in jacks])
print("fit checks pass; wrote", os.path.relpath(OUT, HW))
