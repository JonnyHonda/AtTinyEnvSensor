#!/usr/bin/env python3
"""Generate docs/images/programmer-stripboard.svg: a stripboard ISP programmer
with an Arduino Nano (running ArduinoISP) built in, and sockets for an
ATtiny85 and an ATtiny84 (see docs/programming.md, "Stripboard programmer").

Hole positions are set in the tables below, so keep the tables in
docs/programming.md in step when you move anything. check() at the bottom
works out which pins each strip joins and fails if any ISP pin is wrong.

    python3 hardware/gen_programmer.py
"""
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "docs" / "images" / "programmer-stripboard.svg"

COLS = 30
ROWS = "ABCDEFGHIJKLMNOPQRSTUV"
P = 30                      # hole pitch in px (0.1")


def X(c): return 40 + c * P
def Y(r): return 90 + ROWS.index(r) * P


# ISP bus strips, top to bottom. They run from column 1 to the ATtiny85, whose
# left-hand pins (5-8) land straight on MOSI, MISO, SCK and VCC.
BUS = {"B": "GND", "C": "MOSI", "D": "MISO", "E": "SCK", "F": "VCC", "G": "RESET"}

# Arduino Nano across rows H-V, USB at the bottom (off the board edge),
# components up. Headers are 0.6" apart. Pin order as printed on a common
# Nano clone: with USB on the left, D12 ... TX1 along the top edge and
# D13 ... VIN along the bottom.
NANO_L, NANO_R, NANO_TOP = 4, 10, "H"
NANO_LEFT_PINS = ["TX1", "RX0", "RST", "GND", "D2", "D3", "D4", "D5", "D6", "D7",
                  "D8", "D9", "D10", "D11", "D12"]
NANO_RIGHT_PINS = ["VIN", "GND", "RST", "5V", "A7", "A6", "A5", "A4", "A3", "A2",
                   "A1", "A0", "REF", "3V3", "D13"]

# ATtiny85 turned round (pin 1 bottom right, notch towards row G), so its
# pins 5-8 face the bus strips.
T85 = {"left": 26, "right": 29, "top": "C", "pins": 4, "rotated": True}
# ATtiny84 on strips of its own beside the Nano, notch towards row G.
T84 = {"left": 19, "right": 22, "top": "H", "pins": 7, "rotated": False}

CUTS = ([(7, r) for r in "HIJKLMNOPQRSTUV"]      # between the Nano's headers
        + [(15, r) for r in "HIJKLMN"]           # Nano strips / ATtiny84 strips
        + [(20, r) for r in "HIJKLMN"]           # under the ATtiny84
        + [(27, r) for r in "CDEF"])             # under the ATtiny85

# (column, from row, to row, what it joins)
LINKS = [
    (1, "T", "G", "Nano D10 to RESET"),
    (2, "U", "C", "Nano D11 to MOSI"),
    (3, "V", "D", "Nano D12 to MISO"),
    (12, "I", "B", "Nano GND to GND"),
    (13, "K", "F", "Nano 5V to VCC"),
    (14, "V", "E", "Nano D13 to SCK"),
    (16, "H", "F", "ATtiny84 pin 1 to VCC"),
    (17, "K", "G", "ATtiny84 pin 4 to RESET"),
    (18, "N", "C", "ATtiny84 pin 7 to MOSI"),
    (23, "H", "B", "ATtiny84 pin 14 to GND"),
    (24, "M", "E", "ATtiny84 pin 9 to SCK"),
    (25, "N", "D", "ATtiny84 pin 8 to MISO"),
    (30, "C", "B", "ATtiny85 pin 4 to GND"),
    (30, "F", "G", "ATtiny85 pin 1 to RESET"),
]

# (ref, value, column, from row, to row): from row is + for C3.
CAPS = [("C1", "100 nF", 22, "B", "F"), ("C2", "100 nF", 19, "B", "F"),
        ("C3", "10 µF", 11, "J", "I")]

