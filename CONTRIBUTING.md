# Changing things

## The easy way, no installing

Good for words.

1. Open the file on GitHub. The table in the [README](README.md#i-want-to-change-something) says which one.
2. Press the pencil, change the words, press **Commit changes**.
3. Choose **Create a new branch** and open the pull request.
4. Wait for the check to go green, then press **Merge**. It's live a few minutes later.

## The proper way

```bash
npm install
```

```bash
npx playwright install chromium
```

```bash
npm start
```

Change something in `apps/web/src`, run `npm start` again and reload the page. Before you push:

```bash
npm run check
```

## Common jobs

**Change words.** Titles, buttons and the preview text are in `apps/web/src/index.html`. Room names are in `packages/house/src/sitedata.py`, and in `apps/web/src/home/plan.json` if you only want to fix a spelling.

**Make a room brighter or darker.** In `apps/web/src/app.js`, find `exp`. Two numbers per room, morning then evening. Most rooms use `[3.5, 1.85]`.

**Change the film.** Find `SHOTS` in `apps/web/src/app.js`. `s` is seconds. `a` and `b` are where the shot starts and ends: three numbers for where the camera stands, three for what it looks at. Metres, x goes right, y goes up, z comes out towards the road. Keep it between 30 and 60 seconds.

**Move furniture, change a colour, add a lamp.** Follow [packages/house](packages/house/README.md). It takes over an hour of computer time.

**Change a building stage.** That's the other page: `STAGES` in `apps/web/src/build/app.js`.

**Take new pictures.** `npm run shots`, then `npm run clips` (needs ffmpeg). Look at every one before you commit it.

## Reviewing

- Open the page. Don't review it from the code alone.
- Walk it: courtyard, stairs, one bedroom, terrace, the front. Then the evening. Then a phone.
- Put it next to a photo of a real room. What gives it away? [docs/style.md](docs/style.md) has the rules.
- Does it still feel calm? One new thing at a time.
- Nothing personal: no address, no drawings, no faces, no names.

## You see this, do that

| You see | Do |
| --- | --- |
| "the 3D house did not start" | Open the page and look at the console. Usually a typo in `view.js` or `app.js` |
| "missing home/..." | A file didn't get copied. Run `npm run build` again |
| "too heavy" | A file is over 8 MB. Make it smaller, don't raise the limit |
| Stripes or black patches on walls | The light is older than the shape. Work out the light again |
| Something vanishes when you turn | Run `node packages/house/seen.cjs` |
| Green check, but the live page is old | Wait two minutes and reload. Still old? Look at the **live** step in Actions |
| Pages step says "Not Found" | Settings, Pages, Source: GitHub Actions |
