// Proof-of-concept case for the stripboard sensor node
// (veroboard + 2xAA battery box + STX882 + GY-21/SHT40 breakout).
//
// Two parts: a base tray and a snap-on lid. To open it, twist a flat
// screwdriver in the slot under the lid at the antenna end. The sensor sits in its own
// vented chamber, separated from the electronics by a wall, so heat from the
// board and the transmitter doesn't skew the readings.
//
// The battery box size is the user's. The stripboard and transmitter sizes were
// scaled from photos of the built node, using its 2.54 mm holes. The sensor and
// height sizes are GUESSES for typical parts: measure yours and edit the
// numbers before printing (see ../README.md).
//
// Render a single part for export by setting `part`:
//   "base", "lid", "both" (side by side for printing) or "assembly" (preview
//   with ghosted parts, lid lifted).

FIT_SQUARE_TIGHT = 0.30;  // total gap for a tight square fit, measured in PLA
EPS = 0.01;               // small overlap between joined shapes

part = "both";     // [both, base, lid, assembly]

/* [Print] */
wall      = 2.0;   // side wall thickness
floor_t   = 1.6;   // base floor thickness
lid_t     = 1.6;   // lid plate thickness
r_out     = 3.0;   // outer corner radius (inner = r_out - wall)
fit       = FIT_SQUARE_TIGHT / 2;  // gap per side between lid lip and base wall
                   // (0.25 per side printed too loose)
clr       = 0.5;   // clearance around parts in their pockets

/* [Stripboard: 8 strips x 24 holes] */
vero_l     = 64;   // along the strips: 25 x 2.54 = 63.5, snapped through the holes
vero_w     = 23;   // across the strips: 9 x 2.54 = 22.9
vero_t     = 1.6;  // board thickness
vero_under = 2.5;  // standoff height, clears solder joints and cut tracks
vero_top   = 12;   // tallest part above the board (socketed ATtiny85 ~9 mm)

/* [2xAA battery box, lying flat beside the stripboard] */
batt_l = 60;
batt_w = 33;
batt_h = 15;

/* [STX882 transmitter, standing on its long edge in the end bay] */
tx_l = 22;         // length of the end stop that keeps it upright
tx_w = 11;         // height when standing
tx_h = 5;
coil = true;       // coil antenna, kept inside. false: slot for a 17.3 cm wire
tx_coil_l = 50;    // transmitter plus coil, end to end, lying across the case
lead_room = 2;     // extra end bay width for the battery and antenna wires

/* [Sensor breakout in the vented chamber] */
sens_l   = 15;     // GY-21 ~ 15 x 12 (Adafruit SHT40 is 25.4 x 17.8)
sens_w   = 12;
sens_air = 6;      // extra free air around the sensor along the case length

/* [Lid] */
lip_h = 3.0;       // depth of the lid lip that pushes into the base
lip_t = 1.2;       // lip wall thickness

/* [Lid snaps: bumps on the lip, grooves in the base walls] */
snap_l     = 10;   // length along the wall
snap_catch = 0.35; // how far a bump reaches into the wall. Less = easier to open
snap_clr   = 0.1;  // extra groove depth and height
snap_z     = 1.6;  // centre of the bump below the rim
pry_w      = 10;   // screwdriver slot in the rim at the antenna end
pry_h      = 1.2;
pry_d      = 1.0;

/* [Vents] */
vent_w   = 1.6;    // slot width (keep >= 2 nozzle widths)
vent_gap = 2.0;    // web between slots

/* [Antenna and mounting] */
ant_d   = 1.8;     // slot for the 17.3 cm antenna wire
ears    = true;    // screw ears on the ends for wall mounting
ear_hole = 3.4;    // M3 / No.4 wood screw

$fn = 48;

// ---------------------------------------------------------------- layout --
// X runs along the case: sensor chamber | divider | stripboard compartment.
// Y: stripboard against the front wall, then a rib, then the battery box.
// The end bay, past the ends of both, holds the transmitter and spare wire.

sens_ch = sens_l + 2*clr + sens_air;            // sensor chamber length
main_x0 = sens_ch + wall;                       // start of main compartment
rib_t   = 1.2;                                  // ribs between the parts
rib_h   = vero_under + vero_t + 2;
parts_l = max(vero_l, batt_l) + 2*clr;          // board and battery box
end_w   = tx_h + 2*clr + lead_room;             // end bay
main_l  = parts_l + rib_t + end_w;
bay_w   = batt_w + 2*clr;
bay_y0  = vero_w + 2*clr + rib_t;

in_x = main_x0 + main_l;
in_y = max(bay_y0 + bay_w, sens_w + 2*clr + 6);
// the battery box reaches the walls, so it has to clear the lid lip too
in_z = max(vero_under + vero_t + vero_top + 1, batt_h + lip_h + 0.5, tx_w + lip_h + 0.5);
r_in = max(r_out - wall, 0.5);

out_x = in_x + 2*wall;
out_y = in_y + 2*wall;
out_z = floor_t + in_z;

