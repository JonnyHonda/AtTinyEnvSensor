#!/usr/bin/env python3
"""Generate docs/images/receiver-stripboard.svg: a stripboard receiver test
board with a 38-pin ESP32 DevKit and an RXB6 in sockets (see docs/wiring.md,
"Stripboard receiver test board").

Hole positions are set in the tables below, so keep the tables in
docs/wiring.md in step when you move anything. check() works out which pins
each strip joins and fails if any connection is missing, wrong or extra.

    python3 hardware/gen_receiver.py
"""
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "docs" / "images" / "receiver-stripboard.svg"

COLS = 30
ROWS = "ABCDEFGHIJKLMNOPQRST"
P = 30                      # hole pitch in px (0.1")


def X(c): return 40 + c * P
def Y(r): return 100 + ROWS.index(r) * P


# AZ-Delivery ESP32 DevKit, 38 pins, down rows B-T with its antenna at the top
# and USB at the bottom. The rows of pins are 1.0" apart on some of these
# boards and 0.9" on others: the left header goes in column 4 or 5 to suit.
ESP_TOP, ESP_R = "B", 14
ESP_L = (4, 5)
ESP_LEFT = ["3V3", "EN", "SP", "SN", "G34", "G35", "G32", "G33", "G25", "G26",
            "G27", "G14", "G12", "GND", "G13", "SD2", "SD3", "CMD", "V5"]
ESP_RIGHT = ["GND", "G23", "G22", "TXD", "RXD", "G21", "GND", "G19", "G18", "G5",
             "G17", "G16", "G4", "G0", "G2", "G15", "SD1", "SD0", "CLK"]

# RXB6 upright in an 8-way socket, pin 1 (ANT) at the bottom, so two of its
# GND pins land on the ESP32's GND strips. Pin 6 varies between versions (DATA,
# RSSI or enable), so it is left unconnected.
RX_COL, RX_TOP = 27, "B"
RXB6 = ["GND", "DATA", "pin 6", "VCC", "VCC", "GND", "GND", "ANT"]   # pins 8 to 1

JP_COL, JP_TOP = 21, "M"    # 3-pin jumper: DATA, GPIO4, GPIO5
JP1 = ["DATA", "GPIO4", "GPIO5"]
ANT = (29, "I")

# Optional GY-21 (HTU21D/SHT21/Si7021) breakout, flat with its chip side up and
# its body to the left of the pins. SDA lands straight on GPIO15's strip.
GY_COL, GY_TOP = 29, "Q"
GY21 = ["SDA", "SCL", "GND", "VIN"]

CUTS = ([(9, r) for r in "BCDEFGHIJKLMNOPQRST"]     # between the ESP32's headers
        + [(16, r) for r in "CDEFGMO"]              # frees the strips used on the right
        + [(16, r) for r in "RST"]                  # keeps the flash pins' strips short
        + [(25, "I")])                              # keeps the antenna's strip short

# (column, from row, to row, what it joins)
LINKS = [
    (2, "A", "B", "ESP32 3V3 to row A"),
    (23, "A", "E", "3V3 to RXB6 pin 5 VCC"),
    (24, "E", "F", "RXB6 pins 4 and 5 VCC"),
    (24, "G", "H", "RXB6 pin 3 to GND"),
    (19, "C", "M", "RXB6 DATA to JP1"),
    (18, "K", "O", "GPIO5 to JP1"),
    (22, "B", "H", "the two GND strips"),
    (23, "F", "T", "3V3 to GY-21 VIN"),
    (17, "H", "S", "GND to GY-21"),
    (24, "L", "R", "GPIO17 to GY-21 SCL"),
]

# (ref, value, column, from row, to row): from row is + for C1.
CAPS = [("C1", "10 µF", 20, "A", "B"), ("C2", "100 nF", 25, "F", "H")]


def down(names, col, top):
    """[(name, hole)] for a column of pins."""
    i = ROWS.index(top)
    return [(n, (col, ROWS[i + k])) for k, n in enumerate(names)]


