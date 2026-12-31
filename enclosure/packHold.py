#!/usr/bin/env python3
"""How hard the battery pack holds on the device, from the model's own dimensions.

The pack is held by two pairs of magnets, one at each side edge, and nothing else (docs/pack.md). enclosure/generate.py calls
check() with the geometry it has just built and stops if the hold falls under the targets below; by hand:

    ../../.venv-enclosure/bin/python enclosure/packHold.py              the model as published (docs/v4/enclosure/enclosure.json)
    ../../.venv-enclosure/bin/python enclosure/packHold.py --self-test  models that must fail do fail

The pull of a magnet on a magnet: each is two sheets of poles, whose fields and forces are exact in 2D
Fourier space; a side may hold several. Checked against a shop's holding force on steel (within 7 %) and a 3D
finite-volume model of this very pair (2026-12-31: 3 to 5 % more pull than here, 18 to 22 % more with the
clips' and the cells' steel behind the pack's magnet, which is left out here).
Everything here is calculated; what a real pack takes is measured by the test plan in docs/pack.md.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

MU0, GF = 4e-7 * np.pi, 9.80665e-3
# Remanence (T): what the grade promises at least, and typically. A magnet of unknown grade counts as N35.
# 250/175h: Standex-Meder's datasheet for NDFEB 10X5X1.9MM (version 05). N50: at least 1.40 on supermagnete's.
BR = {"N35": (1.17, 1.21), "250/175h": (1.18, 1.24), "N45": (1.32, 1.35), "N48": (1.37, 1.40), "N50": (1.40, 1.43)}
T_COAT = 0.03          # of a magnet's stated thickness is plating, not magnet
PIN_GF, PIN_TOL = 30.0, 0.20   # the male's four pins push the pack off (its datasheet, each)
CONNECTOR_GF = 140.0   # the connector's own magnets, healthy, pull or push at most this: never counted as help
# What can go wrong at once (mm): each print off its drawing (JLC3DP: +-0.2 within 100 mm), the two seats not flat on each other,
# a device magnet not touching its seat, the magnets thinner, the pairs off each other more than drawn, the rim further off the back.
TOL = {"print": 0.20, "seat": 0.15, "lift": 0.10, "thin": 0.10, "off": 0.30, "drop": 0.10}
# Targets. Walking, running and a hard shake of the hand stay under about 5 g; a drop is hundreds, and there
# the pack is meant to come off rather than break the case.
MIN_WORST_G = 5.0      # with every tolerance at its worst at once, pulled straight or tipped about any edge
MIN_NOMINAL_G = 10.0
MIN_PUSH_GF = 150.0    # the least sideways push on the pack's outermost edge that tips it off, all tolerances at their worst:
                       # the whole device (about 100 g) hung from that edge, and half as much again
MIN_NET_GF = 400.0     # as drawn, pins pushing, the connector's magnets dead
MAX_GROSS_GF = 1200.0  # and it must come off by hand


def _row(mags, h, n, thin=0.0):
    c = (np.arange(n) - n / 2 + 0.5) * h
    X, Y = np.meshgrid(c, c, indexing="ij")
    a = np.zeros((n, n))
    for m in mags:
        a[(abs(X - m["x"]) < m["w"] / 2) & (abs(Y - m["y"]) < m["l"] / 2)] = m["pole"]
    return a


def pull(row_a, row_b, gap, br_a, br_b, thin=0.0, off=(0.0, 0.0), h=0.1, span=44.0):
    """gf between two facing rows of magnets (plan positions in mm), `gap` between their faces; positive attracts."""
    n = int(span / h)
    mx = np.mean([m["x"] for m in row_a]); my = np.mean([m["y"] for m in row_a])
    at = lambda ms, o=(0, 0): [{**m, "x": m["x"] - mx + o[0], "y": m["y"] - my + o[1]} for m in ms]
    A, B = np.fft.fft2(_row(at(row_a), h, n)), np.fft.fft2(_row(at(row_b, off), h, n))
    k = 2 * np.pi * np.fft.fftfreq(n, h)
    K = np.hypot(*np.meshgrid(k, k, indexing="ij"))
    cross = np.real(np.conj(A) * B)
    f = lambda z: float((cross * np.exp(-K * z)).sum()) / n / n * h * h / 2
    ta, tb = row_a[0]["t"] - T_COAT - thin, row_b[0]["t"] - T_COAT - thin
    return (f(gap) - f(gap + ta) - f(gap + tb) + f(gap + ta + tb)) * br_a * br_b / MU0 * 1e-6 / GF


def turned(row, centre):
    """The row where it lands with the pack turned half round about `centre`."""
    return [{**m, "x": 2 * centre[0] - m["x"], "y": 2 * centre[1] - m["y"]} for m in row]


def evaluate(g):
    """Three cases: as drawn; "worst", with every tolerance at its worst at once: the back's skin and the tray's ridges both too
    thick, and the pack's magnets, which stand on the board, too thin to reach up; and "low", the other way: ridges printed too low, so the
    pack stands on its magnets' faces, a narrower seat, and rocks further before its rim lands.
    g: gap (mm between magnet faces), below (how far the pack's magnets end under the ridges' top), pack / device ({"W": [...], "E": [...]} magnets with x, y, pole, t, w, l;
    grades), pins (x, y of the row's middle), seat (x0, y0, x1, y1: the ridges, which the pack rests on),
    rim and drop (the tray's own edges, and how far they stand off the back),
    reach (mm from the seat to the pack's outer face), mass (g), com (x, y), middle (x, y of the pack's outline). Returns the numbers and the list of what misses its target."""
    out, bad = {}, []
    mags = [m for s in "WE" for m in g["pack"][s]]
    faces = [min(m["x"] - m["w"] / 2 for m in mags), min(m["y"] - m["l"] / 2 for m in mags),
             max(m["x"] + m["w"] / 2 for m in mags), max(m["y"] + m["l"] / 2 for m in mags)]
    for case, ib in (("nominal", 1), ("worst", 0), ("low", 0)):
        worst = case != "nominal"
        gap = g["gap"] + {"nominal": 0.0, "worst": 2 * TOL["print"] + TOL["thin"] + TOL["seat"] + TOL["lift"],
                          "low": TOL["print"] - g["below"] + TOL["seat"] + TOL["lift"]}[case]
        seat = faces if case == "low" else g["seat"]
        drop = g["drop"] + {"nominal": 0.0, "worst": TOL["drop"], "low": TOL["drop"] + TOL["print"] - g["below"]}[case]
        off = (TOL["off"], TOL["off"]) if worst else (0.0, 0.0)
        thin = TOL["thin"] if worst else 0.0
        br = (BR[g["packGrade"]][ib], BR[g["deviceGrade"]][ib])
        row = lambda s, more=0.0: min(pull(g["pack"][s], g["device"][s], gap + more, *br, thin, (sx * off[0], sy * off[1]))
                                      for sx in ((1, -1) if worst else (1,)) for sy in ((1, -1) if worst else (1,)))
        rows = {s: row(s) for s in "WE"}
        pins = 4 * PIN_GF * (1 + (PIN_TOL if worst else 0))
        gross = sum(rows.values())
        # Tipping: each force times its distance from the edge the pack turns about. That is first the edge of its
        # seat; it rocks there until the tray's own rim lands on the back, and has to be turned about the rim from then on,
        # the magnets a little further apart. It takes the harder of the two to get it off.
        mid = {s: (np.mean([m["x"] for m in g["pack"][s]]), np.mean([m["y"] for m in g["pack"][s]])) for s in "WE"}
        tip, push = {}, {}
        for i, edge in enumerate(("west", "north", "east", "south")):
            sign, axis, first, last = (1 if i < 2 else -1), i % 2, seat[i], g["rim"][i]
            slope = drop / abs(first - last)
            loads = []
            for at, lifted in ((first, 0.0), (last, slope)):
                arm = lambda p: sign * (p[axis] - at)
                held = sum((row(s, lifted * sign * (mid[s][axis] - first)) if lifted else rows[s]) * arm(mid[s]) for s in "WE") - pins * arm(g["pins"])
                loads.append((held / arm(g["com"]) / g["mass"], held / g["reach"]))
            tip[edge], push[edge] = max(v[0] for v in loads), max(v[1] for v in loads)
        out[case] = {"gap": round(gap, 3), "rowW": round(rows["W"]), "rowE": round(rows["E"]), "gross": round(gross), "pins": round(pins),
                     "net": round(gross - pins), "straight_g": round((gross - pins) / g["mass"], 1), "tip_g": {e: round(v, 1) for e, v in tip.items()},
                     "push_gf": {e: round(v) for e, v in push.items()}}
        least = min(out[case]["straight_g"], *out[case]["tip_g"].values())
        out[case]["least_g"] = least
        need = MIN_WORST_G if worst else MIN_NOMINAL_G
        if least < need:
            bad.append(f"{case}: lets go at {least} g, under {need}")
    for case in ("worst", "low"):
        if min(out[case]["push_gf"].values()) < MIN_PUSH_GF:
            bad.append(f"{case}: a push of {min(out[case]['push_gf'].values())} gf on its outer edge tips it off, under {MIN_PUSH_GF:.0f}")
    n_ = out["nominal"]
    if n_["net"] < MIN_NET_GF:
        bad.append(f"net {n_['net']} gf as drawn, under {MIN_NET_GF:.0f}")
    if n_["gross"] + CONNECTOR_GF > MAX_GROSS_GF:
        bad.append(f"the magnets pull {n_['gross']} gf: too hard to take off by hand (over {MAX_GROSS_GF:.0f} with the connector's)")
    out["repelling_connector_net"] = round(n_["net"] - CONNECTOR_GF)
    if out["repelling_connector_net"] < g["mass"] * MIN_WORST_G:
        bad.append(f"with the connector's magnets repelling only {out['repelling_connector_net']} gf are left")
    # turned half round in its channel, as close as if it could seat: every pair must push
    br = (BR[g["packGrade"]][1], BR[g["deviceGrade"]][1])
    out["turned"] = {s: round(pull(turned(g["pack"]["E" if s == "W" else "W"], g["middle"]), g["device"][s], g["gap"], *br)) for s in "WE"}
    if max(out["turned"].values()) > 0:
        bad.append(f"turned half round the pack is pulled on: {out['turned']} gf")
    return out, bad


def line(r):
    n, w, l_ = r["nominal"], r["worst"], r["low"]
    return (f"the pack's hold (calculated): {n['gross']} gf of magnets - {n['pins']} of pins = {n['net']} gf as drawn, magnets {n['gap']:.2f} mm apart, "
            f"lets go at {n['least_g']} g; worst case {w['net']} gf ({w['gross']} - {w['pins']}, {w['gap']:.2f} mm), {w['least_g']} g ({l_['net']} gf, {l_['least_g']} g with the ridges low); "
            f"a push on its outer edge tips it off at {min(n['push_gf'].values())} gf, worst case {min(*w['push_gf'].values(), *l_['push_gf'].values())}; "
            f"turned half round the pairs push it off ({r['turned']['W']}, {r['turned']['E']} gf)")


def check(g):
    r, bad = evaluate(g)
    if bad:
        raise SystemExit("the pack does not hold: " + "; ".join(bad) + "\n" + json.dumps(r))
    return r


def self_test(g):
    """The model passes; each of these must not."""
    flip = lambda rows, sides="WE": {s: [{**m, "pole": -m["pole"] if s in sides else m["pole"]} for m in v] for s, v in rows.items()}
    cases = {
        "the plastic between them 0.5 mm thicker": {"gap": g["gap"] + 0.5},
        "a second skin, over the pack's magnets": {"gap": g["gap"] + 0.8},
        "the pack's magnets half as thick": {"pack": {s: [{**m, "t": m["t"] / 2} for m in v] for s, v in g["pack"].items()}},
        "the pack's magnets half as long": {"pack": {s: [{**m, "l": m["l"] / 2} for m in v] for s, v in g["pack"].items()}},
        "the pack's poles both swapped": {"pack": flip(g["pack"])},
        "one of the pack's magnets upside down": {"pack": flip(g["pack"], "E")},
        "the pairs 3 mm off each other": {"device": {s: [{**m, "x": m["x"] + (3 if s == "E" else -3)} for m in v] for s, v in g["device"].items()}},
        "a pack twice as heavy": {"mass": 2 * g["mass"]},
        "a pack that also goes on turned": {k: flip(g[k], "E") for k in ("pack", "device")},
        "magnets no hand gets off": {"gap": 0.3},
        "a pack 8 mm taller": {"reach": g["reach"] + 8},
    }
    ok = True
    r, bad = evaluate(g)
    print("PASS" if not bad else "FAIL", "the model as built:", bad or line(r))
    ok &= not bad
    for name, change in cases.items():
        _, bad = evaluate({**g, **change})
        print("PASS" if bad else "FAIL", f"{name}: " + (f"refused ({bad[0]})" if bad else "ACCEPTED, it must not be"))
        ok &= bool(bad)
    return ok


if __name__ == "__main__":
    src = Path(__file__).resolve().parent.parent / "docs/v4/enclosure/enclosure.json"
    geometry = json.loads(src.read_text(encoding="utf-8"))["pack"]["hold"]["geometry"]
    if "--self-test" in sys.argv:
        raise SystemExit(0 if self_test(geometry) else 1)
    result = check(geometry)
    print(line(result))
    print(json.dumps(result, indent=1))
