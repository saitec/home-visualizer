# The house

Everything on the page starts here, from one file: `plan.json`. It has every wall, window and door, in metres. The rest is worked out from it with Blender, once, and saved.

You only need this if a wall, a chair, a colour or a lamp changes. Words and buttons live in `apps/web/src`.

## Run it

You need Python 3.13, about 3 GB of disk, [toktx](https://github.com/KhronosGroup/KTX-Software/releases) 4.4 and about two hours. No graphics card.

```bash
pip install bpy==5.3.1 numpy pillow scipy
```

```bash
bash packages/house/make.sh
```

It runs these steps. You can name just the ones you need, like `make.sh pack walk light publish`.

| Step | What it does |
| --- | --- |
| `get` | downloads the scans, all CC0 |
| `materials` | gives them this house's colours, at their real size |
| `model` | builds the whole house and saves `out/home.blend`, which opens in Blender |
| `hide` | finds the faces nobody can ever see, so the page can skip them |
| `pack` | writes shapes and surfaces small enough for a phone |
| `walk` | works out where a person can stand, and the line drawings |
| `light` | works out how light bounces, morning and evening. The slow one |
| `publish` | copies it all into the website and takes the little pictures for Places |

If `toktx` isn't in your path, set `KTX` to its folder. `SPP=8` makes a quick, grainy version of the light.

## Which file does what

| I want to change | Go to |
| --- | --- |
| A wall, window or door | `plan.json`. `a` and `b` are where it starts and ends, `c` is where it stands |
| A colour or a surface | `src/mktex.py`, one line each |
| A ground floor room, from its panels to its ceiling | `src/ground.py`, one block per room, in feet where the drawings are |
| The courtyard, the rooms upstairs and the garden | `src/furnish.py`, one block per room |
| Something drawn for this house, like a bed, a door or a lamp | `src/pieces.py` |
| The front, the arch, the stairs, the railings | `src/shell.py` |
| Lamps, sun, sky | `src/scene.py` |
| Where the pictures are taken from | `src/cams.py` |

`python src/snap.py day test 960 600 64 court` renders one picture in Blender. That's the truth the website is measured against. The big stills in `docs/stills` are the same command at `2560 1440 40`, about 12 minutes each.

## Good to know

- North, the road, is `+z`. The dining and kitchen side is `-x` and gets the morning sun.
- Big flat surfaces keep their light in a picture. Small things keep it in their corners. The morning sun itself is drawn live, so its edges stay sharp.
- Light is stored as stops, from 2^-10 to 2^3.2. `src/export.py` and `apps/web/src/view.js` must agree on that.
- After any change to the shape, do `pack`, `walk`, `light` and `publish` again. Light that belongs to an older shape lands on the wrong corners.