wire_notch_w = 6;   // gap in the lid rib for the four sensor wires
wire_notch_h = 2;

assert(!coil || tx_coil_l + 2*clr <= in_y, "transmitter and coil are longer than the end bay");

echo(str("Outer size (base + lid): ", out_x, " x ", out_y, " x ",
         out_z + lid_t, " mm"));

// --------------------------------------------------------------- helpers --
module rbox(size, r) {
    hull() for (x = [r, size[0] - r], y = [r, size[1] - r])
        translate([x, y, 0]) cylinder(r = r, h = size[2]);
}

// Row of vertical slots through a wall that faces Y, spread over [x0, x1].
module y_slots(x0, x1, y, z0, z1) {
    n = floor((x1 - x0 + vent_gap) / (vent_w + vent_gap));
    span = n * vent_w + (n - 1) * vent_gap;
    if (n > 0) for (i = [0 : n - 1])
        translate([x0 + (x1 - x0 - span) / 2 + i * (vent_w + vent_gap),
                   y - 1, z0])
            cube([vent_w, wall + 2, z1 - z0]);
}

// Row of slots through a wall that faces X, spread over [y0, y1].
module x_slots(y0, y1, x, z0, z1) {
    n = floor((y1 - y0 + vent_gap) / (vent_w + vent_gap));
    span = n * vent_w + (n - 1) * vent_gap;
    if (n > 0) for (i = [0 : n - 1])
        translate([x - 1, y0 + (y1 - y0 - span) / 2 + i * (vent_w + vent_gap),
                   z0])
            cube([wall + 2, vent_w, z1 - z0]);
}

// Slots through a horizontal plate, running along Y, spread over x0..x1.
module plate_slots(x0, x1, y0, y1, z, t) {
    n = floor((x1 - x0 + vent_gap) / (vent_w + vent_gap));
    span = n * vent_w + (n - 1) * vent_gap;
    if (n > 0) for (i = [0 : n - 1])
        translate([x0 + (x1 - x0 - span) / 2 + i * (vent_w + vent_gap),
                   y0, z - 1])
            cube([vent_w, y1 - y0, t + 2]);
}

// Snap ridge along X, sticking out d towards -Y from the plane y = 0, centred
// on the origin. 45 degree faces, so it prints either way up.
module snap_ridge(len, d) {
    hull() {
        translate([-len / 2, -EPS, -d - 0.1]) cube([len, 2 * EPS, 2 * d + 0.2]);
        translate([-len / 2 + d, -d, -0.1]) cube([len - 2 * d, EPS, 0.2]);
    }
}

// Ridges at every snap position, on a rectangle inset by `gap` from the
// cavity walls: two on each long wall and one at the sensor end. All are clear
// of the divider and corners, where the walls are too stiff to give.
module snaps(len, d, gap) {
    for (x = [main_x0 + main_l * 0.25, main_x0 + main_l * 0.75]) {
        translate([x, gap, 0]) snap_ridge(len, d);
        translate([x, in_y - gap, 0]) rotate(180) snap_ridge(len, d);
    }
    translate([gap, in_y / 2, 0]) rotate(-90) snap_ridge(len, d);
}

// ------------------------------------------------------------------ base --
// Origin is the inner front-left corner of the cavity at floor level, so the
// shell spans x -wall..in_x+wall, y -wall..in_y+wall, z -floor_t..in_z.
module base() {
    vz0 = 2;                    // vents start this far above the floor
    vz1 = in_z - lip_h - 1;     // and stop below the lid lip

    difference() {
        union() {
            translate([-wall, -wall, -floor_t]) rbox([out_x, out_y, out_z], r_out);
            if (ears) for (end = [0, 1]) ear(end);
        }

        // cavity
        rbox([in_x, in_y, in_z + 1], r_in);

        // sensor chamber vents: both side walls, the end wall, the floor
        y_slots(2, sens_ch - 2, -wall, vz0, vz1);
        y_slots(2, sens_ch - 2, in_y, vz0, vz1);
        x_slots(r_in + 2, in_y - r_in - 2, -wall, vz0, vz1);
        plate_slots(2, sens_ch - 2, 3, in_y - 3, -floor_t, floor_t);

        // antenna slot, open from the top, in the far end wall beside the
        // transmitter; the wire sits below the lid lip
        if (!coil) translate([in_x - 1, bay_y0 + bay_w / 2 - ant_d / 2, in_z - lip_h - 3])
            cube([wall + 2, ant_d, lip_h + 4]);

        // grooves for the lid snaps
        translate([0, 0, in_z - snap_z])
            snaps(snap_l + 2 * snap_clr + 0.4, snap_catch + snap_clr, 0);

        // slot to lever the lid off
        translate([in_x + wall - pry_d, in_y / 2 - pry_w / 2, in_z - pry_h])
            cube([pry_d + 1, pry_w, pry_h + 1]);
    }

