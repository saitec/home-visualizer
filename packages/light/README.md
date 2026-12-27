# Working out the light

The page never works out light itself. This does, once, with Blender. Run it when a colour or the light changes.

You need Python 3.13 and about an hour of computer time.

```bash
pip install bpy==5.3.1 numpy pillow scipy
```

```bash
cd packages/light
```

```bash
python bake.py 1536 24 out/baked ground,site,front,f0,f1,f2,f3 fill,sky,sunB,open,lamp,sunA,sunC
```

```bash
python pack.py out/baked ../../apps/web/src
```

`bake.py` takes the picture size, how many samples (more is cleaner and slower), a folder, the parts of the house and the lights. For a quick look use `512 8`. `pack.py` needs every part and every light to be there.

| File | What it is |
| --- | --- |
| `geo.bin.gz`, `geo.json` | the shape of the house |
| `prep.py` | the colours (`PAL`), and which bits to leave out |
| `bake.py` | the lights and the slow part |
| `oidn.py` | cleans the grain out of the light |
| `pack.py` | writes `house-data.js` and `light/` |

If you change how `pack.py` stores things, change `apps/web/src/view.js` to match.
