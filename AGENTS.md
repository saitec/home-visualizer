# For agents

A static page: a 3D model of a family's house. No framework, no backend.

```bash
npm install && npx playwright install chromium
npm run build    # apps/web/src -> apps/web/dist
npm run check    # builds, then opens it like a visitor. Must pass
npm start        # serves it under /home-visualizer/, like GitHub Pages
npm run shots    # docs/shots
npm run clips    # docs/*.mp4 and *.gif, needs ffmpeg
```

## Where things are

`app.js` holds the toys, camera and words. `view.js` draws. `tour.js` holds the walk. The README has the full map.

Never open `house-data.js`, `button-sounds.js` or `light/`. They are packed data, made by tools.

## Never

- Add an address, a phone number, a person's name, the drawings or the architect's picture. This repo is public.
- Lower the resolution while the house moves. The owner asked for it to stay sharp.
- Bring back synthesised clicks. Only the recorded button sounds.
- Make it photoreal. It's a clean, matte, quiet model on a plain page.
- Edit `apps/web/dist`. It's made by the build.
- Raise a limit in the checks to make them pass.
- Add credits to tools or assistants, in files or commits.

## How the tricky parts behave

- Light is seven grey pictures per part, packed into two textures and mixed by hour in the shader. Order: sky, morning sun, midday sun, evening sun, lamps, room glow, floors apart. `view.js` and `packages/light/pack.py` must agree on order and scale.
- Points in `house-data.js` are stored in columns, not rows. Same two files.
- It draws only when something changed. If you change what's on screen, call `view.touch()` or `view.apply()`.
- `window.__home` is for the checks: `setMode`, `hour`, `seek`, `st`, `orb`.
- Tapping the toy that's already on plays or pauses it. Tests that call `setMode` twice will see that.
- Every path is relative, because the site lives in a folder.

## Done means

`npm run check` passes, you looked at dawn, noon, night, one room and a phone, and the README still tells the truth.
