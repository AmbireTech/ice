# Assembly guide (v4)

`index.html` is a step-by-step guide to putting an Ambire Ice together, one step per slide: what
you need, what to do, how to tell it is right and what can go wrong on the left, a map of the
board or the photo that step still needs on the right. Eight steps in three chapters (the board,
display and camera, the case), a "Before you start" slide and an "Afterwards" slide. Open it in a
browser (double-click works; it asks the network for nothing). Arrow keys or Back/Next step
through it; `index.html#3` opens step 3, `#start` and `#after` the two slides without a number.
Printed, it comes out as one document.

This is a first version, written from the repo's files; nobody has built a unit from it yet. A
line marked **OPEN** is something those files do not settle. The count per step shows beside its
number.

## Files

| File | What it is |
|---|---|
| `guide.md` | the text, and the only file to edit for wording: readable on its own |
| `page.html` | the layout and the page's script |
| `build.py` | reads both, draws the board maps, writes `index.html` |
| `index.html` | the built page |

## Rebuild

```bash
python3 build.py
```

Plain Python 3, no packages, no KiCad. Rebuild after editing `guide.md`, and after the board or
the case changes.

`guide.md`: a step is a `### N. Title` under a `## Chapter: Name`; it has exactly these `####`
sections, in this order: You need, Do, Right when, Can go wrong, Open, Picture, Sources. A plain
`## Title` is a slide without a number, with any sections. Every line of an Open section starts
with `OPEN:`. A Picture section lists `map: name | caption` (a board map `build.py` draws),
`photo: what the photo must show` (a placeholder) and `image: path | caption` (a picture already
in the repo, by its path from this folder; it is linked, not copied). The build stops on anything
else, on an image that is missing, and on a Sources line naming a file that is not in the repo.

The maps are drawn from `board/wallet.kicad_pcb` (connectors, pads, parts),
`docs/v4/enclosure/enclosure.json` (where the case holds the glass and the camera's head; the
screws) and `jig/frozen.json` (the programming pads), all read only. The numbers the text states
(the screws, the glass's place, the room behind the board, which way each connector opens, how
many programming pads the glass covers) are listed in `FACTS` in `build.py` and compared with
those files on every build: when the board or the case moves, the build stops and names the
sentence to correct. Rebuild the case's page data first (`enclosure/generate.py`) if the case
changed.

Not drawn: the panel rails, the display's flexes and their folds, the camera's flex, the case
halves. Those steps carry photo placeholders.
