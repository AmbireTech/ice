# JLC orders

Everything ordered from JLC for Ice, newest first. The data comes from the JLC account's
order history (read 2026-12-10). The account is shared with GridCore, whose orders are left
out. When you place an order, add a row with the batch number (W…), JLC's order codes and
the commit the order set was cut from.

`../../carrier/production/jlc_order.py W<batch>` (in the parent checkout) looks up one
order through JLC's Open API. It needs the batch number because the API cannot list orders.

Dates are local time. The order set is the last commit of `production/order` (or
`pack-order`, `jig-order`, `enclosure/out`) before JLC received the upload.

## Main board

| Board | How to tell it apart | Ordered | JLC batch | JLC order | Order set | PCBs / assembled |
|---|---|---|---|---|---|---|
| **v4 · receptacle** | On the back, between the MCU and the display connector: a white oval magnetic connector (Xinyangze C54799673) instead of bare pads and steel spacers. Display fitted at JLC, no glue | 2026-12-26 | `W2026122615140749` | `Y108`, `SMT026122661209` | `2e7f127` | 5 / 5 |
| **v4 · H5** | Display seated in its flex connectors at JLC, no glue. A fourth M2 screw hole H5 on the chin's north edge. OPTIGA (U16) fitted | ordered 2026-12-19 | `W2026121918410507` | `Y103`, `SMT026121961366` | `43f5a84` | 10 / 10 |
| **v4 · display** | Display fitted at JLC. Joystick in the chin. Back: the pack's steel spacers have a hole in the middle; the camera connector is the flip-lock Jushuo AFC01 | 2026-11-20 | `W2026112015192662` | `Y89`, `SMT026112061268` | `11a892e` | 5 / 4 |
| **v4 · bare** | No display from JLC. Joystick in the chin. Back: the pack's steel spacers have no hole in the middle (1.5 mm tall); the camera connector is the Jushuo AFC07 | 2026-11-02 | `W2026110300432305` | `Y74`, `SMT026110264245` | `e630b0b` | 5 / 4 |
| **Proto 0** | No joystick: one side-press power button. A LiPo pouch under the screen on a JST PH connector. Radio antenna points west | 2026-10-17 | `W2026101800160488` | `Y61`, `SMT026101761908` | `a28efe2` | 5 / 4 |

All: 4 layers, 1.0 mm, ENIG, purple solder mask, white silkscreen. Proto 0's panel is
70 × 85 mm, v4's 70 × 87 mm. Proto 0 and v4 differ at the bottom: proto 0 has no joystick,
and v4 has the joystick centred in the chin. The first two v4 batches differ by the
display, the spacers' hole and the camera connector.

## Other boards and parts

