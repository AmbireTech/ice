# Flashing and debugging over SWD

`swd.py` drives OpenOCD and gdb (`brew install open-ocd arm-none-eabi-gdb`). It
expects the [jig](../../jig/README.md) and a v4 board; `--probe` and `--board` change
that, and `swd.py --help` lists everything.

```sh
firmware/swd.py info        # the chip, its option bytes, what is in flash
firmware/swd.py trustzone   # once per blank chip
firmware/swd.py flash       # out/ambire_v4/combined-firmware.bin, written and verified
firmware/swd.py state       # where it runs, the fault registers, the error behind a red screen
firmware/swd.py gdb         # interactive, with every stage's symbols
firmware/swd.py flash out/ambire_v4/bootloader.bin --at 0x0c016000 --live
                            # the bootloader only, into a running device
```

`trustzone` is what Trezor does in STM32CubeProgrammer
(`trezor-firmware/docs/core/misc/trustzone.md`). If OpenOCD cannot set the
option bytes, the script says so; set them there instead. On its first boot
the boardloader programs the rest of the option bytes and restarts.
Development builds leave readout protection at level 0, so SWD stays open;
`--production` would set level 2, which closes SWD for good.

## Good to know

- **Halt before reading memory.** Reading it while the firmware runs can crash it
  ("internal error IA"). `state` and `flash --live` halt first.
- **A blank chip switches itself off** about 1 s after the power key is let go: only
  our boardloader holds the power on. Hold the key while flashing. The jig powers the
  board itself.
- **A dark screen during `flash`** is the chip held in reset, not the board switching off.
- **USB data needs the airgap switch off AIR**; charging works either way. `info`
  prints the switch's position and whether USB power is there.
- **A chip whose code turns SWD off** is recovered with `--under-reset`, which needs
  the reset pad wired.

## Without a probe: a Raspberry Pi

OpenOCD on the Pi drives SWD from two
GPIO pins (any model, Pi 5 included); `swd.py` runs it over SSH and points gdb
at it over the network. Wire the Pi's header to the board:

| Pi header pin | Pi signal | Board pad |
|---|---|---|
| 22 | GPIO25 | `TP_SWCLK` |
| 18 | GPIO24 | `TP_SWDIO` |
| 20 | GND | `TP_GND` |
| 12 | GPIO18 | `TP_NRST` (optional, for `--under-reset`) |

A BeagleY-AI has the Pi's header, but SWDIO goes on pin 15 (GPIO22): its pin 18
garbles SWD. Use `--probe beagley`. A BeagleBone Black or Green works the same way (`--probe beagle`), on its P9
header: P9_12 → `TP_SWCLK`, P9_15 → `TP_SWDIO`, P9_1 (GND) → `TP_GND`, P9_23 →
`TP_NRST` (optional). The pins are found by name on the board, so the model's
gpiochip numbering does not matter.

Leave the probe board's 3.3 V pin off the board. Then, with `SWD_PROBE=rpi`
(or `beagley`, `beagle`) and `SWD_HOST=user@<address>` set (or `--probe … --host …`), run
`setup` once (it installs OpenOCD and gpiod there; it needs OpenOCD 0.12 or
newer) and the commands above. Bit-banged SWD
is slower: writing the full image takes minutes, not seconds.