def check(left, cuts=CUTS, links=LINKS):
    """Problems found with the ESP32's left header in column `left`."""
    parent = {(c, r): (c, r) for r in ROWS for c in range(1, COLS + 1)}
    def find(a):
        while parent[a] != a:
            a = parent[a]
        return a
    def join(a, b): parent[find(a)] = find(b)
    for r in ROWS:
        for c in range(1, COLS):
            if (c, r) not in cuts and (c + 1, r) not in cuts:
                join((c, r), (c + 1, r))
    for c, r1, r2, _ in links:
        join((c, r1), (c, r2))

    # every part's pins, with the net each must be on (None: on its own)
    esp = {"3V3": "3V3", "GND": "GND", "G4": "GPIO4", "G5": "GPIO5",
           "G15": "SDA", "G17": "SCL"}
    rx = {"GND": "GND", "VCC": "3V3", "DATA": "DATA", "ANT": "ANT"}
    pins = [(f"ESP32 left {n}", h, esp.get(n)) for n, h in down(ESP_LEFT, left, ESP_TOP)]
    pins += [(f"ESP32 right {n}", h, esp.get(n)) for n, h in down(ESP_RIGHT, ESP_R, ESP_TOP)]
    pins += [(f"RXB6 {n} at {h[1]}", h, rx.get(n)) for n, h in down(RXB6, RX_COL, RX_TOP)]
    pins += [(f"JP1 {n}", h, n) for n, h in down(JP1, JP_COL, JP_TOP)]
    pins += [("antenna", ANT, "ANT")]
    pins += [(f"GY-21 {n}", h, "3V3" if n == "VIN" else n) for n, h in down(GY21, GY_COL, GY_TOP)]
    for ref, _, c, r1, r2 in CAPS:
        pins += [(f"{ref} +", (c, r1), "3V3"), (f"{ref} -", (c, r2), "GND")]

    problems, holes = [], {}
    used = [(n, h) for n, h, _ in pins] + [(f"link {i+1}", (c, r)) for i, l in enumerate(links)
                                          for c, r in ((l[0], l[1]), (l[0], l[2]))]
    for name, hole in used:
        if hole in holes: problems.append(f"{name} and {holes[hole]} share hole {hole}")
        if hole in cuts: problems.append(f"{name} is on the cut at {hole}")
        holes[hole] = name
    # the ESP32's left GND is joined to its other GNDs on the module itself
    groups = {}
    for name, hole, net in pins:
        if name == "ESP32 left GND": net = "GND (left)"
        groups.setdefault(net or name, set()).add(find(hole))
    for net, roots in groups.items():
        if len(roots) > 1: problems.append(f"{net} is split")
    owner = {}
    for net, roots in groups.items():
        for root in roots:
            if root in owner: problems.append(f"{net} is joined to {owner[root]}")
            owner[root] = net
    return problems


out = []
def add(s): out.append(s)
def text(x, y, s, size=11, anchor="start", fill="#1f2328", bold=False):
    add(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" '
        f'stroke="#ffffff" stroke-width="{0 if fill == "#ffffff" else 2.5}" stroke-opacity="0.8" paint-order="stroke"'
        f'{" font-weight=" + chr(34) + "bold" + chr(34) if bold else ""}>{s}</text>')


