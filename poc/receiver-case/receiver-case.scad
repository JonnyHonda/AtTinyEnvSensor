// Case for the ESP32 stripboard receiver
// (docs/wiring.md, "Stripboard receiver test board"): a socketed 38-pin ESP32,
// a GY-21 sensor, and an SRX882 radio on jumper wires with a coil antenna.
//
// Two parts: a base and a snap-on lid.
// - The board rests on ledges, component side up. Three posts on the lid stop
//   it lifting. Low stops keep it in place against the push of the USB plug.
// - The radio lies in a bay past the end of the board, antenna edge against
//   the end wall. The antenna's straight lead drops into a slot in that wall,
//   so the coil sits outside.
// - To open it, twist a flat screwdriver in the slot under the lid at the left
//   end.
//
// Coordinates: the board seen from the component side, as in the project's
// drawing. X runs along the strips (column 1 on the left), Y across them, with
// row T and the USB at the front. The board's front left corner is at X = Y = 0
// and the inside of the floor is at Z = 0.
//
// The board outline was scaled from a photo using the hole pitch (good to
// about 1 mm). The radio's size was also scaled from
// photos. Heights are typical values. MEASURE the ones marked "check".

FIT_SQUARE_TIGHT = 0.30;  // total gap for a tight square fit, measured in PLA
EPS = 0.01;               // small overlap between joined shapes
$fa = 2;
$fs = 0.4;

// Box with rounded vertical edges, sitting on z = 0
module rounded_box(size, r) {
    r = min(r, size.x / 2, size.y / 2);
    hull()
        for (x = [r, size.x - r], y = [r, size.y - r])
            translate([x, y, 0]) cylinder(r = r, h = size.z);
}

part = "print";    // [print, base, lid, assembly]

/* [Board] */
pitch    = 2.54;
board    = [77, 52, 1.6];
hole_t1  = [1.7, 2.2];   // centre of hole T1 from the front left corner
gap      = 1.0;    // board edge to wall or stop, per side (the edges are rough)
under    = 4;      // room for solder joints under the board. Check
top_clear = 22;    // board top to lid: jumper plugs on pins, plus the bend. Check

/* [ESP32 in its sockets] */
esp_col    = 9;    // column the USB socket is centred on
esp_w      = 28;
esp_l      = 55;   // measured, just under
esp_over   = 3.0;  // ESP32 board sticks out past the front edge (measured)
usb_over   = esp_over + 1.8;   // and the USB socket past that
usb_z      = 14;   // USB centre above the board top (measured)
usb_hole   = [13, 9];    // fits the cable's grip

/* [Radio: SRX882] */
radio      = [11.5, 33, 5];
radio_lift = 3;    // rails under the radio, so the jumper plugs clear the floor
plug_room  = 20;   // jumper plugs on the radio's pins, plus the bend
ant_in     = 2.5;  // antenna lead from the back end of the radio
ant_slot   = 3;

/* [Walls] */
wall     = 2.0;
floor_t  = 2.0;
lid_t    = 2.0;
r_out    = 3.0;
rib_t    = 1.6;
ledge    = 2.0;    // how far the ledges reach under the board
stop_h   = 1.2;    // stops stand this far above the board top

/* [Lid] */
fit        = FIT_SQUARE_TIGHT / 2;   // lip to wall, per side
lip_h      = 3.0;
lip_t      = 1.2;
snap_l     = 10;
snap_catch = 0.35; // how far a snap bump reaches into the wall
snap_clr   = 0.1;
snap_z     = 1.6;  // centre of the bump below the rim
pry        = [10, 1.0, 1.2];
post_gap   = 0.3;  // lid posts to the board
posts      = [[3, 26], [75, 49.5], [75, 19]];    // bare spots on the board

/* [Vents] */
vent_w   = 1.6;
vent_web = 2.4;

// ---- derived ----
front_gap = usb_over + 0.6;       // so the USB socket clears the wall going in
btop  = under + board.z;
in_z  = btop + top_clear;
rib_x = board.x + gap;            // rib between the board and the radio bay
bay_x = rib_x + rib_t;
c0    = [-gap, -front_gap];                       // cavity corners
c1    = [bay_x + plug_room + radio.x + 0.5, board.y + gap];
in    = c1 - c0;
usb_x = hole_t1.x + (esp_col - 1) * pitch;
ry1   = c1.y - 1;                 // back end of the radio
ant_y = ry1 - ant_in;
mid_y = (c0.y + c1.y) / 2;
r_in  = r_out - wall;

