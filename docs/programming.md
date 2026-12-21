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

- Most clone Nanos need **Processor → "ATmega328P (Old Bootloader)"** in the
  Arduino IDE to upload ArduinoISP.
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

A small board that takes the place of breadboard wiring for the Nano. It has
a socket for each chip, both wired to the same six ISP lines, so it programs
the ATtiny85 nodes and the ATtiny84 boards of
[AtTinyWeatherStation](https://github.com/jointine-john/AtTinyWeatherStation).
Its 6-pin header J1 has the same pin order as the sensor node's J1, so one set
of jumper wires does both.

![Programmer stripboard layout](images/programmer-stripboard.svg)

Board size: 15 strips × 24 holes. Columns are numbered 1–24 from the left and
rows A–O from the top, **viewed from the component side**. The drawing is made
by `hardware/gen_programmer.py`.

Rows B–G carry the six ISP lines from J1 to both sockets:

| Row | Strip |
|---|---|
| B | RESET |
| C | VCC |
| D | SCK |
| E | MISO |
| F | MOSI |
| G | GND |

The ATtiny85 sits as it does on the [node board](wiring.md#stripboard-layout-sensor-node):
its pins 8, 7, 6 and 5 land straight on the VCC, SCK, MISO and MOSI strips.
The ATtiny84 sits below on strips of its own (rows H–N) and is joined to the
ISP strips by wire links.

| ISP | Nano | ATtiny85 pin | ATtiny84 pin |
|---|---|---|---|
| RESET | D10 | 1 | 4 |
| VCC | 5V | 8 | 1 |
| SCK | D13 | 7 | 9 (PA4) |
| MISO | D12 | 6 (PB1) | 8 (PA5) |
| MOSI | D11 | 5 (PB0) | 7 (PA6) |
| GND | GND | 4 | 14 |

#### Track cuts

- **Column 5, rows C, D, E and F** (4 cuts, under the ATtiny85).
- **Column 18, rows H to N** (7 cuts, under the ATtiny84).

Do **not** cut rows B or G. From the copper side the board is mirrored, so
column 5 is 20th from the right and column 18 is 7th from the right.

#### Wire links

| Link | From | To | Joins |
|---|---|---|---|
| 1 | C2 | B2 | ATtiny85 pin 1 to RESET |
| 2 | F3 | G3 | ATtiny85 pin 4 to GND |
| 3 | N14 | F14 | ATtiny84 pin 7 to MOSI |
| 4 | K15 | B15 | ATtiny84 pin 4 to RESET |
| 5 | H16 | C16 | ATtiny84 pin 1 to VCC |
| 6 | H22 | G22 | ATtiny84 pin 14 to GND |
| 7 | M23 | D23 | ATtiny84 pin 9 to SCK |
| 8 | N24 | E24 | ATtiny84 pin 8 to MISO |

Use insulated wire for links 3, 4, 5, 7 and 8, which pass over other strips.

#### Components

| Ref | Part | Holes | Notes |
|---|---|---|---|
| U1 | 8-pin DIP socket | C4–F4, C7–F7 | Notch towards row B, pin 1 at C4 |
| U2 | 14-pin DIP socket | H17–N17, H20–N20 | Notch towards row G, pin 1 at H17 |
| C1 | 100 nF | C9, G9 | |
| C2 | 100 nF | C21, G21 | |
| J1 | 6-pin straight header | B11–G11 | RST, VCC, SCK, MISO, MOSI, GND (top to bottom) |

The 10 µF capacitor stays on the Nano, across its RST and GND pins.

#### Checks before first use

With no chips fitted and the Nano unplugged, check with a meter:

1. **No shorts between strips.** Each of J1's six pins must not beep to any
   other.
2. **Every line reaches both sockets.** Each J1 pin must beep to its pin on U1
   and on U2 (see the table above).
3. **The cuts.** ATtiny85 pin 1 must not beep to pin 8, 2 to 7, 3 to 6 or 4 to
   5. On the ATtiny84, pin 1 must not beep to 14, 2 to 13, and so on down to 7
   and 8.
4. **Polarity.** Plug the Nano in and measure from U1 pin 8 to U1 pin 4, and
   from U2 pin 1 to U2 pin 14. Both must read **+5 V**.

#### Using it

- **Fit only one chip at a time.** With both in, both chips answer on MISO.
- Upload as described above. For an ATtiny84 project, the board in its
  `platformio.ini` is `attiny84`, and everything else is the same.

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
