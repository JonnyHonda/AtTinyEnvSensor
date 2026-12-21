#!/usr/bin/env python3
"""Generate docs/images/programmer-stripboard.svg: a stripboard ISP programmer
board for an Arduino Nano running ArduinoISP, with sockets for an ATtiny85
and an ATtiny84 (see docs/programming.md, "Stripboard programmer").

Hole positions are set in the tables below, so keep the tables in
docs/programming.md in step when you move anything.

    python3 hardware/gen_programmer.py
"""
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "docs" / "images" / "programmer-stripboard.svg"

COLS = 24
ROWS = "ABCDEFGHIJKLMNO"
P = 30                      # hole pitch in px (0.1")


def X(c): return 40 + c * P
def Y(r): return 90 + ROWS.index(r) * P


# ISP bus strips, top to bottom: the same order as the sensor node's J1.
BUS = {"B": "RESET", "C": "VCC", "D": "SCK", "E": "MISO", "F": "MOSI", "G": "GND"}

# ATtiny85: pins 1-4 down column 4, pins 8-5 down column 7, rows C-F. Its
# right-hand pins land straight on the VCC, SCK, MISO and MOSI strips.
T85 = {"left": 4, "right": 7, "top": "C", "pins": 4}
# ATtiny84: pins 1-7 down column 17, pins 14-8 down column 20, rows H-N, on
# strips of its own. Wire links join its ISP pins to the bus strips.
T84 = {"left": 17, "right": 20, "top": "H", "pins": 7}

CUTS = [(5, r) for r in "CDEF"] + [(18, r) for r in "HIJKLMN"]

# (column, from row, to row, what it joins)
LINKS = [
    (2, "C", "B", "85 pin 1 RESET to the RESET strip"),
    (3, "F", "G", "85 pin 4 GND to the GND strip"),
    (14, "N", "F", "84 pin 7 MOSI to the MOSI strip"),
    (15, "K", "B", "84 pin 4 RESET to the RESET strip"),
    (16, "H", "C", "84 pin 1 VCC to the VCC strip"),
    (22, "H", "G", "84 pin 14 GND to the GND strip"),
    (23, "M", "D", "84 pin 9 SCK to the SCK strip"),
    (24, "N", "E", "84 pin 8 MISO to the MISO strip"),
]

# (ref, value, column, from row, to row)
CAPS = [("C1", "100 nF", 9, "C", "G"), ("C2", "100 nF", 21, "C", "G")]

J1_COL = 11                 # 6-pin header down rows B-G

out = []
def add(s): out.append(s)


def label(x, text, sub):
    add(f'<text x="{x}" y="60" text-anchor="middle" font-weight="bold">{text}</text>')
    add(f'<text x="{x}" y="74" text-anchor="middle" fill="#57606a" font-size="11">{sub}</text>')


def chip(spec, ref, name):
    l, r = X(spec["left"]), X(spec["right"])
    top = Y(spec["top"])
    n = spec["pins"]
    bottom = top + (n - 1) * P
    add(f'<rect x="{l-13}" y="{top-15}" width="{r-l+26}" height="{bottom-top+30}" rx="3" '
        f'fill="#1f2328" fill-opacity="0.08" stroke="#1f2328" stroke-width="2"/>')
    cx = (l + r) / 2
    add(f'<path d="M{cx-8} {top-15}a8 8 0 0 0 16 0" fill="none" stroke="#1f2328" stroke-width="2"/>')
    for i in range(n):
        y = top + i * P
        for x in (l, r):
            add(f'<rect x="{x-5}" y="{y-5}" width="10" height="10" fill="#8c959f"/>')
        add(f'<text x="{l-13}" y="{y+4}" text-anchor="end" font-size="9" fill="#57606a">{i+1}</text>')
        add(f'<text x="{r+13}" y="{y+4}" font-size="9" fill="#57606a">{2*n-i}</text>')
    return cx


height = Y(ROWS[-1]) + 130
width = X(COLS) + 200
add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
    f'height="{height}" font-family="Helvetica, Arial, sans-serif" font-size="12">')
