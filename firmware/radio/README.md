# Radio firmware

Trezor's Bluetooth firmware, built for our radio: the Ebyte E73-2G4M08S1C
module (nRF52840), the same on every board so far. Trezor's own boards talk to
their radio over SPI with extra handshake lines; ours has only a two-wire serial
link, so this build carries every message over that link instead.

## Build

```sh
firmware/radio/build.sh            # -> firmware/radio/out/ambire_p0/zephyr.hex
DEBUG=1 firmware/radio/build.sh    # with logging over SWD (RTT) -> out/ambire_p0-debug/
firmware/radio/linktest/run.sh     # test of the serial framing on this computer
```

Needs Docker. The first build downloads the nRF Connect SDK version Trezor pins
(several GB, kept in the Docker volume `ambire-radio-ncs`); later builds take
about a minute.

## Pins

| Module pad | nRF52840 pin | Signal | Goes to |
|---|---|---|---|
| 17 | P1.09 | radio transmit | the STM32's receive, through the level translator |
| 15 | P0.05 | radio receive | the STM32's transmit, through the level translator |
| 37 / 39 | SWDIO / SWDCLK | programming | test pads |

The link runs at 1,000,000 baud, 8 data bits, no parity, 1 stop bit, no flow
control. The radio has no reset line: the STM32 switching its power is the
reset. The low-frequency clock comes from the chip's internal oscillator (the
module has no 32.768 kHz crystal).

## The link

Every message is one frame:

| Byte | Meaning |
|---|---|
| 1 | `0xA0` + service number (0 Bluetooth data, 1 Bluetooth control, 2 management, 3 production test, 5 games) |
| 2 | payload length, 0 to 251 |
| 3 ... | payload |
| last | CRC-8 (polynomial 0x07, start 0x00, not reflected) of every byte before it |

A receiver that sees a wrong first byte, a length over 251 or a bad CRC drops
one byte and looks again from the next. A frame that stays incomplete for
20 ms is given up the same way. There are no acknowledgements; either side may
be off. After power-up the radio sends a Bluetooth control status message on
its own.

## What this build leaves out

- **The bootloader (MCUboot) and firmware updates through the STM32.** The app
  is a plain image from address 0, flashed over SWD. Because of that, the
  firmware fingerprint the radio reports to the STM32 is all zeros.
- **Trezor's serial echo test mode**: the serial port is the link itself, so
  the "start/stop UART" management commands do nothing.
- **The handshake and signal lines** (ready, request, stay-in-bootloader,
  reserved output): our boards do not have them.

## Flashing

Only over SWD, on the [jig](../../jig/README.md): the device cannot update its radio.
`firmware/swd.py` on its own flashes both chips, board after board. The radio alone:

```sh
firmware/swd.py radio-power   # selector on MCU, airgap switch off AIR: switches the radio on
firmware/swd.py radio-flash   # selector on RADIO, the board still powered
```

A radio that `radio-flash` reports as locked needs `firmware/swd.py radio-recover`
first. That erases everything on it, the Bluetooth pairings included.