    // divider between sensor chamber and electronics; stops lip_h short of
    // the rim, and the lid's rib closes the gap (with a notch for the wires)
    translate([sens_ch, 0, 0]) cube([wall, in_y, in_z - lip_h]);

    // stripboard: four corner standoffs, trapped by the front wall, the
    // divider, the rib and the end stop
    for (x = [0, vero_l - 4], y = [0, vero_w - 4])
        translate([main_x0 + clr + x, clr + y, 0]) cube([4, 4, vero_under]);

    // rib between stripboard and battery box
    translate([main_x0, vero_w + 2*clr, 0])
        cube([parts_l + rib_t, rib_t, rib_h]);

    // end stops for the stripboard and the battery box. The second also keeps
    // the transmitter upright; the gaps beside it are for the battery leads.
    translate([main_x0 + vero_l + 2*clr, vero_w / 2 + clr - 5, 0])
        cube([rib_t, 10, rib_h]);
    translate([main_x0 + batt_l + 2*clr, bay_y0 + bay_w / 2 - tx_l / 2, 0])
        cube([rib_t, tx_l, rib_h]);

    // two rails to lift the sensor off the vented floor
    for (y = [in_y / 2 - sens_w / 2 + 1, in_y / 2 + sens_w / 2 - 2])
        translate([2, y, 0]) cube([sens_ch - 4, 1, 3]);
}

module ear(end) {
    x = end == 0 ? -wall : in_x + wall;
    dir = end == 0 ? -1 : 1;
    difference() {
        hull() {
            translate([x - 0.5, in_y / 2 - 6, -floor_t])
                cube([1, 12, 3]);
            translate([x + dir * 7, in_y / 2, -floor_t]) cylinder(r = 5, h = 3);
        }
        translate([x + dir * 7, in_y / 2, -floor_t - 1])
            cylinder(d = ear_hole, h = 5);
    }
}

// ------------------------------------------------------------------- lid --
// Modelled in print orientation: plate on the bed, lip and rib pointing up.
// Flipping it over to fit mirrors Y only, and the lid is symmetric in Y.
module lid() {
    difference() {
        translate([-wall, -wall, 0]) rbox([out_x, out_y, lid_t], r_out);
        plate_slots(2, sens_ch - 2, 3, in_y - 3, 0, lid_t);
    }

    // lip
    translate([0, 0, lid_t]) difference() {
        translate([fit, fit, 0])
            rbox([in_x - 2*fit, in_y - 2*fit, lip_h], max(r_in - fit, 0.3));
        translate([fit + lip_t, fit + lip_t, -1])
            rbox([in_x - 2*(fit + lip_t), in_y - 2*(fit + lip_t), lip_h + 2],
                 max(r_in - fit - lip_t, 0.3));
    }

    // snap bumps
    translate([0, 0, lid_t + snap_z]) snaps(snap_l, fit + snap_catch, fit);

    // rib that meets the top of the divider, with a notch for the wires
    translate([0, 0, lid_t]) difference() {
        translate([sens_ch, fit + lip_t, 0])
            cube([wall, in_y - 2*(fit + lip_t), lip_h]);
        translate([sens_ch - 1, in_y / 2 - wire_notch_w / 2, lip_h - wire_notch_h])
            cube([wall + 2, wire_notch_w, wire_notch_h + 1]);
    }
}

// ---------------------------------------------------------- placeholders --
module parts_ghost() {
    // stripboard and its tallest part
    translate([main_x0 + clr, clr, vero_under]) {
        color("peru") cube([vero_l, vero_w, vero_t]);
        color("dimgray") translate([vero_l * 0.15, vero_w * 0.25, vero_t])
            cube([10, 10, vero_top]);
    }
    color("silver") translate([main_x0 + clr, bay_y0 + clr, 0])
        cube([batt_l, batt_w, batt_h]);
    if (coil) translate([in_x - clr - tx_h, (in_y - tx_coil_l) / 2, 0]) {
        color("green") cube([tx_h, 16, tx_w]);
        color("orange") translate([tx_h / 2, 16, tx_w / 2]) rotate([-90, 0, 0])
            cylinder(d = 5, h = tx_coil_l - 16);
    } else color("green")
        translate([in_x - clr - tx_h, bay_y0 + bay_w / 2 - tx_l / 2, 0])
            cube([tx_h, tx_l, tx_w]);
    color("purple") translate([clr + sens_air / 2, in_y / 2 - sens_w / 2, 3])
        cube([sens_l, sens_w, 1.6]);
}

// ---------------------------------------------------------------- output --
if (part == "base") {
    translate([0, 0, floor_t]) base();
} else if (part == "lid") {
    lid();
} else if (part == "both") {
    translate([0, 0, floor_t]) base();
    translate([0, out_y + 10, 0]) lid();
} else {
    translate([0, 0, floor_t]) {
        base();
        %parts_ghost();
    }
    // lid flipped into place and lifted so the inside shows
    %translate([0, in_y, floor_t + in_z + lid_t + 15]) rotate([180, 0, 0]) lid();
}