J1_COL = 6                  # 6-pin header down rows B-G

out = []
def add(s): out.append(s)


def label(x, text, sub, y=60):
    add(f'<text x="{x}" y="{y}" text-anchor="middle" font-weight="bold">{text}</text>')
    add(f'<text x="{x}" y="{y+14}" text-anchor="middle" fill="#57606a" font-size="11">{sub}</text>')


def chip_pins(spec):
    """{pin number: (column, row)} for a DIP socket."""
    n = spec["pins"]
    rows = ROWS[ROWS.index(spec["top"]):ROWS.index(spec["top"]) + n]
    pins = {}
    for i, r in enumerate(rows):
        if spec["rotated"]:
            pins[n + 1 + i] = (spec["left"], r)
            pins[n - i] = (spec["right"], r)
        else:
            pins[i + 1] = (spec["left"], r)
            pins[2 * n - i] = (spec["right"], r)
    return pins


def chip(spec):
    l, r = X(spec["left"]), X(spec["right"])
    pins = chip_pins(spec)
    top = Y(spec["top"])
    bottom = top + (spec["pins"] - 1) * P
    add(f'<rect x="{l-13}" y="{top-15}" width="{r-l+26}" height="{bottom-top+30}" rx="3" '
        f'fill="#1f2328" fill-opacity="0.08" stroke="#1f2328" stroke-width="2"/>')
    cx = (l + r) / 2
    ny, sweep = (bottom + 15, 1) if spec["rotated"] else (top - 15, 0)
    add(f'<path d="M{cx-8} {ny}a8 8 0 0 {sweep} 16 0" fill="none" stroke="#1f2328" stroke-width="2"/>')
    for num, (c, row) in pins.items():
        x, y = X(c), Y(row)
        add(f'<rect x="{x-5}" y="{y-5}" width="10" height="10" fill="#8c959f"/>')
        if c == spec["left"]:
            add(f'<text x="{x-13}" y="{y+4}" text-anchor="end" font-size="9" fill="#57606a">{num}</text>')
        else:
            add(f'<text x="{x+13}" y="{y+4}" font-size="9" fill="#57606a">{num}</text>')
    return cx


def nano_pins():
    rows = ROWS[ROWS.index(NANO_TOP):ROWS.index(NANO_TOP) + 15]
    pins = {}
    for r, name in zip(rows, NANO_LEFT_PINS):
        pins[("L", name)] = (NANO_L, r)
    for r, name in zip(rows, NANO_RIGHT_PINS):
        pins[("R", name)] = (NANO_R, r)
    return pins


def nano():
    l, r = X(NANO_L), X(NANO_R)
    top = Y(NANO_TOP)
    bottom = top + 14 * P
    add(f'<rect x="{l-15}" y="{top-18}" width="{r-l+30}" height="{bottom-top+36}" rx="4" '
        f'fill="#0969da" fill-opacity="0.10" stroke="#0969da" stroke-width="2"/>')
    # USB connector, hanging off the bottom edge of the board.
    cx = (l + r) / 2
    add(f'<rect x="{cx-30}" y="{bottom+8}" width="60" height="44" rx="3" fill="#8c959f" stroke="#57606a"/>')
    add(f'<text x="{cx}" y="{bottom+36}" text-anchor="middle" font-size="11" fill="#ffffff">USB</text>')
    used = {"GND", "5V", "D13", "D10", "D11", "D12", "RST"}
    for (side, name), (c, row) in nano_pins().items():
        x, y = X(c), Y(row)
        add(f'<rect x="{x-5}" y="{y-5}" width="10" height="10" fill="#d4a72c"/>')
        weight = ' font-weight="bold"' if name in used else ''
        fill = "#1f2328" if name in used else "#57606a"
        if side == "L":
            add(f'<text x="{x+11}" y="{y+4}" font-size="10" fill="{fill}"{weight}>{name}</text>')
        else:
            add(f'<text x="{x-11}" y="{y+4}" text-anchor="end" font-size="10" fill="{fill}"{weight}>{name}</text>')
    return cx


