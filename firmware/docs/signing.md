# Signing

## Over QR codes

`[ambire_camera]` in the board file builds in signing with the Ambire app over
QR codes, with no cable and no radio. Slide the airgap switch to AIR and open
Air-gap on the home screen (proto 0: swipe up).

- **Connect to Ambire** shows a QR code: in the Ambire app, add a hardware
  wallet that connects by QR code and scan it. The app then lists this
  wallet's addresses. It needs to be done once per wallet (and again for each
  passphrase).
- **Scan request**: when the app shows a QR code to sign (still or animated),
  point the camera at it. The bar under the picture fills as the parts of an
  animated code come in; the picture's frame flashes green for each one taken.
  Tap the picture to change the zoom (the line under it names the zoom and,
  once a code is seen, its version and pixels per module); the scan uses the
  frame size, clock and tuning last set in the camera test. The top-left corner cancels. The device
  then shows what is to be signed, with the same screens and warnings as when
  signing over USB, and after you confirm it shows the signature as a QR code:
  scan it with the app, then tap Done.
- **Camera test**: see [camera.md](camera.md).

What can be signed: transactions (legacy and EIP-1559), messages
(personal_sign) and typed data (EIP-712, including Safe and Ambire smart
account approvals), for any of the wallet's first million addresses.

The device refuses a request, and says why, when:

- it is for another wallet (another seed, or another passphrase),
- the address in it is not this wallet's at the path in it,
- the transaction's network is not the one the request names,
- it is malformed in any way, or larger than 16 KiB (the app warns before it
  sends one that large),
- the QR codes scanned belong to different requests, or are not a request at
  all (scan again).

With a passphrase set, the device asks for it at every connect and every
request. Nothing is remembered between requests.

Not available: signing several requests at once (Keystone's batch request),
EIP-7702 authorizations, and requests for paths other than
m/44'/60'/0'/0/i (Ledger Live style accounts).

### Security

The camera, UR, request and signing code was audited on 2026-11-09. The QR
decoder in use (`io/camera/qr/fqr.c`) is newer than that audit: it is tested on
the host under sanitizers, not audited. Behaviour worth knowing:

- Typed data: a domain value that `EIP712Domain` does not declare is refused
  (nobody hashes it, so it could pose as a chain binding), the chain is read
  only from a declared `chainId`, and a request that names a network is
  refused unless the typed data declares and matches it. A dApp's typed data
  with domain values but no `EIP712Domain` type is therefore refused.
- The kernel switches the camera off whenever the app ends (also on a crash),
  and a capture may not target the display's frame buffer.
- Opening the camera and changing the zoom wait on the sensor for up to a
  second: they run in the kernel thread, not in the system-call handler.

Known and accepted for now: the request's origin ("ambire") is not shown;
typed data can be approved without opening its details (Trezor's own EIP-712
screens); a scan has no time limit (Cancel ends it).

`../tests/airgap/run.sh` runs the host tests: the request streams are made with
the Ambire app's own libraries (all four kinds, still and animated, in order,
shuffled, with lost and repeated parts, from mixed parts only), malformed and
inconsistent streams, the digests the device would sign (computed by Trezor's
own Ethereum code on the parsed requests, compared with ethers' and
MetaMask's), and the device's own QR codes read back by the app's decoders.

## What the device shows for a Safe or Ambire account

A Safe's or an Ambire account's transaction wraps the calls it makes. The
device shows those calls, one page each, over USB, Bluetooth and QR
(`apps/ethereum/ambire_calls.py`), instead of raw fields and hex:

| Signed | Shown as calls |
|---|---|
| Safe `SafeTx` (EIP-712), `execTransaction` | yes, with batches (Safe's own MultiSend contracts), the gas refund, owner and module changes |
| Ambire `execute`, `executeBySender` | yes |
| Ambire `Ambire4337AccountOp` (EIP-712) | yes; `calls` must be what `callData` runs |
| Ambire `AmbireOperation` (EIP-712), `approveHash` | no: only a hash is signed, and the device says so |
| any other ERC-7730 format with `calldata` fields | yes, up to four levels |

The first page is the overview: the account and one line per call. Each call's
page starts with its amounts; the last page is held to sign. Nonces, gas and
hashes are in the overview's menu ("Details"). Every address is shown whole,
never shortened. The hash to compare with the
app's is a page only when some call could not be read. Colour has a meaning:
amounts are in the accent colour (large when they fit, in our own font,
`assets/fonts/genAmountFont.py`), names are bold, addresses are grey, and
orange is for what can lose the account or cannot be read
(`ambire_look` in `rust/src/ui/layout/util.rs`).

It runs on Trezor's ERC-7730 engine. Over USB and Bluetooth the device asks the
host for the format of any call it does not know, and the Ambire app fetches it
from Trezor's public server (`data.trezor.io/firmware/definitions/eth/…/display-format/`),
signed by Trezor: that covers most of the public ERC-7730 registry and takes no
flash. A format this firmware cannot read counts as none. For typed data, the
host says it can be asked with an empty `definitions.encoded_display_format`.
A QR request cannot fetch any, so the common formats are built in, as text
tables in `ambire_formats.py`: Aave v2/v3, LI.FI, 1inch, Permit2, WALLET staking, Safe and Ambire.
A new line there needs its function in `test_apps.ethereum.ambire_calls.py`,
which checks the selector and the types.

The rules, each with a test:

- Everything is decoded before the first page. What cannot be decoded is an
  "Unknown call" with its contract, value and full data; a batch is shown whole
  or not at all.
- Typed data of an account's exact type that the account would not accept, or
  with more than 300 calls, is refused.
- A delegate call is a warning and is never decoded, except to Safe's MultiSend.
- A message's hash is computed from the same values that are shown, each fetched
  once, and only for the contracts' exact types.
- An account's own functions (owners, modules, keys) are decoded only when it
  calls itself, behind a warning.
- Any contract can have an account's functions: at an address that is not the
  signer's own, the page says to check it.

Rows that need more than one page have a counter in the footer. A user operation
that Ambire's paymaster pays for ends with who pays, without a fee in ETH.
