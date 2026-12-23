# Firmware

Ice runs Trezor's firmware, ported to our board. `trezor-firmware/` is
[trezor/trezor-firmware](https://github.com/trezor/trezor-firmware) with our
changes on top, built as Trezor's T3T2 model with a board of our own.

It is signed with Trezor's public **development** keys: for the bench, never
for funds.

| Board | Build it with |
|---|---|
| v4 | `BOARD=ambire_v4` |
| proto 0 | `BOARD=ambire_p0`, the default |

Always build for the board in your hand: the airgap switch is on another pin.

## Build

Needs Docker (on macOS: colima or Docker Desktop). The first run builds Trezor's
toolchain: about 11 GB and 20 minutes.

```sh
BOARD=ambire_v4 firmware/docker-build.sh            # everything
BOARD=ambire_v4 firmware/docker-build.sh firmware   # the firmware only
```

The binaries land in `firmware/out/<board>/`: `firmware.bin` for updates over
USB, `combined-firmware.bin` for a blank chip. The radio is a second chip with
its own firmware: [radio/README.md](radio/README.md).

## Update over USB

The normal way, for any board that already runs. Set up [trezorctl](#trezorctl)
once, slide the airgap switch off AIR, start the device in its bootloader (tap
the screen repeatedly right after switching it on, until it waits for a host),
then:

```sh
firmware/.venv/bin/trezorctl list        # "Trezor T3T2 bootloader"
firmware/.venv/bin/trezorctl firmware update -f firmware/out/ambire_v4/firmware.bin
```

Close Trezor Suite and Trezor Bridge first: they take the device over. USB
updates the firmware only. The radio needs the jig, and so does a changed
bootloader that kept its version number.

## Flash a blank board

On the [programming jig](../jig/README.md), which does the main chip and the
radio, board after board:

```sh
brew install open-ocd arm-none-eabi-gdb   # once
firmware/swd.py
```

Without a jig, or to find out why a board does not start:
[docs/swd.md](docs/swd.md).

## trezorctl

One copy, inside the repo (git-ignored). macOS needs Homebrew's Python: the
Bluetooth library does not build on the system one.

```sh
/opt/homebrew/bin/python3.13 -m venv firmware/.venv
firmware/.venv/bin/pip install "firmware/trezor-firmware/python[ble,ethereum]" keyrings.alt
```

## Tests

```sh
firmware/tests/screens/run.sh    # every screen, drawn by the emulator, and the home screen's navigation
firmware/tests/airgap/run.sh     # signing over QR codes, against the Ambire app's own libraries
firmware/radio/linktest/run.sh   # the serial link between the two chips
```

The pictures of the screens land in `firmware/out/screens/`. Look at them before
flashing any change to the UI. The emulator has no camera and no secure elements.

## Keeping up with Trezor

Every Monday a workflow (`.github/workflows/firmware-upstream-sync.yml`) moves us
to the newest commit of Trezor's `main` and opens a PR here. A failing build makes
the PR a draft; a conflict opens an issue instead. Nothing is ever sent to Trezor.
By hand:

```sh
firmware/sync-upstream.sh               # to Trezor's main
firmware/sync-upstream.sh core/v2.12.5  # to a release tag, or any commit
```

Commit first: it replays only what is committed. On a conflict, fix the files it
lists in `firmware/.upstream/work`, `git add` them there and run it again with
`--continue` (or `--abort`, which leaves everything as it was).

`vendor-pins.txt` holds the commit we are on (first line) and one for each
submodule, which `fetch-vendor.sh` checks out. Never edit it by hand.

To keep the conflicts few: new files rather than edits to Trezor's, switches
beside their code rather than in place of it, and no reformatting.

## Not done yet

- The OPTIGA secure element, the charger and the battery gauge are not driven.
- The SE050 secure element only adds randomness to new seeds. The PIN is
  protected by the main chip alone ([docs/port.md](docs/port.md#keys-and-randomness)).
- Boards are not provisioned: there is no factory step that writes the device's
  own keys.

## More

- [docs/signing.md](docs/signing.md): signing over QR codes, and how Safe and
  Ambire account transactions are shown
- [docs/bluetooth.md](docs/bluetooth.md): pairing, and using the device from a computer
- [docs/camera.md](docs/camera.md): the camera's test screen and its readings
- [docs/port.md](docs/port.md): what we changed in Trezor's code
- [docs/swd.md](docs/swd.md): flashing and debugging over SWD
