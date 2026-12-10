# JLC orders

Every board ordered from JLC for Ice, newest first. Add a row when an order is placed:
the batch number (W…) from JLC's order history or the order e-mail, and the commit the
order set was cut from.

`../../carrier/production/jlc_order.py W<batch>` (in the parent checkout) looks up one
order through JLC's Open API: file name, order date, quantity, status. The API cannot
list orders, so the batch number has to be written here.

| Board | How to tell it apart | Ordered | JLC batch | Order set | Qty |
|---|---|---|---|---|---|
| **v4 · display** (device) | Display fitted at JLC. Joystick in the chin. Back: the pack's steel spacers have a hole in the middle; the camera connector is the flip-lock Jushuo AFC01 | 2026-11-20 | | `11a892e` | |
| **v4 · pack** | The pack board: two AAA clips, magnetic pogo male (Xinyangze C5126845) | 2026-11-21 | | `6739ed7` | |
| **v4 · bare** (device) | No display from JLC. Joystick in the chin. Back: the pack's steel spacers have no hole in the middle (1.5 mm tall); the camera connector is the Jushuo AFC07 | 2026-11-02 | | `e630b0b` | |
| **Jig** | Programming jig: 62 × 93 mm, an RP2040 and spring pins, no display cutout | 2026-11-01 | | `c593d1c` | |
| **Proto 0** (device) | No joystick: one side-press power button. A LiPo pouch under the screen on a JST PH connector. Radio antenna points west | 2026-10-18 | | `e2418dd` | 3 |

Proto 0 and the two v4 device batches differ at the bottom: proto 0 has no joystick, v4 has
the joystick centred in the chin. The two v4 batches differ by the display, the spacers'
hole and the camera connector.

## Open

- Batch numbers: none recorded yet. Copy them from JLC's order history.
- The dates and commits come from the repo's order-set commits, not from JLC. Check them
  against the batch numbers (W + JLC date and time, UTC+8).
- Not known: whether a pack board went in with the 2026-11-02 batch, and how many of each
  v4 board were ordered.
- Order sets recut after 2026-11-21 (e.g. `25e4128`, 2026-11-25) are not known to have
  been ordered.