def draw():
    height = Y(ROWS[-1]) + 150
    width = X(COLS) + 190
    add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
        f'height="{height}" font-family="Helvetica, Arial, sans-serif" font-size="12">')
    add('  <title>Programmer stripboard layout: Arduino Nano, ATtiny85 and ATtiny84</title>')
    add(f'<rect width="{width}" height="{height}" rx="8" fill="#ffffff"/>')
    board_bottom = Y(ROWS[-1]) + 22
    add(f'<rect x="48" y="68" width="{X(COLS)-48+22}" height="{board_bottom-68}" rx="4" '
        f'fill="#f3e9d2" stroke="#b59b6a"/>')

    for r in ROWS:
        add(f'<rect x="52" y="{Y(r)-9}" width="{X(COLS)-52+18}" height="18" rx="3" fill="#e2a868" opacity="0.55"/>')
        add(f'<text x="36" y="{Y(r)+4}" text-anchor="middle" fill="#57606a">{r}</text>')
        for c in range(1, COLS + 1):
            add(f'<circle cx="{X(c)}" cy="{Y(r)}" r="3" fill="#ffffff" stroke="#9a7b4f"/>')
    for c in range(1, COLS + 1):
        add(f'<text x="{X(c)}" y="{board_bottom+18}" text-anchor="middle" fill="#57606a" font-size="10">{c}</text>')

    for c, r in CUTS:
        x, y = X(c), Y(r)
        add(f'<path d="M{x-7} {y-7}l14 14M{x-7} {y+7}l14-14" stroke="#cf222e" stroke-width="3" stroke-linecap="round"/>')

    cx = nano()
    label(cx, "A1", "Arduino Nano", y=Y("V") + 82)
    label(chip(T85), "U1", "ATtiny85")
    chip(T84)
    mid = Y(T84["top"]) + 3 * P
    add(f'<text x="{X(COLS)+34}" y="{mid-3}" font-weight="bold">U2</text>')
    add(f'<text x="{X(COLS)+34}" y="{mid+12}" fill="#57606a" font-size="11">ATtiny84 strips</text>')

    for c, r1, r2, _ in LINKS:
        add(f'<path d="M{X(c)} {Y(r1)}V{Y(r2)}" stroke="#0969da" stroke-width="4" stroke-linecap="round"/>')
        for r in (r1, r2):
            add(f'<circle cx="{X(c)}" cy="{Y(r)}" r="4" fill="#0969da"/>')

    for ref, value, c, r1, r2 in CAPS:
        x, y1, y2 = X(c), Y(r1), Y(r2)
        add(f'<path d="M{x} {y1}V{y2}" stroke="#57606a" stroke-width="2"/>')
        h = min(44, abs(y2 - y1) - 8)
        add(f'<rect x="{x-11}" y="{(y1+y2)/2-h/2}" width="22" height="{h}" rx="6" fill="#ddb34a" stroke="#8a6d1d"/>')
        if ref == "C3":
            add(f'<text x="{x-9}" y="{y1+4}" text-anchor="end" font-size="12" font-weight="bold">+</text>')
            add(f'<text x="{x-9}" y="{y2+4}" text-anchor="end" font-size="12" font-weight="bold">−</text>')
        label(x, ref, value)

    x = X(J1_COL)
    add(f'<rect x="{x-11}" y="{Y("B")-13}" width="22" height="{Y("G")-Y("B")+26}" rx="2" fill="#1f2328"/>')
    for r, name in BUS.items():
        add(f'<rect x="{x-4}" y="{Y(r)-4}" width="8" height="8" fill="#d4a72c"/>')
        add(f'<text x="{x+16}" y="{Y(r)+4}" font-size="11">{name if name != "RESET" else "RST"}</text>')
    label(x, "J1", "ISP out")

    for r, name in BUS.items():
        add(f'<text x="{X(COLS)+34}" y="{Y(r)+4}" fill="#0969da" font-size="11">{name} strip</text>')

    ly = board_bottom + 112
    add(f'<path d="M63 {ly-11}l14 14M63 {ly+3}l14-14" stroke="#cf222e" stroke-width="3" stroke-linecap="round"/>')
    add(f'<text x="84" y="{ly}">track cut</text>')
    add(f'<path d="M190 {ly-4}h30" stroke="#0969da" stroke-width="4" stroke-linecap="round"/>')
    add(f'<text x="230" y="{ly}">wire link</text>')
    add(f'<text x="320" y="{ly}" fill="#57606a">Viewed from the component side. Strips run left–right. '
        f'Fit only one ATtiny at a time.</text>')
    add('</svg>')
    OUT.write_text("\n".join(out) + "\n")


