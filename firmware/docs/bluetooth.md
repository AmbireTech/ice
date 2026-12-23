# Bluetooth

The radio runs Trezor's Bluetooth firmware stack; the main chip talks to it
over the board's two-wire serial line (1 Mbaud, no flow control) instead of
Trezor's SPI bus and handshake lines. Messages are Trezor's own, framed with a
start byte, a length and a checksum; a damaged message is dropped, not
retried.

- **Pairing:** airgap switch off AIR, then Bluetooth on the home screen (proto 0:
  swipe up). If Bluetooth is off, the device
  offers to turn it on. It then shows its Bluetooth name: select it on the
  phone or computer, check that both show the same six-digit code, and swipe
  up (or tap) to confirm.
- **Airgap switch:** on AIR the radio has no power, and the device works as
  before without it. Within half a second of the radio going quiet the device
  treats Bluetooth as disconnected; when the switch goes off AIR, the radio
  starts fresh and is picked up again without a restart. Pairing with the
  switch on AIR says the radio is off.
- **Not available:** updating the radio's firmware from the device (flash it
  on the jig, [radio/README.md](../radio/README.md)), and the check that the radio is the one
  paired with this device at the factory (Trezor's boards keep a shared secret
  in both chips; ours have none). The bootloader has no Bluetooth: firmware
  updates go over USB.

## Driving it from a computer

Two pairings happen, in this order: the computer's operating system bonds
with the radio (Bluetooth level, a 6-digit code on both screens), then the
app pairs with the device itself over that link (Trezor's THP, a code shown on
the device and typed into the app). Both are once per computer.

`trezorctl` is `firmware/.venv/bin/trezorctl` ([set it up](../README.md#trezorctl) first).

1. **Bond (once).** Switch off AIR, unlock, start pairing on the device: it
   shows its Bluetooth name. On macOS open **System Settings ->
   Bluetooth and keep that window in front**: macOS only shows its half of the
   pairing prompt while it is open (otherwise the device shows its code, the
   Mac never answers, and the connection fails with "Encryption is
   insufficient"). Then:

   ```sh
   firmware/.venv/bin/trezorctl -B ble connect
   ```

   Both screens show the same six-digit code: tap it on the device and accept
   it in the Mac's Bluetooth window, within about 30 s.
2. **Use it.** Each command opens its own connection (`-B` turns Bluetooth
   on; the path is printed by `trezorctl -B list`):

   ```sh
   firmware/.venv/bin/trezorctl -B list
   firmware/.venv/bin/trezorctl -B -p ble:<UUID> ethereum get-address -n "m/44h/60h/0h/0/0"
   ```

   The first command after bonding pairs the app (THP): the device asks to
   allow the connection, then shows a code; type it at "Enter code from
   Trezor". Signing offline, EIP-1559 (`-e 2`) on Sepolia, nothing broadcast:

   ```sh
   firmware/.venv/bin/trezorctl -B -p ble:<UUID> ethereum sign-tx -n "m/44h/60h/0h/0/0" \
       -c 11155111 -i 0 -g 21000 -e 2 --max-gas-fee 2gwei --max-priority-fee 1gwei \
       0x000000000000000000000000000000000000dEaD 0
   ```

Traps, all on the computer's side:

- **The link lives only as long as the program holding it.** macOS drops a
  Bluetooth connection when the process that opened it exits, so
  `ble connect` followed by another command starts on a dead link. Run the
  command itself (it connects), or keep one script holding the connection.
- **Keychain prompts on every run:** trezorctl keeps its THP credentials in
  the macOS keychain and rewrites them each time, so "Always Allow" does not
  stick. For testing, run it with `PYTHON_KEYRING_BACKEND=keyrings.alt.file.PlaintextKeyring`
  (credentials in a plain file) and, to start clean without touching your real
  ones, a separate `HOME=/some/test/dir`.
- **A stale credential list** (credentials moved to another keyring) fails
  with "Not found in keyring: trezorctl/thp-credentials/...": the list and the
  keyring must come from the same `HOME`.
- Output piped to a file hides the code prompt until the end: set
  `PYTHONUNBUFFERED=1`.
