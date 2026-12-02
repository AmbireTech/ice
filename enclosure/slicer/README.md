# partslice

CLI-based mSLA slicer optimized for parts/enclosures.

Slicers for resin printers are built around miniatures, where a support scar or a few hundredths
of a millimetre do not matter. A mechanical part needs the opposite: walls that stay straight, a
tongue that fits its slot, and supports that come off without taking a thin wall with them. In a
GUI slicer that takes a session of hand-tuning, and the session cannot be repeated exactly on the
next revision of the part.

partslice starts from one slice that printed well. It reads that file back, works out how each
part stood on the plate and what held it up, and applies the same to the next version of the
model, from the command line, the same way every time. Then it reads its own output back and
tells you where it differs from the reference.

It was developed for an electronics enclosure. It is early: it has produced files, and no print
from it exists yet. Today it supports one printer (Anycubic Photon Mono M7 Pro) and one format
(the `.pwsz` that CHITUBOX writes for it).

## Quick start

Python 3.9 or newer with `numpy scipy opencv-python trimesh shapely rtree networkx`.

Derive a profile once, from a slice that printed well and the STLs that went into it:

    python3 derive.py good_print.pwsz --printer printers/anycubic_photon_mono_m7_pro.json \
        --part lid=lid_v1.stl --part base=base_v1.stl \
        --compensation 1.009,1.009,1.005 --out profiles/good --work work/good

Slice the next revision with it, and check the result against the reference:

    python3 slice.py --profile profiles/good --part lid=lid_v2.stl --part base=base_v2.stl \
        --variant B --coupon coupon.stl --out plate.pwsz
    python3 check.py plate.pwsz --profile profiles/good --reference good_print.pwsz \
        --work plate.work --part lid=lid_v2.stl --part base=base_v2.stl

`check.py` writes `plate - report.txt` and `plate - views.png` next to the file. Each script's
`--help` lists the rest.

## How it works

`derive.py` reads the reference slice layer by layer. It fits each STL into the pixels to recover
its pose (rotation, shrinkage-compensation scale, place on the plate), and whatever is left after
taking the model away is supports and base. Those pixels are stored as they are. It also
recognises the contacts with the model and the pillars it can trace, and copies the exposure and
lift table and the resin settings out of the file.

`slice.py` puts each new STL in the reference's pose and cuts it itself: a pixel is on when its
centre is inside the model, no anti-aliasing. A changed model is first lined up with the old one
on the surfaces they share, so the old supports still meet it. The supports are the reference's
own pixels, carried over. Where the new surface has moved away from a tip, the tip is run on to
reach it; where a tip no longer has anything to hold, the report says so. A coupon, if you give
one, is placed flat at scale 1 in a spot that depends only on the profile, so every file from
that profile carries it in the same place.

`--variant B` adds supports along each part's starting edge, the strip that prints first and
tends to curl: a tip in the middle of every gap wide enough to take one, a tip next to each end,
and diagonal braces between neighbouring columns under the edge. Their sizes are measured from
the reference's supports (`edge.py`).

`check.py` measures the output and the reference the same way and prints them side by side: the
settings table, how well the model's pixels match, cured area per layer and in the first layer,
support groups that do not reach the plate, islands, contacts and their thickness, contacts on
a face you marked as cosmetic, and UVtools' issue counts if you point it at `UVtoolsCmd`. None of
that measures peel force, warp, surface finish or how the supports come off. Only a print does.

A profile is a folder: `profile.json`, the reference STLs, one support volume per part and the
settings files taken from the reference. The part that is worth reading looks like this
(`examples/profile.example.json` has a fuller one):

    {
      "reference": "good_print.pwsz",
      "printer": "anycubic_photon_mono_m7_pro.json",
      "layer_height": 0.1,
      "layer_table": {"head": [[25.0, 5.0, 2.67], "..."], "normal": [1.8, 4.0, 2.67]},
      "parts": {
        "lid": {
          "pose": {"R": "3x3 rotation", "S": [1.009, 1.009, 1.005], "t": "mm on the plate", "c0": "model point that lands on t"},
          "supports": "supports_lid.npz",
          "contacts": [{"at": [61.2, 110.9, 6.1], "dir": [0.1, 0.0, 0.99], "d": 0.62}]
        }
      },
      "cosmetic_faces": {"lid": [0, 0, 1]}
    }

A printer is a small JSON file in `printers/`: name, format, resolution and pixel size (the
pixels need not be square).

## Status

Works today: deriving a profile from a CHITUBOX `.pwsz`, slicing the same or a revised model
with it, starting-edge supports, the coupon, and the checks. The output opens in UVtools.

Not there yet: supports are carried over from the reference, not generated from nothing, so a
new part needs a first good slice from another slicer, and a heavily changed part will lose
supports this tool does not replace. Objects on the reference plate that match none of the given
STLs are left out. One printer, one format, no anti-aliasing.

Planned: calibration from a printed coupon. Resin shrinks, and light bleeds past the edge of
every pixel; the two need different corrections (a scale for shrinkage, a per-edge offset for
bleed) and both can be measured from one coupon with inside and outside dimensions. Today the
scale is whatever the reference used, and there is no edge offset.

Nothing here has been printed. Treat a file from it as you would a first slice from any new tool.