def check():
    """Work out the nets from the strips, cuts and links, and check every
    ISP pin of the Nano and both sockets lands on the right bus strip."""
    parent = {}
    def find(a):
        parent.setdefault(a, a)
        while parent[a] != a:
            a = parent[a]
        return a
    def join(a, b): parent[find(a)] = find(b)

    cuts = set(CUTS)
    for r in ROWS:
        for c in range(1, COLS):
            if (c, r) not in cuts and (c + 1, r) not in cuts:
                join((c, r), (c + 1, r))
    for c, r1, r2, _ in LINKS:
        join((c, r1), (c, r2))
    bus = {name: find((1, r)) for r, name in BUS.items()}
    def net(hole):
        return next((n for n, root in bus.items() if find(hole) == root), None)

    want = {}
    for num, name in {1: "RESET", 4: "GND", 5: "MOSI", 6: "MISO", 7: "SCK", 8: "VCC"}.items():
        want[("ATtiny85", num)] = (chip_pins(T85)[num], name)
    for num, name in {4: "RESET", 14: "GND", 7: "MOSI", 8: "MISO", 9: "SCK", 1: "VCC"}.items():
        want[("ATtiny84", num)] = (chip_pins(T84)[num], name)
    npins = nano_pins()
    for key, name in {("R", "GND"): "GND", ("R", "5V"): "VCC", ("R", "D13"): "SCK",
                      ("L", "D10"): "RESET", ("L", "D11"): "MOSI", ("L", "D12"): "MISO"}.items():
        want[("Nano", key[1])] = (npins[key], name)

    problems = []
    for key, (hole, name) in want.items():
        if net(hole) != name:
            problems.append(f"{key} is on {net(hole)}, want {name}")
    wanted_holes = {hole for hole, _ in want.values()}
    others = [(f"ATtiny85 pin {n}", h) for n, h in chip_pins(T85).items()]
    others += [(f"ATtiny84 pin {n}", h) for n, h in chip_pins(T84).items()]
    others += [(f"Nano {s} {n}", h) for (s, n), h in npins.items()]
    for name, hole in others:
        if hole not in wanted_holes and net(hole):
            problems.append(f"{name} is on the {net(hole)} strip")
    if len(set(bus.values())) != len(bus):
        problems.append("two bus strips are joined")
    for ref, _, c, r1, r2 in CAPS:
        a, b = net((c, r1)), net((c, r2))
        if ref == "C3":
            rst = find(npins[("R", "RST")])
            gnd = find(npins[("R", "GND")])
            if find((c, r1)) != rst or find((c, r2)) != gnd:
                problems.append("C3 is not across the Nano's RST and GND")
        elif {a, b} != {"VCC", "GND"}:
            problems.append(f"{ref} is across {a} and {b}")
    if problems:
        raise SystemExit("layout check failed:\n  " + "\n  ".join(problems))
    print("layout check: every ISP pin on the right strip, nothing else on one")


if __name__ == "__main__":
    check()
    draw()
    print(f"wrote {OUT}")
