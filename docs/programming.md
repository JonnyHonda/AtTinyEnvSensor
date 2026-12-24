# Programming the ATtiny85

ISP uses six pins on the ATtiny85:

```
              +-----\/-----+
     RESET  -| 1        8 |-  VCC
            -| 2        7 |-  SCK
            -| 3        6 |-  MISO
       GND  -| 4        5 |-  MOSI
              +------------+
```

Easiest is a bare chip on a breadboard with a 100 nF capacitor across pins 8 and 4.

## USBasp

`sensor-node/platformio.ini` is set up for an Arduino Nano as ISP (below). For a
USBasp, replace its `upload_protocol`, `upload_port`, `upload_speed` and
`upload_flags` lines with:

```ini
upload_protocol = usbasp
upload_flags = -B 32
```

10-pin header, looking into the connector with the notch at the top:

```
  MOSI  1 ● ● 2  VCC
   NC   3 ● ● 4  GND
 RESET  5 ● ● 6  GND
  SCK   7 ● ● 8  GND
  MISO  9 ● ● 10 GND
```

| USBasp | ATtiny85 |
|---|---|
| 1 MOSI | 5 (PB0) |
| 5 RESET | 1 (PB5) |
| 7 SCK | 7 (PB2) |
| 9 MISO | 6 (PB1) |
| 2 VCC | 8 |
| 4/6/8/10 GND | 4 |

- **Voltage jumper:** 5 V is fine for a bare chip, or with a GY-21 connected (it
  has its own regulator). Use 3.3 V if a bare SHT40 is already connected, as it
  is only rated to 3.6 V.
- **"cannot set sck period" warning:** older USBasp firmware prints this. It is harmless.
- **Linux USB permissions:** install PlatformIO's udev rules once:
  ```sh
  curl -fsSL https://raw.githubusercontent.com/platformio/platformio-core/develop/platformio/assets/system/99-platformio-udev.rules | sudo tee /etc/udev/rules.d/99-platformio-udev.rules
  sudo udevadm control --reload-rules && sudo udevadm trigger
  ```

## Arduino Uno/Nano as ISP (default in `platformio.ini`)

1. Upload **File → Examples → 11.ArduinoISP → ArduinoISP** to the Arduino.
2. Wire:

   | Arduino | ATtiny85 |
   |---|---|
   | D10 | 1 (RESET) |
   | D11 | 5 (MOSI) |
   | D12 | 6 (MISO) |
   | D13 | 7 (SCK) |
   | 5V | 8 |
   | GND | 4 |

3. Put a **10 µF capacitor between the Arduino's RESET and GND** (negative leg
   to GND) so avrdude doesn't reset the Arduino. Fit it after uploading
   ArduinoISP.
4. `sensor-node/platformio.ini` already has these settings. Change
   `upload_port` if your Arduino is on another port:
   ```ini
   upload_protocol = stk500v1
   upload_port = /dev/ttyUSB0      ; a Nano; an Uno is usually /dev/ttyACM0
   upload_speed = 19200
   upload_flags =
       -P$UPLOAD_PORT
       -b$UPLOAD_SPEED
   ```

### Arduino Nano on the breadboard test rig