add('  <title>ATtiny85 / ATtiny84 programmer stripboard layout</title>')
add(f'<rect width="{width}" height="{height}" rx="8" fill="#ffffff"/>')
board_bottom = Y(ROWS[-1]) + 22
add(f'<rect x="48" y="68" width="{X(COLS)-48+22}" height="{board_bottom-68}" rx="4" '
    f'fill="#f3e9d2" stroke="#b59b6a"/>')

# Strips, row letters and holes.
for r in ROWS:
    add(f'<rect x="52" y="{Y(r)-9}" width="{X(COLS)-52+18}" height="18" rx="3" fill="#e2a868" opacity="0.55"/>')
    add(f'<text x="36" y="{Y(r)+4}" text-anchor="middle" fill="#57606a">{r}</text>')
    for c in range(1, COLS + 1):
        add(f'<circle cx="{X(c)}" cy="{Y(r)}" r="3" fill="#ffffff" stroke="#9a7b4f"/>')
for c in range(1, COLS + 1):
    add(f'<text x="{X(c)}" y="{board_bottom+18}" text-anchor="middle" fill="#57606a" font-size="10">{c}</text>')

# Track cuts.
for c, r in CUTS:
    x, y = X(c), Y(r)
    add(f'<path d="M{x-7} {y-7}l14 14M{x-7} {y+7}l14-14" stroke="#cf222e" stroke-width="3" stroke-linecap="round"/>')

# Sockets.
label(chip(T85, "U1", "ATtiny85"), "U1", "ATtiny85")
label(chip(T84, "U2", "ATtiny84"), "U2", "ATtiny84")

# Wire links.
for c, r1, r2, _ in LINKS:
    add(f'<path d="M{X(c)} {Y(r1)}V{Y(r2)}" stroke="#0969da" stroke-width="4" stroke-linecap="round"/>')
    for r in (r1, r2):
        add(f'<circle cx="{X(c)}" cy="{Y(r)}" r="4" fill="#0969da"/>')

# Capacitors.
for ref, value, c, r1, r2 in CAPS:
    x, y1, y2 = X(c), Y(r1), Y(r2)
    add(f'<path d="M{x} {y1}V{y2}" stroke="#57606a" stroke-width="2"/>')
    add(f'<rect x="{x-11}" y="{(y1+y2)/2-22}" width="22" height="44" rx="6" fill="#ddb34a" stroke="#8a6d1d"/>')
    label(x, ref, value)

# J1 header to the Nano.
x = X(J1_COL)
add(f'<rect x="{x-11}" y="{Y("B")-13}" width="22" height="{Y("G")-Y("B")+26}" rx="2" fill="#1f2328"/>')
for r, name in BUS.items():
    add(f'<rect x="{x-4}" y="{Y(r)-4}" width="8" height="8" fill="#d4a72c"/>')
    add(f'<text x="{x+16}" y="{Y(r)+4}" font-size="11">{name if name != "RESET" else "RST"}</text>')
label(x, "J1", "to Nano")

# Bus names down the right-hand edge.
for r, name in BUS.items():
    add(f'<text x="{X(COLS)+34}" y="{Y(r)+4}" fill="#0969da" font-size="11">{name} strip</text>')
add(f'<text x="{X(COLS)+34}" y="{Y("K")+4}" fill="#57606a" font-size="11">ATtiny84 strips</text>')

# Legend.
ly = board_bottom + 52
add(f'<path d="M63 {ly-11}l14 14M63 {ly+3}l14-14" stroke="#cf222e" stroke-width="3" stroke-linecap="round"/>')
add(f'<text x="84" y="{ly}">track cut</text>')
add(f'<path d="M190 {ly-4}h30" stroke="#0969da" stroke-width="4" stroke-linecap="round"/>')
add(f'<text x="230" y="{ly}">wire link</text>')
add(f'<text x="320" y="{ly}" fill="#57606a">Viewed from the component side. Strips run left–right. '
    f'Fit only one chip at a time.</text>')
add('</svg>')

OUT.write_text("\n".join(out) + "\n")
print(f"wrote {OUT}")
