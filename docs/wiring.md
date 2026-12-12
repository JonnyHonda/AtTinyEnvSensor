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

## Antennas

A straight 17.3 cm piece of solid-core wire (a quarter wavelength at 433.92 MHz)
on both transmitter and receiver. Keep it straight and away from the batteries
and ground wiring where possible; range drops sharply with no antenna at all.
