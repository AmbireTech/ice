# Case files for JLC3DP (2026-12-29)

The files as ordered. Built from `enclosure/generate.py` with `BACK_STRETCH=0.3`, because the December backs read 0.3-0.5 mm short.
**Do not reuse these backs for the next order:** build them without the stretch (owner, 2026-12-30; `docs/design.md`, "A fab gets the model as drawn").
`-3screws` adds `SKIP_SCREWS=H4`: no screw beside USB-C.

    ENCLOSURE_OUT=<folder> BACK_STRETCH=0.3 [SKIP_SCREWS=H4] ../../.venv-enclosure/bin/python enclosure/generate.py

SLA, 8001 resin, transparent, oil spraying; purple and blue with clear dyeing. Per colour: 2 of each `-4screws`
file and 3 of each `-3screws` file. Those take the
`-nostops` backs (from `4c2d123`, before the stops behind the joystick). Red (clear dyeing) is the only colour with
the stops (owner, 2026-12-29): 1 of `back-4screws`, `back-3screws` and of each front.

These backs do not take the pack with magnets (2026-12-31): no grooves, no pockets. The fronts fit the new back. The next order is
`shell.stl`, `tray.stl` and `cover.stl` from `enclosure/out/`, as drawn.
