# What we changed in Trezor's code

For the exact lines, diff `trezor-firmware/` against the commit in the first line
of `vendor-pins.txt`. Paths are under `core/embed/` unless they start with `core/`,
`common/` or `nordic/`. A name in brackets is the section of the board file
(`models/T3T2/boards/ambire_*.toml`) that switches the change on.

## Board and drivers

| What | Where |
|---|---|
| The boards: pins from `src/parts/mcuAssign.json`, and their drivers. v4 is proto 0 with the airgap switch's sense on PB15 | `models/T3T2/boards/ambire_p0.{toml,h}`, `ambire_v4.{toml,h}` |
| The same screens in the emulator, for `tests/screens` | `models/T3T2/boards/ambire_emu.toml`, `io/*/unix/` |
| Display over 4-wire SPI: Trezor's is parallel | `io/display/i8080/display_io_spi.c`, `DISPLAY_SPI` switches beside the parallel bus |
| Touch panel mapping | `io/touch/` |
| Power latch: held as the first thing the chip does | `projects/boardloader/main.c` |
| `[ambire_power]`: holding the power key for 3 s switches off | `projects/kernel/ambire_power.c` |
| `[ambire_joystick]`: directions from a resistor ladder on one ADC pin, press on the power key; using it counts as activity | `io/joystick/`, `sys/startup/stm32u5/startup_init.c` |
| `[ambire_airgap]`: the airgap switch's position, for the UI | `io/airgap/` |
| `[ambire_camera]`: the QR camera, and our own video QR decoder | `io/camera/` |
| `[se050]`: the secure element's random numbers, behind the secure monitor | `sec/se050/`, `sec/rng/rng_strong.c`, `sec/trustzone/stm32u5/tz_init.c` |
| `[nrf] link = "io/nrf_uart_link"`: the radio over a two-wire UART, without Trezor's SPI and handshake lines | `io/nrf/stm32u5/nrf_uart_link.c`, `nordic/trezor/trezor-ble/` |
| `[ambire_touch_optional]`: starts without a display, as on the jig | the bootloader |
| `exclude_from = [...]`: keeps a peripheral out of a stage (Bluetooth out of the bootloader) | `xtask/src/config.rs` |
| `[ambire_no_stellar]`: leaves Stellar out to save flash | `upymod/` |

## Screens and apps

| What | Where |
|---|---|
| `[ambire_branding]`: product name, flame, wording, USB names | `rust/src/translations/ambire_strings.rs`, the board header, `rust/.../layout_delizia/bootloader/` |
| `[ambire_branding]`: our look on Trezor's screens (layout and behaviour are theirs), the accent colour, the hold-to-confirm flame | `ambire_skin.rs`, `rust/src/ui/display/accent.rs`, `ambire_ignite.rs` |
| `[ambire_joystick]`: the home screen, its settings and games | `ambire_home.rs`, `ambire_night.rs` |
| Bluetooth pairing screens, which Trezor's Delizia layout lacks | `ui_firmware.rs`, `core/src/apps/management/ble/pair_from_homescreen.py` |
| Signing over QR codes ([signing.md](signing.md)) | `ambire_{airgap,camera,ur}.rs`, `core/src/apps/ambire_airgap/` |
| Account transactions shown as the calls they make ([signing.md](signing.md)) | `core/src/apps/ethereum/ambire_{calls,formats}.py` |
| The PIN pad's scramble can be switched off | `rust/src/storage/mod.rs`, `keyboard/pin.rs` |
| "Dev firmware" on the home screen of a build with development keys | `core/src/apps/homescreen/__init__.py` |

The `ambire_*.rs` files are in `rust/src/ui/layout_delizia/component/`. Icons and
the flame are baked from `branding/home/design.js` by `branding/home/bake.py`.
Our stored settings use public device keys from 0x70 up, clear of Trezor's.

## Fixes T3T2 needed

- The coin, network and token tables have T3T2 as a copy of T3T1
  (`common/defs/support.json`): without it every coin lookup failed.
- The UI's image buffer holds a whole 240 x 320 screen, with 24 kB moved from AUX2
  to AUX1 for it (`models/T3T2/memory_secmon.{h,ld}`).
- The secure monitor's MPU covers AUX2, where the app's stack is
  (`sys/mpu/stm32u5/mpu.c`).

## Keys and randomness

New seeds mix the main chip's generator with the SE050's; the host's entropy is
hashed in on top, as on every Trezor. If the SE050 does not answer, the device
stops with "SE050 entropy source failed" rather than go on with one source. The
link to the SE050 is neither authenticated nor encrypted: a probe on its I2C lines
while a seed is created sees the SE050's share, not the main chip's.

The device's own keys do not use the SE050:

- The boot hardware key, which binds the PIN-protected storage to the chip, comes
  from the main chip's generator alone.
- The master key is written by Trezor's factory test firmware, which this port does
  not build. Until boards are provisioned, development builds run with an all-zero
  storage salt, and a production build stops with "Failed to get storage salt".

Without the OPTIGA nothing in hardware limits PIN guesses: someone who gets code
running in the chip's secure world can try PINs at the chip's speed.

## Trezor's name, where it stays

None of it shows on the device's screens. `branding/check_strings.py out/<board>`
accounts for each, and after a sync fails on a new string that names Trezor.

- `Features.vendor` is "trezor.io" (trezorlib checks it)
- the FIDO attestation certificate
- the "Trezor Vendor Header" hash domain, and the development vendor header
- the third-party "Trezor Steakhouse" Ethereum vaults: the contracts' own names
- error messages sent to the host, and the USB VID/PID
- debug-only text, and code for features this board does not build
