// Vuulgaris V1 case: an open printed tray, the faceplate is its lid.
//
// Positions come from case-params.scad, which mkcase.py writes from the two
// boards. Hole profiles and heights come from the docs and the manufacturer
// drawings, cited at each number. Model frame: x = panel x, y = D - panel y
// (so the model is not mirrored), z up from the case's bottom face. The jack
// wall is the far wall, y = D - 6 .. D.

include <case-params.scad>

$fn = 96;
E = 0.01;

// ---- the stack, bottom up ----
WALL    = 6;    // faceplate README s3: the r6 corner is the wall thickness
R       = 6;    // faceplate README s3: case corners take the panel's r6
FLOOR   = 3;    // assumption
UNDER   = 15;   // faceplate README, J12: header + mated plug + ribbon fold need ~15mm
BOARD_T = 1.6;
GAP_TOP = 10;   // faceplate README s2: board top to faceplate underside (the pots' datum)

Z_BOT = FLOOR + UNDER;           // main board bottom face
Z_TOP = Z_BOT + BOARD_T;         // main board top face
H     = Z_TOP + GAP_TOP;         // wall top = faceplate underside

// J2-J10 are on the board's BOTTOM side (mkcase checks it). Both drawings put
// the barrel axis 6.5mm from the seating plane: PJ-376 "6.5+-0.2", PJ-603 "6.5".
Z_JACK = Z_BOT - 6.5;

// Hole profiles, as [diameter, from depth, to depth], depth measured in from
// the wall's outer face. design-state "Enclosure TODO" and the PJ-603 decision.
PJ376 = [
  [11.5, 0, 3.0],     // outside pocket so the M6 thread stands 3mm proud for a nut (~11mm wide to turn it)
  [6.2,  0, WALL],    // M6 thread
  [7.6,  WALL - 1.4, WALL],   // the 7.5 flange, last 1.4mm of wall
];
PJ603 = [
  [10.5, 0, 4.2],     // smooth 10.3 collar, close fit: takes the sideways load
  [12.2, 4.2, WALL],  // M12 thread clearance; step 0.3 in front of the thread shoulder at 4.5
];

// USB-C J11 rides on the board tab through the wall: design-state "The USB-C
// sits on a tab": slot ~13.5 wide x 5.5 tall, board 1.6 + ~3.2 connector + clearance.
USB_W = 13.5;
USB_H = 5.5;
USB_Z = Z_BOT + (BOARD_T + 3.26) / 2 - USB_H / 2;   // centred on board + TYPE-C-31-M-12 body

// Patch SM's own USB-C, right wall. Its height on the module is not drawn
// anywhere in this repo, so the window runs from just above the main board to
// the faceplate, which closes it. Check it with a real cable.
SM_W = 14;

// Panel screws: M3 brass inserts in the wall tops. Sized to JLC3DP's insert
// service, M3*4*3: "Hole Depth 5.0mm, 3.6mm" (their quote page, 2026-11-29).
// Their default M3*5.8 wants 7.0mm deep, which at the front-right screw comes
// within 0.3mm of the J11 slot. Heat-setting at home: most short M3 inserts want
// 4.0, so check yours.
INSERT_D = 3.6;
INSERT_L = 5.0;

module rrect(w, d, r) {
  hull() for (x = [r, w - r], y = [r, d - r]) translate([x, y]) circle(r);
}

module front_hole(x, profile) {
  for (s = profile)
    translate([x, D - s[2] - E, Z_JACK]) rotate([-90, 0, 0])
      cylinder(d = s[0], h = s[2] - s[1] + 2 * E + (s[1] == 0 ? 1 : 0));
}

difference() {
  linear_extrude(H) rrect(W, D, R);

  // cavity, square inside corners (faceplate README s3)
  translate([WALL, WALL, FLOOR]) cube([W - 2 * WALL, D - 2 * WALL, H]);

  for (j = jacks) front_hole(j[2], j[1] == "PJ-603" ? PJ603 : PJ376);

  // J11 tab slot, the full wall
  translate([(tab_x0 + tab_x1) / 2 - USB_W / 2, D - WALL - 1, USB_Z])
    cube([USB_W, WALL + 2, USB_H]);

  // Patch SM USB window, right wall, open to the faceplate
  translate([W - WALL - 1, D - sm_usb_y - SM_W / 2, Z_TOP + 0.5])
    cube([WALL + 2, SM_W, H]);

  for (s = screws)
    translate([s[0], D - s[1], H - INSERT_L]) cylinder(d = INSERT_D, h = INSERT_L + 1);
}
