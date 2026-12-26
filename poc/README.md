# Proof of concept

Printable cases for the stripboard prototypes. They are kept apart from the real
design (the round PCB in `hardware/`), which will get its own case.

| Case | For | Outside size | Model |
|---|---|---|---|
| [Sensor node](#case-for-the-stripboard-node) | Stripboard node on 2×AA | 100 × 61 × 22 mm, plus ears | `case/sensor-case.scad` |
| [Receiver](#case-for-the-receiver) | ESP32 receiver test board | 117 × 62 × 32 mm, plus antenna | `receiver-case/receiver-case.scad` |

Both are parametric OpenSCAD models of a base and a snap-on lid. They are for
indoor or sheltered use only: the vents are open, so rain will get in. The
outdoor case belongs with the PCB (see
[Future plans](../docs/future-plans.md#3-case)).

## Case for the stripboard node

It holds:

- the 8 × 24 hole stripboard ([layout](../docs/wiring.md#stripboard-layout-sensor-node), shown below)
- a wired 2×AA battery box, 60 × 33 × 15 mm
- the STX882 transmitter on wires
- a GY-21 or SHT40 breakout on wires

| Base with the parts in place | Base |
|---|---|
| ![Sensor case with parts](case/assembly.png) | ![Sensor case base](case/base.png) |

In the first picture, silver is the battery box, brown the stripboard, dark grey
its tallest part, green the transmitter and purple the sensor.

![Stripboard layout](stripboard-layout.svg)

```
  sensor chamber   divider        electronics          end bay
 +--------------+--+----------------------------------+--------+
 | vents        |  |  stripboard on 4 standoffs       |        |  <- front
 |  [sensor]    |  |-------------- rib ---------------| spare  |
 | vents        |  |  [2xAA battery box]              | wire   |
 |              |  |                                  |[STX882]|-- antenna slot
 +--------------+--+----------------------------------+--------+
  ear                                                       ear
```

- The sensor has its own chamber, vented through the walls, floor and lid.
  A wall (closed off at the top by a rib on the lid) keeps it away from heat
  from the board and transmitter. The four sensor wires pass through a notch
  in that rib.
- The stripboard sits on four corner standoffs that clear the solder joints.
  The walls, the divider, a low rib and an end stop hold it in place.
- The battery box lies flat beside the stripboard. To change the batteries, take
  the lid off and lift the box out.
- The transmitter stands on its long edge in the end bay. The battery leads pass
  through the gaps beside the stop.
- The antenna leaves through a slot in the far end wall. The slot is open at
  the top, so you can drop the wire in without unsoldering it.
- Ears on each end take M3 or No.4 screws for wall mounting (`ears = false`
  removes them).

### Sizes to check for the sensor case

Measure your parts with calipers and set these at the top of the file:

| Parameter | What to measure | Default |
|---|---|---|
| `vero_l`, `vero_w` | Cut stripboard, length along the strips × width | 62 × 21 |
| `vero_under` | Height of the solder joints and wire links under the board, plus ~1 mm | 2.5 |
| `vero_top` | Tallest part above the board (socketed chip, capacitor, header) | 12 |
| `batt_l`, `batt_w`, `batt_h` | 2×AA box, including any switch, lid and screw heads | 60 × 33 × 15 |
| `tx_l`, `tx_w`, `tx_h` | STX882 module, including pins and wires | 22 × 10 × 5 |
| `sens_l`, `sens_w` | Sensor breakout (Adafruit SHT40 is 25.4 × 17.8) | 15 × 12 |

## Case for the receiver

It holds the [stripboard receiver test board](../docs/wiring.md#stripboard-receiver-test-board)
with:

- a 38-pin ESP32 in its sockets, up to 55.5 mm long
- the optional GY-21 on its header
- an SRX882 radio on jumper wires, with its coil antenna

| Base with the parts in place | Base |
|---|---|
| ![Receiver case with parts](receiver-case/receiver-assembly.png) | ![Receiver case base](receiver-case/receiver-base.png) |

In the first picture, brown is the stripboard and the coil antenna, black the
ESP32 and the jumper plugs, and blue the GY-21 (on the board) and the radio (in
the end bay).

- The board rests on ledges with the ESP32 fitted. Low stops take the push of
  the USB plug, and three posts on the lid stop the board lifting.
- The USB socket faces an opening in the front wall.
- The radio lies in the bay past the end of the board. The antenna's straight
  lead drops into a slot in the end wall, so the coil sits outside.
- There are vents around the ESP32 and the GY-21. The sensor shares the space
  with the ESP32, so expect it to read a little high.
- If the lid won't close, don't force it: a post or the lid is probably pressing
  on a jumper wire.

An RXB6 standing upright in its socket hasn't been checked against this case.
Measure its height against `top_clear` first.

### Sizes to check for the receiver case

| Parameter | What to measure | Default |
|---|---|---|
| `board` | Stripboard, length along the strips × width × thickness | 77 × 52 × 1.6 |
| `under` | Longest solder joint under the board, plus a little | 4 |
| `top_clear` | Board top to the highest point of the jumper wires | 22 |
| `esp_l`, `esp_over` | ESP32 length, and how far it sticks out past the front edge | 55, 3 |
| `usb_z` | Board top to the centre of the USB socket, ESP32 plugged in | 14 |
| `radio` | SRX882 width × length × thickness | 11.5 × 33 × 5 |

The model stops with an error if the ESP32 is too long or the USB opening is too
high.

## The snap-on lids

Bumps on the lid's lip click into grooves in the base walls. To open a case,
twist a flat screwdriver in the slot under the lid. The slot is at the antenna
end of the sensor case, and at the end away from the antenna on the receiver
case.

| Problem | Change | Reprint |
|---|---|---|
| Lid too stiff to open or close | Reduce `snap_catch` (0.35) | Lid only |
| Lid doesn't click firmly | Increase `snap_catch` | Lid and base |
| Lid too tight or too loose in the walls | `fit`, the gap per side (0.15) | Lid only |

## Rendering and printing

1. Open the file in OpenSCAD. `part = "assembly"` shows the parts in place and
   the lid lifted, so you can check the fit. The console prints the outside size.
2. Export the `base` and `lid` parts as STL files. To put both on one plate, use
   `both` for the sensor case or `print` for the receiver case.
3. Print the base upright and the lid plate-down, as exported. Neither needs
   supports.

Suggested settings: PLA or PETG, 0.2 mm layers and a 0.4 mm nozzle. The sensor
case takes about 2 hours and 40 g, and the receiver case about 2½ hours and 55 g.

From the command line, in this folder:

```sh
openscad -D 'part="base"' -o base.stl case/sensor-case.scad
openscad -D 'part="lid"'  -o lid.stl  case/sensor-case.scad
openscad -D 'part="base"' -o receiver-base.stl receiver-case/receiver-case.scad
openscad -D 'part="lid"'  -o receiver-lid.stl  receiver-case/receiver-case.scad
```