echo(str("Outer size: ", in.x + 2 * wall, " x ", in.y + 2 * wall, " x ",
         floor_t + in_z + lid_t, " mm"));
assert(btop + usb_z + usb_hole.y / 2 <= in_z - lip_h, "USB hole reaches the lid lip");
echo(str("Longest ESP32 that fits: ", board.y + gap + esp_over - 0.5, " mm"));
assert(esp_l - esp_over <= c1.y - 0.5, "ESP32 reaches the back wall: raise gap");

// Box over the cavity outline, grown by d (negative = inset)
module slab(d, z0, z1, r) {
    translate([c0.x - d, c0.y - d, z0]) rounded_box([in.x + 2 * d, in.y + 2 * d, z1 - z0], r);
}

// Row of slots spread over x0..x1, each `size` deep in Y and Z
module slots(x0, x1, y, z, size) {
    n = floor((x1 - x0 + vent_web) / (vent_w + vent_web));
    span = n * vent_w + (n - 1) * vent_web;
    for (i = [0 : n - 1])
        translate([(x0 + x1 - span) / 2 + i * (vent_w + vent_web), y, z])
            cube([vent_w, size.x, size.y]);
}

// Ridge along X, sticking out d towards -Y. 45 degree faces.
module snap_ridge(len, d) {
    hull() {
        translate([-len / 2, -EPS, -d - 0.1]) cube([len, 2 * EPS, 2 * d + 0.2]);
        translate([-len / 2 + d, -d, -0.1]) cube([len - 2 * d, EPS, 0.2]);
    }
}

module snaps(len, d, inset) {
    for (x = [42, 92]) {
        translate([x, c0.y + inset, 0]) snap_ridge(len, d);
        translate([x, c1.y - inset, 0]) rotate(180) snap_ridge(len, d);
    }
    translate([c1.x - inset, mid_y, 0]) rotate(90) snap_ridge(len, d);
}

// ------------------------------------------------------------------ base --
module base() {
    vent = [wall + 2, in_z - lip_h - 1 - btop - 4];
    difference() {
        slab(wall, -floor_t, in_z, r_out);
        slab(0, 0, in_z + 1, r_in);
        // USB plug
        translate([usb_x - usb_hole.x / 2, c0.y - wall - 1, btop + usb_z - usb_hole.y / 2])
            cube([usb_hole.x, wall + 2, usb_hole.y]);
        // vents: beside the sensor at the front, and all along the board at the back
        slots(56, board.x, c0.y - wall - 1, btop + 4, vent);
        slots(6, board.x - 2, c1.y - 1, btop + 4, vent);
        // antenna lead, open at the top
        translate([c1.x - 1, ant_y - ant_slot / 2, radio_lift])
            cube([wall + 2, ant_slot, in_z]);
        translate([0, 0, in_z - snap_z])
            snaps(snap_l + 2 * snap_clr + 0.4, snap_catch + snap_clr, 0);
        translate([c0.x - wall - 1, mid_y - pry.x / 2, in_z - pry.z])
            cube([pry.y + 1, pry.x, pry.z + 1]);
    }
    intersection() {
        slab(EPS, -EPS, in_z, r_in);
        union() {
            // ledges under the left and right edges
            translate([c0.x - 1, c0.y - 1, -EPS]) cube([gap + 1 + ledge, in.y + 2, under + EPS]);
            translate([board.x - ledge, c0.y - 1, -EPS]) cube([ledge + gap + EPS, in.y + 2, under + EPS]);
            // rib between the board and the radio bay
            translate([rib_x, c0.y - 1, -EPS]) cube([rib_t, in.y + 2, btop + stop_h + EPS]);
            // front stops with ledges, clear of the solder joints
            for (x = [[-gap, 6], [41, 50], [62, 70]]) {
                translate([x[0], c0.y - 1, -EPS])
                    cube([x[1] - x[0], front_gap - gap + 1, btop + stop_h + EPS]);
                translate([x[0], c0.y - 1, -EPS])
                    cube([x[1] - x[0], front_gap + 1 + ledge, under + EPS]);
            }
            // middle ledge at the back
            translate([41, board.y - ledge, -EPS]) cube([9, ledge + gap + 1, under + EPS]);
        }
    }
    // radio: two rails, and stops at its ends and pin side
    rx = c1.x - 0.5 - radio.x;
    ry = ry1 - radio.y;
    for (y = [ry + 3, ry1 - 6]) translate([rx + 2, y, -EPS]) cube([radio.x - 2, 1.6, radio_lift + EPS]);
    stop_z = radio_lift + 3 + EPS;
    translate([rx + 2, ry - 0.5 - rib_t, -EPS]) cube([radio.x - 2, rib_t, stop_z]);
    for (y = [ry - 0.5 - rib_t, ry1 - 1.5]) translate([rx - 0.5 - rib_t, y, -EPS])
        cube([rib_t, 2.5, stop_z]);
}

