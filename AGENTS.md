# For agents

A static page: a realistic 3D house you walk through. three.js, no framework, no backend. `/build/` is an older, simpler page about how it gets built.

```bash
npm install && npx playwright install chromium
npm run build    # apps/web/src -> apps/web/dist
npm run check    # builds, then opens it like a visitor. Must pass. "npm run check -- film" runs one
npm start        # serves it under /home-visualizer/, like GitHub Pages
npm run shots    # docs/shots, and the preview picture
npm run clips    # docs/*.mp4 and *.gif, needs ffmpeg
bash packages/house/make.sh   # rebuilds the house itself, over an hour
```

## Where things are

`app.js` walking, buttons, film. `view.js` loading and shaders. `walk.js` standing and paths. `packages/house` makes everything in `apps/web/src/home`. The README has the full map, `docs/style.md` says how it should look.

Never open `src/home/`, `house-data.js`, `button-sounds.js` or `light/`. They are packed data.

## Never

- Add an address, a phone number, a person's name, the drawings or the architect's picture. This repo is public.
- Lower the resolution or blur anything while the view moves. The owner asked for it to stay sharp.
- Use synthesised clicks. Only the recorded button sounds.
- Edit `apps/web/dist` or anything in `src/home` by hand.
- Raise a limit in the checks to make them pass.
- Add credits to tools or assistants, in files or commits.

## How the tricky parts behave

- Light is stored as stops, 2^-10 to 2^3.2, 8 bits. `packages/house/src/export.py` and `view.js` must agree.
- Flat parts (`L`) read light from a picture, everything else (`V`, scans) from its points. Day light leaves out direct sun, which is drawn live with one still shadow picture.
- If the shape changes, bake again. Light belongs to exact points.
- All floors' bare shells load first (`*_shell.bin`), or sun falls in where the next floor should be.
- `g/seen.json` lists what each room can see. Rerun `packages/house/seen.cjs` after a change, or things vanish.
- It draws only when something changed. Call `V.touch()` if you change what's on screen.
- `window.__home` is for the checks: `V`, `st`, `go`, `walkTo`, `filmPose`, `frame`, `places`. Set `window.__hold` before loading to draw frames yourself.
- Every path is relative, because the site lives in a folder.

## Done means

`npm run check` passes, you looked at the courtyard, one room upstairs and the front, morning and evening, laptop and phone, and the README still tells the truth.
