# Wiring

## Sensor node

![Sensor node schematic](images/sensor-schematic.svg)

U2 can be an SHT40 or a GY-21 (HTU21D/SHT21) board: both use the pins VIN, GND,
SCL and SDA. Build the matching firmware (see [Sensors](sensors.md)).

VCC and GND symbols all join the same battery rails. Blue labels are net names:
pins with the same label are connected (J1 is wired to U1 this way).

Pin-level summary:

```
                 ATtiny85
              +-----\/-----+
   (ISP RST) -| 1 PB5  VCC 8|- Battery +  --- 100nF --- GND
     unused  -| 2 PB3  PB2 7|- sensor SCL
     unused  -| 3 PB4  PB1 6|- STX882 DATA
        GND  -| 4 GND  PB0 5|- sensor SDA
              +-------------+

sensor VIN -> Battery +      STX882 VCC -> Battery +
sensor GND -> GND            STX882 GND -> GND, ANT -> 17.3 cm wire
```

Fit the 10 µF capacitor across the battery terminals.

No voltage regulator: everything runs straight off the cells (3.2 V fresh → ~2.0 V flat).
The transmitter draws nothing measurable while its DATA pin is low.

PB0/PB1/PB2 double as the ISP MOSI/MISO/SCK pins, so you can reprogram in-circuit
(the transmitter will chirp during upload, which is harmless). See
[Programming the ATtiny85](programming.md#reprogramming-a-finished-sensor-in-place).

## Stripboard layout (sensor node)

![Stripboard layout](images/stripboard-layout.svg)

Board size: 8 strips × 24 holes. Columns are numbered 1–24 from the left and
rows A–H from the top, **viewed from the component side**.

The ATtiny85 sits across a cut, so each of its rows carries two different nets:

| Row | Left of cut (cols 1–4) | Right of cut (cols 6–24) |
|---|---|---|
| A | – | – (spare) |
| B | RESET (whole strip) | |
| C | pin 1 RESET | pin 8 **VCC** |
| D | pin 2 (unused) | pin 7 **SCL / SCK** |
| E | pin 3 (unused) | pin 6 **DATA / MISO** |
| F | pin 4 GND | pin 5 **SDA / MOSI** |
| G | **GND** (whole strip) | |
| H | – | – (spare) |

### Track cuts

Cut **column 5 on rows C, D, E and F** (4 cuts, under the chip). Do **not** cut
rows B or G.

When you turn the board over to cut from the copper side, it is mirrored
left-to-right: column 5 is then 5th from the **right**. Check every cut with a
multimeter afterwards. Pin 1 must not connect to pin 8, 2 to 7, 3 to 6, or 4 to 5.

### Wire links

| Link | From | To | Joins |
|---|---|---|---|
| 1 | C2 | B2 | RESET (pin 1) to row B |
| 2 | F3 | G3 | GND (pin 4) to row G |

### Components

| Ref | Part | Holes | Notes |
|---|---|---|---|
| U1 | 8-pin DIP socket | C4–F4, C7–F7 | Notch towards row B, pin 1 at C4 |
| C2 | 100 nF | C9, G9 | Bend the leads to span 4 rows |
| J1 | 6-pin straight header | B11–G11 | RST, VCC, SCK, MISO, MOSI, GND (top to bottom) |
| U2 | wires to sensor breakout | C15 VIN, D15 SCL, F15 SDA, G15 GND | SHT40 or GY-21 (same pin names). Use any wire length; mount the sensor away from the battery |
| STX882 | wires to module | C18 VCC, E18 DATA, G18 GND | Check your module's pin labels |
| C1 | 10 µF | C21, G21 | |
| BT1 | battery leads | C23 red (+), G23 black (−) | Holder switch in the red lead |

J1 is a single-row header, so connect the USBasp or Arduino with jumper wires using
the pin names. See [Programming the ATtiny85](programming.md).

### Build order

1. Make the 4 track cuts and check them with a meter.
2. Fit the two wire links.
3. Fit the IC socket, capacitors and J1 header.
4. Fit the battery, sensor and STX882 wires.
5. Before inserting the chip, power up and check for about 3 V between sockets
   C7 (VCC) and F4 (GND).
6. Insert the ATtiny85, pin 1 (dot) at C4.

## Receiver

Either receiver module works with the same firmware.

![Receiver schematic](images/receiver-schematic.svg)

### RXB6

| RXB6 | ESP32 |
|---|---|
| VCC | 3V3 |
| GND | GND |
| DATA (either DATA pin) | GPIO4 |
| ANT | 17.3 cm wire |

### SRX882

The SRX882 often comes in a kit with the STX882 transmitter. Wire it like the
RXB6, plus the **CS** (enable) pin:

| SRX882 | ESP32 |
|---|---|
| VCC | 3V3 |
| GND | GND |
| DATA | GPIO4 |
| **CS** | **3V3** |
| ANT (either one) | 17.3 cm wire or the supplied coil antenna |

- **CS** is an active-high enable. Low puts the receiver to sleep. Some boards
  enable it when left floating, but tie it to 3V3 so it can't drift low and
  silently stop reception.
- Pin order differs between module versions, so wire by the labels printed on
  the board, not by position.
- The module has two ANT pads. Connect the antenna to one only.
- The coil antenna is compact and fine indoors. A straight 17.3 cm wire usually
  gives more range.

### Stripboard receiver test board

An ESP32 and an RXB6 in sockets on one board, for testing nodes. A jumper
switches GPIO4 between the RXB6 and the loopback transmitter on GPIO5, so you
can test the receiver with or without the radio.

![Receiver stripboard layout](images/receiver-stripboard.svg)

Board size: 20 strips × 30 holes (about 51 × 76 mm). Columns are numbered 1–30
from the left and rows A–T from the top, **viewed from the component side**.
The drawing is made by `hardware/gen_receiver.py`, which also checks every
connection.

There is a [printable case](../poc/README.md#case-for-the-receiver) for this board.

It is drawn for the 38-pin AZ-Delivery ESP32 DevKit. **Check two things on your
own parts before soldering:**

- **ESP32:** with the USB at the bottom, the left header must read 3V3 at the
  top down to V5, and the right one GND down to CLK. The two rows of pins are
  1.0" apart on some boards and 0.9" on others. Rest it in the holes: with its
  right header in column 14, the left one lands in column 4 or column 5. Both
  work.
- **RXB6:** the labels must read ANT, GND, GND, VCC, VCC, (pin 6), DATA, GND
  from pin 1 to pin 8, with all eight pins 0.1" apart. Batches differ. Pin 6 can
  be DATA, RSSI or an enable pin, so it isn't connected.

#### Track cuts

| Column | Rows | Cuts | Where |
|---|---|---|---|
| 9 | B to T | 19 | Under the ESP32, between its headers |
| 16 | C, D, E, F, G, M, O | 7 | Frees those strips for the RXB6 and JP1 |
| 16 | R, S, T | 3 | Keeps the ESP32's flash pins off long strips. **Essential with the GY-21** |
| 25 | I | 1 | Keeps the antenna strip short |

Do **not** cut row A, or rows B, H, K or N at column 16. From the copper side
the board is mirrored, so columns 9, 16 and 25 are the 9th, 16th and 25th from
the **right**.

#### Wire links

| Link | From | To | Joins |
|---|---|---|---|
| 1 | A2 | B2 | ESP32 3V3 to row A |
| 2 | A23 | E23 | 3V3 to RXB6 pin 5 (VCC) |
| 3 | E24 | F24 | RXB6 pins 4 and 5 (VCC) |
| 4 | G24 | H24 | RXB6 pin 3 to GND |
| 5 | C19 | M19 | RXB6 DATA to JP1 |
| 6 | K18 | O18 | GPIO5 to JP1 |
| 7 | B22 | H22 | The two GND strips |
| 8 | F23 | T23 | 3V3 to the GY-21's VIN |
| 9 | H17 | S17 | GND to the GY-21 |
| 10 | L24 | R24 | GPIO17 to the GY-21's SCL |

Links 8 to 10 are only for the optional [GY-21 sensor](#optional-gy-21-sensor).
Use insulated wire for links 2 and 5 to 10, which cross other strips.

#### Components

| Ref | Part | Holes | Notes |
|---|---|---|---|
| A1 | ESP32 DevKit on two 19-way female headers | B4–T4 (or B5–T5), B14–T14 | USB towards row T |
| U1 | RXB6 in an 8-way female header | B27–I27 | Upright, **ANT (pin 1) at I27**, GND (pin 8) at B27 |
| JP1 | 3-pin header and jumper | M21–O21 | DATA, GPIO4, GPIO5 |
| C1 | 10 µF | A20 (+), B20 (−) | |
| C2 | 100 nF | F25, H25 | |
| U2 | GY-21 sensor (optional) in a 4-way female header | Q29–T29 | SDA at Q29, VIN at T29 |
| Antenna | 17.3 cm wire | I29 | Keep it straight and away from the ESP32 |

#### Using an SRX882 instead

The board also works with an [SRX882](#srx882). Don't plug it into the RXB6
socket: its pins are laid out differently. Fit a plain 8-way pin header at
B27–I27 and use jumper wires, going by the labels printed on the module:

| SRX882 | Header hole | Net |
|---|---|---|
| DATA | C27 | GPIO4, through JP1 |
| VCC | E27 | 3V3 |
| **CS** | **F27** | 3V3. Without it the receiver may stay asleep |
| GND | H27 | GND |
| ANT (one pad only) | – | Solder the antenna to the module, and leave I29 empty |

Never connect anything to the ESP32's SD0–SD3, CMD or CLK pins (rows Q to T):
its flash chip uses them.

#### Optional GY-21 sensor

A GY-21 (HTU21D, SHT21 or Si7021) fits in the bottom-right corner, so the
receiver can measure its own room. It needs links 8 to 10 and no extra cuts, so
it can be added to a finished board. The receiver finds it by itself and shows it
in [Home Assistant](building.md#home-assistant) as "ATtiny receiver".

| GY-21 | Hole | ESP32 |
|---|---|---|
| SDA | Q29 | GPIO15, straight along row Q |
| SCL | R29 | GPIO17 (link 10) |
| GND | S29 | GND (link 9) |
| VIN | T29 | 3V3 (link 8) |

- Lay it flat with the chip side up and its body to the **left** of the pins.
  Check the labels read SDA, SCL, GND, VIN from top to bottom, as some boards
  use another order.
- GPIO15 is a strapping pin, but the GY-21's pull-up holds it high, which is
  its normal level at boot.
- The ESP32 warms the air around it, so expect readings a little high.
- Before adding links 8 to 10, check that the three cuts at R16, S16 and T16 are
  clean. A bridge there would connect the ESP32's flash pins to power or ground.
- After adding them, S29 (GND) must not beep to T29 (3V3). Then plug in USB and
  check that T29 to S29 reads **+3.3 V** before fitting the sensor.

#### Checks before first use

With the ESP32, GY-21 and RXB6 out, check with a meter:

1. **No shorts.** These must not beep to each other: 3V3 (A1), GND (B17), DATA
   (M21), GPIO4 (N21), GPIO5 (O21) and ANT (I29).
2. **No bridges.** No strip may beep to the one beside it, apart from A–B on the
   left of column 9 (3V3), and E–F (VCC) and G–H (GND) on the right of
   column 16.
3. **The cuts.** On rows B–T, the ESP32's two header holes must not beep to each
   other.
4. **Supply.** Fit the ESP32 alone and plug in USB. RXB6 socket E27 to H27 must
   read **+3.3 V**. Unplug USB, then fit the RXB6.

#### Using JP1

| Jumper | GPIO4 listens to | Firmware |
|---|---|---|
| M–N | RXB6 | `pio run -t upload` (normal) or `pio run -e pulselog -t upload` |
| N–O | GPIO5 | `pio run -e loopback -t upload` or `-e pulselog-loopback` |

Start with the loopback test. If it decodes, the ESP32 and firmware are good,
and anything that fails with the jumper on M–N is in the radio link.

To test a node without the radio, take both radio modules off, keep the jumper
on M–N, and join the node's DATA wire to C27 and its GND to H27. Leave the
node's VCC unconnected, because it has its own battery.

### Pin choice

To use a different GPIO, change `RX_PIN` in `receiver/src/main.cpp`. Avoid the
ESP32's strapping pins (0, 2, 12, 15) and the flash pins (6–11). GPIO4, GPIO5,
GPIO18 and GPIO19 are safe choices.

## Breadboard test rig (node and receiver together)

One full-size (830-point, 63-column) breadboard holds a complete sensor node and
the receiver's radio, so you can test the whole link on the bench before
building the stripboard.

![Breadboard layout](images/breadboard-layout.svg)

Columns are numbered 1–63 from the left and rows a–j from the top. The node
uses columns 1–30, the receiver columns 35–63.

The two power supplies are kept apart:

| Rails | Supply | Used by |
|---|---|---|
| Top + / − | 2×AA battery (~3 V) | Sensor node |
| Bottom + / − | ESP32 3V3 and GND | Receiver |

On some breadboards the rails are split halfway along, which can leave the
optional links (columns 32/33) cut off from one side. Check with a meter
before relying on them, and bridge the split with a short wire if needed.

### Sensor node (columns 1–30)

| Part | Holes | Notes |
|---|---|---|
| ATtiny85 | pins 1–4 in f7–f10, pins 8–5 in e7–e10 | Straddles the centre gap, notch to the left, pin 1 at f7 |
| Wire | a7 → top + | VCC (pin 8) |
| C2 100 nF | b7 → top − | As close to the chip as possible |
| Wire | h10 → top − | GND (pin 4) |
| C1 10 µF | across the top rails, column 3 | |
| Battery leads | red → top +, black → top − | Holder switch in the red lead |
| GY-21 or SHT40 | VIN c14, GND c15, SCL c16, SDA c17 | Wires a14 → top +, a15 → top − |
| Wire | b16 → b8 | SCL (PB2) |
| Wire | b17 → b10 | SDA (PB0) |
| STX882 | VCC c21, DATA c22, GND c23 | Wires a21 → top +, a23 → top − |
| Wire | b22 → b9 | DATA (PB1) |
| Antenna | STX882 ANT pad | 17.3 cm wire |

The ISP pins are free holes on the chip's columns, so you can reprogram with
jumper wires without moving anything (for an Arduino Nano, see
[Arduino Nano on the breadboard test rig](programming.md#arduino-nano-on-the-breadboard-test-rig)):

| ISP | Hole |
|---|---|
| RESET | j7 |
| SCK | d8 |
| MISO | d9 |
| MOSI | d10 |
| VCC / GND | top + / top − |

Take the batteries out (or switch them off) while the programmer is connected.

### Receiver (columns 35–63)

The ESP32 dev board stays off the breadboard. Most are too wide to leave any
free holes beside their pins. Join it with three female-to-male jumper wires.

| Part | Holes | Notes |
|---|---|---|
| RXB6 | ANT g50, GND g51, GND g52, VCC g53, VCC g54, DATA g55, DATA g56, GND g57 | Module standing upright |
| Wire | j51 → bottom − | GND |
| Wire | j53 → bottom + | VCC |
| Antenna | i50 | 17.3 cm wire, straight in to the ANT column |
| C3 10 µF (optional) | across the bottom rails, column 46 | Smooths the ESP32's 3V3 for the receiver |
| ESP32 3V3 | bottom + | |
| ESP32 GND | bottom − | |
| ESP32 GPIO4 | j55 | Receiver DATA |

For an SRX882, plug it in at the same place and wire VCC, GND and DATA by its
labels, plus **CS → bottom +** (see [SRX882](#srx882)).

The pin orders shown for the modules are the common ones, but they vary
between batches. Plug each module in, then wire it by the labels printed on
the board.

### Optional power links

Two links from column 32/33 top rails to the bottom rails (dashed in the
drawing) run the node off the ESP32's 3V3, so you don't need batteries for a
quick test. Fit both or neither.

- Never fit them with batteries in. The cells and the ESP32 regulator would
  fight.
- Never fit them with a USBasp set to 5 V connected. It would feed 5 V into
  the ESP32's 3V3 pin.
- The battery reading the node reports will be the ESP32's 3.3 V, not a
  battery voltage.

### Using it

1. Flash the receiver as usual and open the serial monitor.
2. Flash the node (`-DNODE_ID=...`), then power it from the batteries or the
   links.
3. A `node N:` line should appear within a few seconds of power-up, then every
   ~5 minutes.

The transmitter and receiver are only a few centimetres apart. The RXB6 copes
with this, but if frames are missed, take the antenna off the STX882 or point
the two antennas away from each other. Keep the ESP32 away from the RXB6, as
its WiFi can drown out weak signals.

For the loopback test (`pio run -e loopback`), pull the RXB6's DATA wire off
GPIO4 before fitting the GPIO5 → GPIO4 jumper, so the two outputs don't fight.

### Two-breadboard link test

To find out whether a fault is in the firmware or in the radios, split the rig
over two breadboards about a metre apart: the node (columns 1–30) on one, the
RXB6 and ESP32 (columns 35–63) on the other. Each board keeps its own supply,
batteries for the node and the ESP32's 3V3 for the receiver. Leave the
optional power links out.

For quicker results, build the node with a short interval so you don't wait
5 minutes between packets:

```sh
cd sensor-node
PLATFORMIO_BUILD_FLAGS="-DNODE_ID=1 -DINTERVAL_S=16" pio run -t upload
```

Flash the normal interval again when you're done.

#### Step 1: receiver alone

Run the [loopback test](building.md#loopback-test-no-sensor-needed) first, to
check the ESP32 and its firmware decode correctly.

#### Step 2: wired link (radios bypassed)

Run a pair of wires, about a metre long, between the boards:

| Node board | Receiver |
|---|---|
| ATtiny85 PB1 (pin 6): hole b9, or the STX882 DATA column 22 | ESP32 GPIO4 |
| Top − rail (node GND) | ESP32 GND |

- **The ground wire is essential.** With separate supplies the data signal has
  nothing to be measured against without it. Twisting the pair together helps,
  but at 1000 bit/s a metre of plain wire is fine.
- **Never join the two VCCs.** Each board keeps its own supply.
- **Pull the RXB6's DATA wire off GPIO4** first, or it will fight the ATtiny's
  output. The STX882 can stay fitted.
- **Disconnect the programmer before fitting the link.** An Arduino Nano or a
  USBasp set to 5 V puts 5 V on the node's rail, and 5 V on GPIO4 is beyond
  the ESP32's rating. Run the node from its batteries only.

The ATtiny's high level on 3 V batteries is well above the ESP32's input
threshold, so no level shifting is needed. A `node N:` line on the serial
monitor shows the node firmware and the receiver's decoder work together.

#### Step 3: over the air

Take both wires out, put the RXB6's DATA back on GPIO4, and fit both antennas.
With the boards a metre apart, the receiver is no longer overloaded the way it
can be on a single board. Once packets arrive at a metre, move the boards
further apart to get a feel for the range.

#### Reading the results

| Loopback | Wired | Radio | Fault is in |
|---|---|---|---|
| ✗ | – | – | Receiver firmware or ESP32 |
| ✓ | ✗ | – | Node: power, firmware, fuses or clock, PB1 wiring |
| ✓ | ✓ | ✗ | Radio modules, their wiring or antennas |
| ✓ | ✓ | ✓ | Everything works |

#### If the node sends but nothing decodes: check its supply

Measure the supply **at the chip's legs, pin 8 to pin 4, with the node
running**, not across the battery on its own. A meter draws almost nothing,
so a flat coin cell can read a healthy 3.2 V on its own and collapse to about
1 V once it's powering the node. A bad breadboard contact between the rails and
the chip's columns does the same.

An ATtiny85 needs at least 1.8 V. Below that it limps along. Symptoms seen on
a node running at about 1 V:

- A bright LED flash on PB1 at power-up, then dim, flickery flashes at the
  5-minute sends.
- About 1 V on PB1 between packets, where it should be 0 V.
- Only 2–50 µs spikes in the receiver's [pulse log](building.md#pulse-log-signal-diagnostics),
  and no decodes.
- Programming through an Arduino Nano still works, because its USB supply holds
  the voltage up.

If pin 8 to pin 4 reads well under 3 V, follow the voltage back towards the
battery (rails, then the holes beside the chip, then the legs) to find where it
drops.

## Antennas

A straight 17.3 cm piece of solid-core wire (a quarter wavelength at 433.92 MHz)
on both transmitter and receiver. Keep it straight and away from the batteries
and ground wiring where possible; range drops sharply with no antenna at all.
