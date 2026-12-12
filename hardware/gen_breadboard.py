#!/usr/bin/env python3
"""Generate docs/images/breadboard-layout.svg: the sensor node and receiver on
one 830-point breadboard (see docs/wiring.md, "Breadboard test rig").

Hole positions are set in the drawing code below, so keep the tables in
docs/wiring.md in step when you move anything.

    python3 hardware/gen_breadboard.py
"""
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "docs" / "images" / "breadboard-layout.svg"

P = 14                      # hole pitch in px (0.1")
X0 = 40                     # x of column 0
def X(c): return X0 + c * P

ROWS = {}
for i, r in enumerate("abcde"):
    ROWS[r] = 170 + i * P
for i, r in enumerate("fghij"):
    ROWS[r] = 254 + i * P
RAIL = {"T+": 125, "T-": 139, "B+": 341, "B-": 355}
BOARD_TOP, BOARD_BOT = 110, 370

def Y(r): return ROWS[r] if r in ROWS else RAIL[r]

def rail_hole(c): return c % 6 != 0   # mimic the groups of five on real rails

out = []
def add(s): out.append(s)

def hole(c, r):
    add(f'<rect x="{X(c)-2.5}" y="{Y(r)-2.5}" width="5" height="5" rx="1" fill="#3b3b3b"/>')

def wire(c1, r1, c2, r2, color, bend=0, dash=False, width=3.2):
    x1, y1, x2, y2 = X(c1), Y(r1), X(c2), Y(r2)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2 + bend
    d = ' stroke-dasharray="7 4"' if dash else ''
    add(f'<path d="M{x1},{y1} Q{mx},{my} {x2},{y2}" fill="none" stroke="{color}" '
        f'stroke-width="{width}" stroke-linecap="round"{d}/>')
    for x, y in ((x1, y1), (x2, y2)):
        add(f'<circle cx="{x}" cy="{y}" r="3.2" fill="{color}" stroke="#222" stroke-width="0.8"/>')

def wire_xy(c1, r1, x2, y2, color, bend=0, width=3.2, end_dot=True):
    x1, y1 = X(c1), Y(r1)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2 + bend
    add(f'<path d="M{x1},{y1} Q{mx},{my} {x2},{y2}" fill="none" stroke="{color}" '
        f'stroke-width="{width}" stroke-linecap="round"/>')
    add(f'<circle cx="{x1}" cy="{y1}" r="3.2" fill="{color}" stroke="#222" stroke-width="0.8"/>')

def cap(c1, r1, c2, r2, label, body="#e0b23a", big=False):
    x1, y1, x2, y2 = X(c1), Y(r1), X(c2), Y(r2)
    add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#9aa0a6" stroke-width="1.6"/>')
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    rx = 6 if big else 5
    add(f'<ellipse cx="{mx}" cy="{my}" rx="{rx}" ry="{rx-1}" fill="{body}" stroke="#7a5c12"/>')
    add(f'<text x="{mx+9}" y="{my+4}" font-size="10" font-weight="bold" fill="#222">{label}</text>')

def module(c1, c2, rtop, rbot, fill, name, pins, pin_row, label_dy=0, name_size=10, name_out=False):
    x1, x2 = X(c1) - 7, X(c2) + 7
    y1, y2 = Y(rtop) - 7, Y(rbot) + 7
    add(f'<rect x="{x1}" y="{y1}" width="{x2-x1}" height="{y2-y1}" rx="3" fill="{fill}" '
        f'stroke="#222" stroke-width="1" opacity="0.93"/>')
    for i, p in enumerate(pins):
        c = c1 + i
        add(f'<rect x="{X(c)-3}" y="{Y(pin_row)-3}" width="6" height="6" fill="#d4af37" stroke="#6b5a1e" stroke-width="0.6"/>')
        up = pin_row not in "abcde"
        stag = 7 if (i % 2 and max(map(len, pins)) > 3) else 0
        ty = Y(pin_row) + (-6 - stag if up else 10 + stag)
        add(f'<text x="{X(c)}" y="{ty}" font-size="6" text-anchor="middle" fill="#fff">{p}</text>')
    if name_out:
        add(f'<text x="{x2+5}" y="{(y1+y2)/2 + 4}" font-size="{name_size}" '
            f'font-weight="bold" fill="{fill}">{name}</text>')
    else:
        add(f'<text x="{(x1+x2)/2}" y="{(y1+y2)/2 + 4 + label_dy}" font-size="{name_size}" '
            f'font-weight="bold" text-anchor="middle" fill="#fff">{name}</text>')

def label_bg(x, y, s, size=9, anchor="start", fill="#57606a"):
    w = len(s) * size * 0.52 + 6
    x0 = x - 3 if anchor == "start" else x - w / 2
    add(f'<rect x="{x0}" y="{y-size}" width="{w}" height="{size+4}" rx="2" fill="#ffffff" opacity="0.92"/>')
    text(x, y, s, size, anchor, fill=fill)