def draw():
    right, bottom = X(COLS) + 22, Y(ROWS[-1]) + 22
    width, height = X(COLS) + 130, bottom + 132
    add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
        f'height="{height}" font-family="Helvetica, Arial, sans-serif">')
    add('<title>Receiver test board: ESP32 DevKit, RXB6 and GY-21 on stripboard</title>')
    add(f'<rect width="{width}" height="{height}" rx="8" fill="#ffffff"/>')
    add(f'<rect x="48" y="78" width="{right-48}" height="{bottom-78}" rx="4" fill="#f3e9d2" stroke="#b59b6a"/>')
    for r in ROWS:
        add(f'<rect x="52" y="{Y(r)-9}" width="{right-56}" height="18" rx="3" fill="#e2a868" opacity="0.55"/>')
        text(36, Y(r) + 4, r, 12, "middle", "#57606a")
        for c in range(1, COLS + 1):
            add(f'<circle cx="{X(c)}" cy="{Y(r)}" r="3" fill="#ffffff" stroke="#9a7b4f"/>')
    for c in range(1, COLS + 1):
        text(X(c), bottom + 48, c, 10, "middle", "#57606a")

    # ESP32
    l, r, t, b = X(ESP_L[0]) - 16, X(ESP_R) + 16, Y("B") - 50, Y("T") + 40
    add(f'<rect x="{l}" y="{t}" width="{r-l}" height="{b-t}" rx="5" fill="#1f2328" fill-opacity="0.10" '
        'stroke="#1f2328" stroke-width="2"/>')
    mid = (l + r) / 2
    add(f'<rect x="{mid-75}" y="{t+4}" width="150" height="58" fill="none" stroke="#57606a" stroke-dasharray="4 3"/>')
    text(mid, t + 20, "WiFi antenna end", 11, "middle", "#57606a")
    add(f'<rect x="{mid-34}" y="{b-26}" width="68" height="38" rx="3" fill="#8c959f" stroke="#57606a"/>')
    text(mid, b - 3, "USB", 11, "middle", "#ffffff")
    text(X(11), Y("L") - 12, "A1 ESP32", 12, "middle", bold=True)
    used = {"3V3", "GND", "G4", "G5", "G15", "G17"}
    for name, (c, row) in down(ESP_LEFT, ESP_L[0], ESP_TOP):
        add(f'<rect x="{X(c)-5}" y="{Y(row)-5}" width="10" height="10" fill="#d4a72c"/>')
        add(f'<circle cx="{X(ESP_L[1])}" cy="{Y(row)}" r="6" fill="none" stroke="#bf8700" stroke-width="1.5"/>')
        text(X(ESP_L[1]) + 10, Y(row) + 4, name, 10, bold=name == "3V3")
    for name, (c, row) in down(ESP_RIGHT, ESP_R, ESP_TOP):
        add(f'<rect x="{X(c)-5}" y="{Y(row)-5}" width="10" height="10" fill="#d4a72c"/>')
        text(X(c) - 10, Y(row) + 4, name, 10, "end", bold=name in used)

    for c, r in CUTS:
        x, y = X(c), Y(r)
        add(f'<path d="M{x-7} {y-7}l14 14M{x-7} {y+7}l14-14" stroke="#cf222e" stroke-width="3" stroke-linecap="round"/>')
    for i, (c, r1, r2, _) in enumerate(LINKS):
        add(f'<path d="M{X(c)} {Y(r1)}V{Y(r2)}" stroke="#0969da" stroke-width="4" stroke-linecap="round"/>')
        for r in (r1, r2): add(f'<circle cx="{X(c)}" cy="{Y(r)}" r="4" fill="#0969da"/>')
        y = (Y(r1) + Y(r2)) / 2
        add(f'<circle cx="{X(c)}" cy="{y}" r="8" fill="#ffffff" stroke="#0969da" stroke-width="1.5"/>')
        text(X(c), y + 4, i + 1, 10, "middle", "#0969da", True)

    # RXB6, jumper, capacitors, antenna
    x = X(RX_COL)
    add(f'<rect x="{x-12}" y="{Y("B")-14}" width="24" height="{7*P+28}" rx="2" fill="#0a3069"/>')
    for name, (c, row) in down(RXB6, RX_COL, RX_TOP):
        add(f'<rect x="{x-4}" y="{Y(row)-4}" width="8" height="8" fill="#d4a72c"/>')
        if name != "ANT": text(x + 17, Y(row) + 4, name, 10)
    text(x, 50, "U1", 14, "middle", bold=True); text(x, 66, "RXB6 (upright)", 11, "middle", "#57606a")
    x = X(JP_COL)
    add(f'<rect x="{x-11}" y="{Y("M")-13}" width="22" height="{2*P+26}" rx="2" fill="#1f2328"/>')
    for name, (c, row) in down(JP1, JP_COL, JP_TOP):
        add(f'<rect x="{x-4}" y="{Y(row)-4}" width="8" height="8" fill="#d4a72c"/>')
        text(x + 17, Y(row) + 4, name, 11, bold=True)
    text(x + 102, Y("M") + 4, "M-N: receive (normal)", 11, fill="#57606a")
    text(x + 102, Y("O") + 4, "N-O: loopback test", 11, fill="#57606a")
    text(x, Y("O") + 38, "JP1", 14, "middle", bold=True)
    x = X(GY_COL)
    add(f'<rect x="{x-4.1*P}" y="{Y("Q")-14}" width="{4.7*P}" height="{3*P+28}" rx="3" fill="#0a3069" fill-opacity="0.85"/>')
    text(x - 2.6 * P, Y("R") + 8, "U2", 14, "middle", "#ffffff", True)
    text(x - 2.6 * P, Y("S") - 4, "GY-21", 11, "middle", "#ffffff")
    for name, (c, row) in down(GY21, GY_COL, GY_TOP):
        add(f'<rect x="{x-4}" y="{Y(row)-4}" width="8" height="8" fill="#d4a72c"/>')
        text(x - 9, Y(row) + 4, name, 10, "end", "#ffffff")
    for ref, value, c, r1, r2 in CAPS:
        x, y1, y2 = X(c), Y(r1), Y(r2)
        add(f'<path d="M{x} {y1}V{y2}" stroke="#57606a" stroke-width="2"/>')
        add(f'<rect x="{x-9}" y="{(y1+y2)/2-9}" width="18" height="18" rx="5" fill="#ddb34a" stroke="#8a6d1d"/>')
        for y in (y1, y2): add(f'<circle cx="{x}" cy="{y}" r="4" fill="#57606a"/>')
    text(X(20), 50, "C1", 14, "middle", bold=True); text(X(20), 66, "10 µF", 11, "middle", "#57606a")
    text(X(20) - 9, Y("A") + 4, "+", 14, "end", bold=True)
    text(X(25) + 12, Y("G") + 4, "C2", 11, bold=True)
    x, y = X(ANT[0]), Y(ANT[1])
    add(f'<path d="M{x} {y}H{right+20}" stroke="#8250df" stroke-width="3"/><circle cx="{x}" cy="{y}" r="5" fill="#8250df"/>')
    text(right + 24, y - 2, "ANT", 12, fill="#8250df", bold=True); text(right + 24, y + 13, "17.3 cm wire", 11, fill="#8250df")
    text(right + 8, Y("A") + 4, "3V3 strip", 11, fill="#0969da")
    for r in "BH": text(right + 8, Y(r) + 4, "GND strip", 11, fill="#0969da")

    y = bottom + 84
    add(f'<path d="M58 {y-11}l14 14M58 {y+3}l14-14" stroke="#cf222e" stroke-width="3" stroke-linecap="round"/>')
    text(80, y, "track cut", 12)
    add(f'<path d="M160 {y-4}h30" stroke="#0969da" stroke-width="4" stroke-linecap="round"/>'); text(198, y, "wire link", 12)
    add(f'<rect x="275" y="{y-10}" width="10" height="10" fill="#d4a72c"/>'); text(292, y, "pin", 12)
    add(f'<circle cx="340" cy="{y-5}" r="6" fill="none" stroke="#bf8700" stroke-width="1.5"/>')
    text(352, y, 'use these holes instead if the ESP32\'s pin rows are 0.9" apart', 12)
    text(58, y + 26, "Viewed from the component side. Strips run left-right.", 12, fill="#57606a")
    add('</svg>')
    OUT.write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    for col in ESP_L:
        problems = check(col)
        if problems:
            raise SystemExit(f"layout check failed (left header in column {col}):\n  " + "\n  ".join(problems))
    print("layout check: every connection right, nothing extra, with either ESP32 pin spacing")
    draw()
    print(f"wrote {OUT}")