| What | How to tell it apart | Ordered | JLC batch | JLC order | Order set | Qty |
|---|---|---|---|---|---|---|
| **Case, resin** (JLC3DP) | `production/case-jlc/`, 8001 transparent resin, oil sprayed: clear, and dyed purple, blue, red. New joint (no snap), backs drawn 0.2 mm longer. Only the red backs have the two stops behind the joystick | 2026-12-29 | `W2026122922323280` | red fronts `D2026122910500435`, `…439`; red backs `D2026122909500380`, `…406`; the other fronts `D2026122928500551`, `…552`, `…555`, `…560`, `…563`, `…571`; `-nostops` backs `D2026122925500584`, `…588`, `…591`, `…601`, `…604`, `…609` | `97288e5` | Clear, purple and blue: 2 sets each with the screw beside USB-C, 3 without; red 1 and 1. The backs are for the pack's latch, dropped on 2026-12-31: they do not take the pack with magnets. The fronts fit the new back |
| **Pack · v4 d** (goes with v4 · receptacle) | Purple, 0.8 mm. Same design as v4 c. Medium-temperature paste. The design before the magnets: goes into the new tray only filed down (`docs/pack.md`, "Older parts") | 2026-12-26 | `W2026122615140749` | `Y109`, `SMT026122661213` | `da48e07` | 5 PCBs / 5 assembled |
| **Pack · v4 c** | **Green**, 1.0 mm, ENIG. The + clips turned the right way in our files. Medium-temperature paste, for the male's magnets | 2026-12-16 | `W2026121615454644` | `Y99`, `SMT026121661722` | `da48e07` | 5 PCBs / 4 assembled |
| **Case, resin** (JLC3DP) | `shell.stl` and `bezel.stl`, SLA 8001 transparent resin, oil sprayed: dyed purple, dyed blue, and clear | 2026-12-11 | `W2026121121541180` | purple `D2026121154500506`, `…510`; clear `…520`, `…526`; blue `…532`, `…540` | `7fa80a8` | 8 of each part in purple, 8 in clear, 5 in blue. **The halves do not go together** (owner, 2026-12-29): front / back 92.7 / 92.3 and 92.9 / 92.5 mm long (model 92.8 both) |
| **Pack · v4 b** (came with v4 · display) | Two AAA clips, the magnetic pogo male (Xinyangze C5126845); OSP finish | 2026-11-20 | `W2026112015192662` | `Y90`, `SMT026112061272` | `d61a545` | 5 PCBs / 4 assembled |
| **Case, resin** (JLC3DP) | `shell.stl` and `bezel.stl`, SLA 8001 resin, in translucent and in transparent | 2026-11-14, files replaced 2026-11-17 after JLC's wall review | `W2026111502314201` | `D2026111531500017`, `…019`, `…022`, `…025` | `6a5d88b` (JLC's volume and area: 7.83 cm³ / 123.02 cm², 6.52 / 92.69) | 5 of each part in each colour. **Horrible, worse than the December batch** (owner, 2026-12-29); put down to the model's defects at the time |
| **Pack · v4 a** (came with v4 · bare) | The contacts before the magnetic male: single pins, magnets in a printed frame; ENIG finish | 2026-11-02 | `W2026110300432305` | `Y75`, `SMT026110264254` | `f8683e6` | 5 PCBs / 4 assembled |
| **Jig** | Programming jig: 62 × 93 mm, 1.6 mm, green, leaded HASL; an RP2040 and spring pins | 2026-11-01 | `W2026110203225639` | `Y71`, `SMT026110162529` | `c593d1c` | 5 PCBs / 5 assembled |

All packs: 70 × 70.4 mm panel, 2 layers. The design is 0.8 mm, ENIG, purple, but a, b and c were
built at 1.0 mm, b with OSP and c in green: JLC's form starts at 1.6 mm, OSP, green, so set all three.

## Cost per batch (USD, including shipping, duties and taxes)

| Batch | What | Parts | Shipping | Total |
|---|---|---|---|---|
| `W2026122615140749` | v4 · receptacle (30.30 + 229.42) + pack · v4 d (21.20 + 95.48). The solder paste, packaging and remarks JLC bills after its review are not in it | 376.40 | 35.09 | 575.38 |
| `W2026121918410507` | v4 · H5: 37.00 for the PCBs + 211.44 for assembly. The batch also carries other boards, not ours | 248.44 | shared | shared |
| `W2026121615454644` | Pack · v4 c | 136.06 | 23.98 | 215.17 |
| `W2026121121541180` | Case, resin (three colours) | 241.35 | 28.58 | 335.01 |
| `W2026112015192662` | v4 · display + pack · v4 b | 328.36 | 32.11 | 507.00 |
| `W2026111502314201` | Case, resin | 51.20 | 24.30 | 105.55 |
| `W2026110300432305` | v4 · bare + pack · v4 a | 401.39 | 31.07 | 554.99 |
| `W2026110203225639` | Jig | 89.80 | 24.55 | 152.61 |
| `W2026101800160488` | Proto 0 | 291.90 | 29.56 | 395.96 |