def text(x, y, s, size=11, anchor="start", weight="normal", fill="#24292f"):
    add(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{fill}">{s}</text>')

W, H = 990, 560
add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
    'font-family="Helvetica, Arial, sans-serif" font-size="12">')
add('<title>Sensor node and receiver breadboard layout</title>')
add(f'<rect width="{W}" height="{H}" rx="8" fill="#ffffff"/>')

# ---- board ---------------------------------------------------------------
add(f'<rect x="{X(0)-6}" y="{BOARD_TOP}" width="{X(64)-X(0)+12}" height="{BOARD_BOT-BOARD_TOP}" '
    'rx="6" fill="#f4f4f1" stroke="#b8b8b0"/>')
# section tints
add(f'<rect x="{X(0)}" y="{BOARD_TOP+3}" width="{X(30.5)-X(0)}" height="{BOARD_BOT-BOARD_TOP-6}" fill="#2f81f7" opacity="0.05"/>')
add(f'<rect x="{X(34.5)}" y="{BOARD_TOP+3}" width="{X(64)-X(34.5)}" height="{BOARD_BOT-BOARD_TOP-6}" fill="#1a7f37" opacity="0.05"/>')
# trench
add(f'<rect x="{X(0)}" y="{(ROWS["e"]+ROWS["f"])/2-5}" width="{X(64)-X(0)}" height="10" fill="#dcdcd4"/>')
# rail stripes
for key, col in (("T+", "#d1242f"), ("T-", "#0969da"), ("B+", "#d1242f"), ("B-", "#0969da")):
    off = -8 if key in ("T+", "B+") else 8
    if key == "T-": off = 8
    if key == "T+": off = -8
    if key == "B+": off = -8
    if key == "B-": off = 8
    y = RAIL[key] + off
    add(f'<line x1="{X(1)}" y1="{y}" x2="{X(63)}" y2="{y}" stroke="{col}" stroke-width="1.5"/>')
# holes
for c in range(1, 64):
    for r in "abcdefghij":
        hole(c, r)
    for k in RAIL:
        if rail_hole(c):
            hole(c, k)
# labels
for r in "abcdefghij":
    text(X(0) - 12, ROWS[r] + 4, r, 10, "middle", fill="#57606a")
    text(X(64) + 10, ROWS[r] + 4, r, 10, "middle", fill="#57606a")
for c in (1, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60):
    text(X(c), ROWS["a"] - 14 + 4, str(c), 8, "middle", fill="#57606a")
    text(X(c), ROWS["j"] + 17, str(c), 8, "middle", fill="#57606a")
text(X(64) + 10, RAIL["T+"] + 4, "+", 13, "middle", "bold", "#d1242f")
text(X(64) + 10, RAIL["T-"] + 4, "−", 13, "middle", "bold", "#0969da")
text(X(64) + 10, RAIL["B+"] + 4, "+", 13, "middle", "bold", "#d1242f")
text(X(64) + 10, RAIL["B-"] + 4, "−", 13, "middle", "bold", "#0969da")
text(X(0) - 12, RAIL["T+"] + 4, "+", 13, "middle", "bold", "#d1242f")
text(X(0) - 12, RAIL["T-"] + 4, "−", 13, "middle", "bold", "#0969da")
text(X(0) - 12, RAIL["B+"] + 4, "+", 13, "middle", "bold", "#d1242f")
text(X(0) - 12, RAIL["B-"] + 4, "−", 13, "middle", "bold", "#0969da")

# rail names
text(X(13), RAIL["T+"] - 12, "top rails = NODE battery (2×AA, ~3 V)", 10, "middle", "bold", "#0b4fa8")
text(X(44), RAIL["B-"] + 23, "bottom rails = RECEIVER 3V3 from the ESP32", 10, "middle", "bold", "#116329")

# ---- headings ------------------------------------------------------------
text(X(1), 22, "SENSOR NODE  (columns 1–30)", 13, "start", "bold", "#0b4fa8")
text(X(35), 22, "RECEIVER  (columns 35–63)", 13, "start", "bold", "#116329")

# ---- node ----------------------------------------------------------------
# battery
add(f'<rect x="{X(1)-10}" y="34" width="96" height="34" rx="5" fill="#57606a"/>')
text(X(1) + 38, 50, "2×AA holder", 10, "middle", "bold", "#fff")
text(X(1) + 38, 62, "(switch in red lead)", 8, "middle", "normal", "#fff")
wire_xy(1, "T+", X(1) + 2, 68, "#d1242f", bend=0)
wire_xy(2, "T-", X(2) + 14, 68, "#222", bend=0)