// ------------------------------------------------------------------- lid --
// Modelled in place on the base
module lid() {
    difference() {
        slab(wall, in_z, in_z + lid_t, r_out);
        // over the ESP32 and the sensor
        slots(usb_x - 12, usb_x + 12, 8, in_z - 1, [36, lid_t + 2]);
        slots(56, 71, 2, in_z - 1, [14, lid_t + 2]);
    }
    difference() {
        slab(-fit, in_z - lip_h, in_z + EPS, r_in - fit);
        slab(-fit - lip_t, in_z - lip_h - 1, in_z + 1, 0.3);
    }
    translate([0, 0, in_z - snap_z]) snaps(snap_l, fit + snap_catch, fit);
    for (p = posts) translate([p.x, p.y, btop + post_gap])
        intersection() {
            cylinder(d1 = 4, d2 = 7, h = top_clear - post_gap + EPS);
            translate([c0.x - p.x + fit, c0.y - p.y + fit, 0])
                cube([in.x - 2 * fit, in.y - 2 * fit, in_z]);
        }
}

// ---------------------------------------------------------- placeholders --
module parts_ghost() {
    function hx(c) = hole_t1.x + (c - 1) * pitch;
    translate([0, 0, under]) color("peru") cube(board);
    translate([0, 0, btop]) {
        // ESP32 and its two sockets
        for (c = [4, 14]) color("dimgray") translate([hx(c) - 1.25, 1, 0]) cube([2.5, 48.5, 8.5]);
        color("#222") translate([usb_x - esp_w / 2, -esp_over, 11]) cube([esp_w, esp_l, 1.6]);
        color("silver") translate([usb_x - 9, 26, 12.6]) cube([18, 18, 3.2]);
        color("silver") translate([usb_x - 4, -usb_over, 12.6]) cube([8, 6, 2.8]);
        // jumper plugs on the radio header, and the GY-21 on its header
        color("black") translate([hx(27) - 1.3, hole_t1.y + 11 * pitch, 0]) cube([2.6, 20.4, 16.5]);
        color("royalblue") translate([hx(25) - 2, -1.5, 8.5]) cube([15, 13, 5]);
    }
    // radio, its jumper plugs and the coil antenna
    translate([c1.x - 0.5 - radio.x, ry1 - radio.y, radio_lift + 0.05]) {
        color("royalblue") cube([radio.x, radio.y, 1.6]);
        color("silver") translate([3, 8, 1.6]) cube([6, 8, 3]);
        color("black") translate([-14, 3, -0.5]) cube([14, 12.7, 2.6]);
    }
    color("peru") translate([c1.x - 1, ant_y, radio_lift + 1.6]) rotate([0, 90, 0]) {
        cylinder(d = 1, h = 5);
        translate([0, 0, 4]) cylinder(d = 5, h = 32);
    }
}

// ---------------------------------------------------------------- output --
module lid_print() { translate([0, 0, in_z + lid_t]) rotate([180, 0, 0]) lid(); }

if (part == "base") {
    translate([0, 0, floor_t]) base();
} else if (part == "lid") {
    lid_print();
} else if (part == "print") {
    translate([0, 0, floor_t]) base();
    translate([0, c1.y + c1.y + 2 * wall + 8, 0]) lid_print();
} else {
    translate([0, 0, floor_t]) {
        base();
        parts_ghost();
        %translate([0, 0, 35]) lid();
    }
}
