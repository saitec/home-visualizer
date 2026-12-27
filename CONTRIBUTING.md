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

**Change a stop on the walk.** Open `apps/web/src/tour.js` and find the name. `line` is what people read, `at` is where they stand, `look` is what they look at, and `h` is the hour. Distances are in metres: x goes right, y goes up, z comes out towards the road. If you move `at`, people still walk the old path to get there, so keep it close by.

**Change how an hour looks.** Open `apps/web/src/view.js` and find `KEYS`. Each row is one hour: brightness, sky colour, how much sky, the three suns, sun colour, lamps, room glow, and the page colour. The hours in between are blended.

**Change a sound.** Pick one at [buttons.joshwcomeau.com](https://buttons.joshwcomeau.com). Add it to `button-sounds.js` in the same shape as the others, then name it in `VOICE` in `app.js`.

**Change a colour in the house.** Follow [packages/light](packages/light/README.md). It takes about an hour of computer time.

**Take new pictures.** `npm run shots`, then `npm run clips` (needs ffmpeg). Look at every one before you commit it.

## Reviewing

- Open the page. Don't review it from the code alone.
- Try dawn, noon and night, then the walk, then a phone.
- Does it still feel calm? One new thing at a time.
- Nothing personal: no address, no drawings, no faces, no names.

## You see this, do that

| You see | Do |
| --- | --- |
| "The 3D house did not start" | Open the page and look at the console. Usually a typo in `view.js` or `app.js` |
| "missing light/..." | A light picture didn't get copied. Run `npm run build` again |
| "too heavy" | A file is over 5 MB. Make it smaller, don't raise the limit |
| Everything black at one hour | A number in that row of `KEYS` is wrong |
| Green check, but the live page is old | Wait two minutes and reload. Still old? Look at the **live** step in Actions |
| Pages step says "Not Found" | Settings, Pages, Source: GitHub Actions |