cap(3, "T+", 3, "T-", "")           # C1 across the battery
text(X(3) + 7, RAIL["T-"] + 23 - 30, "", 1)

# ATtiny85: pins 1-4 on row f (cols 5-8), pins 8-5 on row e
ax1, ax2 = X(7) - 8, X(10) + 8
ay1, ay2 = ROWS["e"] - 6, ROWS["f"] + 6
add(f'<rect x="{ax1}" y="{ay1}" width="{ax2-ax1}" height="{ay2-ay1}" rx="2" fill="#2b2b2b"/>')
add(f'<path d="M{ax1},{(ay1+ay2)/2-5} a5,5 0 0,1 0,10" fill="#888"/>')
add(f'<circle cx="{X(7)}" cy="{ROWS["f"]-1}" r="1.8" fill="#bbb"/>')
for i, c in enumerate(range(7, 11)):
    for r in "ef":
        add(f'<rect x="{X(c)-2.5}" y="{ROWS[r]-2.5}" width="5" height="5" fill="#c9c9c9"/>')
text((ax1 + ax2) / 2 + 2, (ay1 + ay2) / 2 + 3, "ATtiny85", 7.5, "middle", "bold", "#fff")

wire(7, "a", 7, "T+", "#d1242f")                     # VCC
cap(7, "b", 5, "T-", "C2")                           # 100 nF next to the chip
gx1, gy1, gx2, gy2 = X(10), ROWS["h"], X(13), RAIL["T-"]
add(f'<path d="M{gx1},{gy1} C{X(13)},{gy1} {X(13)},{ROWS["f"]} {X(13)},{ROWS["e"]} L{gx2},{gy2}" fill="none" stroke="#222" stroke-width="3.2" stroke-linecap="round"/>')
for x, y in ((gx1, gy1), (gx2, gy2)):
    add(f'<circle cx="{x}" cy="{y}" r="3.2" fill="#222" stroke="#222" stroke-width="0.8"/>')
cap(3, "T+", 3, "T-", "")
text(X(3) - 14, RAIL["T-"] + 3 + 22, "C1", 10, "middle", "bold", "#222")
add(f'<line x1="{X(3)-8}" y1="{RAIL["T-"]+15}" x2="{X(3)-2}" y2="{RAIL["T-"]-3}" stroke="#57606a" stroke-width="0.8"/>')

# ISP test points
for c, r in ((8, "d"), (9, "d"), (10, "d"), (7, "j")):
    add(f'<circle cx="{X(c)}" cy="{ROWS[r]}" r="5" fill="none" stroke="#8250df" stroke-width="1.6"/>')

# sensor breakout: pins on row c, cols 14-17
module(14, 17, "c", "e", "#6639ba", "GY-21", ["VIN", "GND", "SCL", "SDA"], "c", label_dy=0, name_size=8.5)
wire(14, "a", 14, "T+", "#d1242f")
wire(15, "a", 15, "T-", "#222")
wire(16, "b", 8, "b", "#bf8700", bend=14)     # SCL
wire(17, "b", 10, "b", "#1a7f37", bend=30)     # SDA

# STX882: pins on row c, cols 21-23
module(21, 23, "c", "e", "#1f6f43", "STX882", ["VCC", "DATA", "GND"], "c", label_dy=9, name_size=7.5)
wire(21, "a", 21, "T+", "#d1242f")
wire(23, "a", 23, "T-", "#222")
wire(22, "b", 9, "b", "#0969da", bend=90)     # DATA, passes under the sensor
# antenna from ANT pad
add(f'<path d="M{X(23)+7},{ROWS["c"]-2} L{X(25)},{ROWS["c"]-2} L{X(25)},40 L{X(30)},40" fill="none" stroke="#8c959f" stroke-width="2.2"/>')
text(X(25) + 6, 58, "17.3 cm antenna (solder to ANT pad)", 9, "start", "normal", "#57606a")

# ---- optional power links --------------------------------------------------
wire(32, "T+", 32, "B+", "#d1242f", dash=True, width=2.4)
wire(33, "T-", 33, "B-", "#222", dash=True, width=2.4)
add(f'<rect x="{X(32)-30}" y="{ROWS["e"]+2}" width="74" height="22" rx="3" fill="#fff8c5" stroke="#d4a72c"/>')
text(X(32.5), ROWS["e"] + 11, "OPTIONAL LINKS", 7.5, "middle", "bold", "#7d4e00")
text(X(32.5), ROWS["e"] + 20, "see notes", 7.5, "middle", "normal", "#7d4e00")

# ---- receiver --------------------------------------------------------------
# RXB6: 8 pins on row g, cols 50-57 (ANT GND GND VCC VCC DATA DATA GND)
module(50, 57, "f", "g", "#0a3069", "RXB6", ["ANT", "GND", "GND", "VCC", "VCC", "DATA", "DATA", "GND"], "g",
       name_size=12, name_out=True)