To program the chip in place on the
[breadboard test rig](wiring.md#breadboard-test-rig-node-and-receiver-together),
wire the Nano to these holes:

| Nano | Breadboard hole | ATtiny85 |
|---|---|---|
| D10 | j7 | 1 RESET |
| D11 | d10 | 5 MOSI (PB0) |
| D12 | d9 | 6 MISO (PB1) |
| D13 | d8 | 7 SCK (PB2) |
| 5V | top + rail | 8 VCC |
| GND | top − rail | 4 GND |

- **Take the batteries out** or switch them off first.
- **Don't fit the optional power links.** The Nano puts 5 V on the top rail,
  and the links would carry it into the ESP32's 3V3 pin.
- A GY-21 and the STX882 are fine at 5 V. A bare SHT40 is only rated to
  3.6 V, so unplug it while programming.

Nano-specific notes:

- Clone Nanos come with one of two bootloaders. In the Arduino IDE, try
  **Processor → "ATmega328P"** (115200 baud, on newer boards) first, and
  **"ATmega328P (Old Bootloader)"** (57600 baud) if that doesn't sync. In
  PlatformIO the boards are `nanoatmega328new` and `nanoatmega328`.
- A new Nano has no ArduinoISP on it. Until you upload it, avrdude reports
  `programmer is not responding`.
- Clones with a CH340 USB chip appear as `/dev/ttyUSB0`. Check with
  `ls /dev/ttyUSB*` and set `upload_port` to match.
- The 10 µF capacitor goes between the Nano's **RST** and **GND** pins. Remove
  it when you want to upload a new sketch to the Nano itself.

Then set the fuses once on a new chip and upload:

```sh
cd sensor-node
pio run -t fuses
PLATFORMIO_BUILD_FLAGS="-DNODE_ID=1" pio run -t upload
```

The transmitter chirps during upload, which is harmless. If avrdude reports a
device signature of `0x000000`, check the four signal wires and the capacitor
first.

#### If avrdude can't sync with ArduinoISP

With recent avrdude (8.x), uploads through ArduinoISP can fail even with the
capacitor fitted:

```
Error: protocol expects OK byte 0x10 but got 0x14
Error: cannot obtain SW version
```

avrdude pulses DTR when it opens the port and gets out of step with
ArduinoISP. Holding the port open in the background keeps DTR steady, so
avrdude opens it cleanly:

```sh
stty -F /dev/ttyUSB0 19200 -hupcl
(exec 3</dev/ttyUSB0; sleep 90) &
sleep 2
PLATFORMIO_BUILD_FLAGS="-DNODE_ID=1" pio run -t upload
```

The background job closes the port after 90 seconds. Use the same trick for
`pio run -t fuses`.

#### Pitfalls

- **Keep the Nano off the breadboard.** Use female-to-male jumper wires. If it
  sits in the breadboard sideways or not across the centre gap, the strips
  join its pins together (for example D11 to D12 and 5V to GND). The Nano
  then reset-loops and its USB keeps dropping out.
- **Check the polarity before fitting the chip.** With the chip out and the
  Nano plugged in, measure from e7 (pin 8) to f10 (pin 4): it must read
  +5 V. A reversed supply ruins an ATtiny85 within seconds, and the damaged
  chip then shorts the supply even when wired correctly.
- **Use the right reset pin.** j7 goes to **D10**. The Nano's own **RST** pins
  only take the 10 µF capacitor.

### Stripboard programmer (ATtiny85 and ATtiny84)

A programmer on one board: an Arduino Nano running ArduinoISP, a socket for an
ATtiny85 and a socket for an ATtiny84, all wired to the same six ISP lines.
Plug in USB, put a chip in, upload. It programs the ATtiny85 nodes and the
ATtiny84 boards of
[AtTinyWeatherStation](https://github.com/JonnyHonda/AtTinyWeatherStation),
and its header J1 reflashes a finished node in place.

![Programmer stripboard layout](images/programmer-stripboard.svg)

Board size: 22 strips × 30 holes. Columns are numbered 1–30 from the left and
rows A–V from the top, **viewed from the component side**. The drawing is made
by `hardware/gen_programmer.py`, which also checks that every ISP pin lands on
the right strip.

Rows B–G carry the six ISP lines. They run from column 1 to the ATtiny85, whose
pins 5–8 land straight on them:

| Row | Strip | Nano | ATtiny85 pin | ATtiny84 pin |
|---|---|---|---|---|
| B | GND | GND | 4 | 14 |
| C | MOSI | D11 | 5 (PB0) | 7 (PA6) |
| D | MISO | D12 | 6 (PB1) | 8 (PA5) |
| E | SCK | D13 | 7 (PB2) | 9 (PA4) |
| F | VCC | 5V | 8 | 1 |
| G | RESET | D10 | 1 | 4 |

#### The Nano's orientation

The Nano stands across rows H–V with its **USB connector at the bottom**,
hanging off the edge of the board, and its components facing up. Its left
header (column 4) then reads TX1 at the top down to D12, and its right header
(column 10) VIN down to D13. (Held with USB to the left, that's D12 … TX1 along
the top edge and D13 … VIN along the bottom, as printed on the common clones.)

**Check this against the labels printed on your Nano before soldering
anything.** D10, D11 and D12 must be in column 4 at rows T, U and V; GND, 5V
and D13 in column 10 at rows I, K and V. Fit the Nano on two 15-way female
header strips, so it can come out.

#### Track cuts

| Column | Rows | Cuts | Where |
|---|---|---|---|
| 7 | H to V | 15 | Under the Nano, between its two headers |
| 15 | H to N | 7 | Separates the Nano's strips from the ATtiny84's |
| 20 | H to N | 7 | Under the ATtiny84 |
| 27 | C to F | 4 | Under the ATtiny85 |

Do **not** cut rows B or G. From the copper side the board is mirrored, so
column 7 is 24th from the **left**, 15 is 16th, 20 is 11th and 27 is 4th.

#### Wire links

| Link | From | To | Joins |
|---|---|---|---|
| 1 | T1 | G1 | Nano D10 to RESET |
| 2 | U2 | C2 | Nano D11 to MOSI |
| 3 | V3 | D3 | Nano D12 to MISO |
| 4 | I12 | B12 | Nano GND to GND |
| 5 | K13 | F13 | Nano 5V to VCC |
| 6 | V14 | E14 | Nano D13 to SCK |
| 7 | H16 | F16 | ATtiny84 pin 1 to VCC |
| 8 | K17 | G17 | ATtiny84 pin 4 to RESET |
| 9 | N18 | C18 | ATtiny84 pin 7 to MOSI |
| 10 | H23 | B23 | ATtiny84 pin 14 to GND |
| 11 | M24 | E24 | ATtiny84 pin 9 to SCK |
| 12 | N25 | D25 | ATtiny84 pin 8 to MISO |
| 13 | C30 | B30 | ATtiny85 pin 4 to GND |
| 14 | F30 | G30 | ATtiny85 pin 1 to RESET |

Use insulated wire: most links pass over other strips. Links 1–3 run beside the
Nano's left edge, so fit them before the Nano's header strips.

#### Components

| Ref | Part | Holes | Notes |
|---|---|---|---|
| A1 | Arduino Nano | H4–V4, H10–V10 | On female header strips, USB towards the bottom edge |
| U1 | 8-pin DIP socket | C26–F26, C29–F29 | **Turned round:** notch towards row G, pin 1 at F29 |
| U2 | 14-pin DIP socket | H19–N19, H22–N22 | Notch towards row G, pin 1 at H19 |
| C1 | 100 nF | B22, F22 | |
| C2 | 100 nF | B19, F19 | |
| C3 | 10 µF | J11 (+), I11 (−) | Across the Nano's RST and GND, so avrdude doesn't reset it |
| J1 | 6-pin straight header | B6–G6 | GND, MOSI, MISO, SCK, VCC, RST (top to bottom) |

ATtiny85 pin 1 is at the bottom right of U1, so the chip goes in the other way
round from the node board. Go by the socket's notch.

C3 stops the Nano taking new sketches, so **upload ArduinoISP to the Nano
before plugging it into the board** (or fit C3 in a 2-way piece of female
header so it can be pulled out).

#### Checks before first use

With no chips fitted and the Nano out, check with a meter:

1. **No shorts between strips.** None of J1's six pins may beep to another.
2. **Every line reaches everything.** Each J1 pin must beep to its pin on U1,
   on U2 and on the Nano's header (see the table above).
3. **The cuts.** On each of rows H–V, the Nano's two header holes (columns 4
   and 10) must not beep to each other. On U1 and U2, no pin may beep to the
   one opposite it.
4. **Polarity.** Plug the Nano in and connect USB. U1 pin 8 to pin 4, and U2
   pin 1 to pin 14, must both read **+5 V**.

#### Using it

- **Fit only one ATtiny at a time,** and leave both sockets empty when
  reflashing a node through J1. Otherwise two chips answer on MISO.
- Upload as described above, with `--upload-port` set to the Nano's port.
- For a node in place, wire J1 to the node's J1 by the pin names. The
  programmer's J1 is in the opposite order to the node's (GND at the top), so
  turn the jumper set round. Take the node's batteries out first.
- For an ATtiny84 project, the board in its `platformio.ini` is `attiny84`, and
  everything else is the same.

#### If the signature reads 0x000000

The Nano is answering but the ATtiny isn't. Unplug USB, then check:

1. **The chip is the right way round.** Turned round, its supply is reversed,
   which can ruin it within seconds.
2. **MOSI and MISO aren't shorted.** With the Nano and both chips out, U1 pins
   5 and 6 (C26 and D26) must not beep to each other. If they do, the Nano
   reads back its own data. Look at:
   - the cut at **N20**, under the ATtiny84 socket: it alone separates MOSI
     (link 9) from MISO (link 12) on row N
   - solder bridges between rows C and D, and between rows U and V in
     columns 1–6
   - links 2, 3, 9 and 12 being in the right holes
3. **The other lines**, with the checks before first use above.

A working ATtiny85 reads `0x1e930b`.

## SparkFun Tiny AVR Programmer

Plug the chip into its socket and set `upload_protocol = usbtiny` in
`sensor-node/platformio.ini` (remove the `upload_flags` line).

## Troubleshooting

If the programmer can't connect, check the wiring first. The chip runs at 1 MHz,
so the ISP clock must stay below 250 kHz. The USBasp is already slowed to about
30 kHz (`-B 32`), and ArduinoISP's default of about 166 kHz is fine.

## Reprogramming a finished sensor in place

PB0/PB1/PB2 are shared with the sensor and transmitter. Neither interferes with
programming, so a 6-pin ISP header on the sensor board lets you reflash
without removing the chip.

**Remove the batteries first**, or set the programmer to 3.3 V and leave its
VCC disconnected. Otherwise the programmer's 5 V back-feeds the AA cells,
which is unsafe for alkalines.