wire(51, "j", 51, "B-", "#222")
wire(53, "j", 53, "B+", "#d1242f")
cap(46, "B+", 46, "B-", "")
text(X(44), RAIL["B+"] + 11, "C3", 10, "middle", "bold", "#222")
# receiver antenna
add(f'<circle cx="{X(50)}" cy="{ROWS["i"]}" r="3.2" fill="#8c959f" stroke="#222" stroke-width="0.8"/>')
add(f'<path d="M{X(50)},{ROWS["i"]} L{X(48)},{ROWS["i"]} L{X(48)},{ROWS["h"]-3} L{X(37)},{ROWS["h"]-3}" fill="none" stroke="#8c959f" stroke-width="2.2"/>')
label_bg(X(37), ROWS["h"] - 7, "17.3 cm antenna into i50", 8.5)

# ESP32 off-board
ex1, ey1 = X(54) - 10, 405
ex2, ey2 = X(63) + 10, 470
add(f'<rect x="{ex1}" y="{ey1}" width="{ex2-ex1}" height="{ey2-ey1}" rx="5" fill="#24292f"/>')
add(f'<rect x="{ex1+12}" y="{ey1+26}" width="70" height="30" rx="2" fill="#8c959f"/>')
text(ex1 + 47, ey1 + 45, "ESP32", 10, "middle", "bold", "#24292f")
text(ex2 - 6, ey2 - 6, "USB", 8, "end", "normal", "#d0d7de")
pins = {"3V3": X(58), "GND": X(60), "G4": X(62)}
for name, px in pins.items():
    add(f'<rect x="{px-3}" y="{ey1-3}" width="6" height="6" fill="#d4af37"/>')
    text(px, ey1 + 14, name, 7.5, "middle", "bold", "#fff")
def jumper(px, c, r, color, bend=0):
    x2, y2 = X(c), Y(r)
    add(f'<path d="M{px},{ey1} Q{(px+x2)/2},{(ey1+y2)/2+bend} {x2},{y2}" fill="none" stroke="{color}" stroke-width="3.2" stroke-linecap="round"/>')
    add(f'<circle cx="{x2}" cy="{y2}" r="3.2" fill="{color}" stroke="#222" stroke-width="0.8"/>')
jumper(pins["3V3"], 58, "B+", "#d1242f")
jumper(pins["GND"], 61, "B-", "#222")
jumper(pins["G4"], 55, "j", "#cf222e" if False else "#e16f24", bend=-8)
text(ex1 - 6, ey1 + 22, "dev board stays off", 8.5, "end", "normal", "#57606a")
text(ex1 - 6, ey1 + 33, "the breadboard;", 8.5, "end", "normal", "#57606a")
text(ex1 - 6, ey1 + 44, "female–male jumpers", 8.5, "end", "normal", "#57606a")

# ---- legend ----------------------------------------------------------------
lx, ly = X(1), 404
legend = [
    ("#d1242f", "VCC / 3V3"), ("#222", "GND"), ("#0969da", "TX DATA (PB1)"),
    ("#bf8700", "SCL (PB2)"), ("#1a7f37", "SDA (PB0)"), ("#e16f24", "RX DATA → GPIO4"),
]
for i, (col, name) in enumerate(legend):
    x = lx + (i % 3) * 140
    y = ly + (i // 3) * 18
    add(f'<line x1="{x}" y1="{y}" x2="{x+22}" y2="{y}" stroke="{col}" stroke-width="3.2" stroke-linecap="round"/>')
    text(x + 30, y + 4, name, 10)
y = ly + 40
add(f'<circle cx="{lx+11}" cy="{y}" r="5" fill="none" stroke="#8250df" stroke-width="1.6"/>')
text(lx + 30, y + 4, "ISP points: d8 SCK, d9 MISO, d10 MOSI, j7 RESET (VCC/GND on top rails)", 10)
add(f'<line x1="{lx}" y1="{y+18}" x2="{lx+22}" y2="{y+18}" stroke="#d1242f" stroke-width="2.4" stroke-dasharray="7 4"/>')
text(lx + 30, y + 22, "Optional links: fit both to run the node from the ESP32 3V3 instead of batteries.", 10)
text(lx + 30, y + 35, "Never fit them with batteries in, or with a 5 V USBasp connected.", 10, weight="bold", fill="#cf222e")
text(lx, y + 60, "C1 10 µF and C2 100 nF as on the stripboard node. C3 10 µF is optional (quietens the ESP32's 3V3 for the RXB6).", 10, fill="#57606a")
text(lx, y + 74, "Module pin order varies between batches: plug in by position, then wire by the labels printed on your boards.", 10, fill="#57606a")

add('</svg>')
OUT.write_text("\n".join(out) + "\n")
