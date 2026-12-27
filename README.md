# Home visualizer

A personal home construction project: the house our family is building, as a small clean model you can turn, walk through and take apart in your browser.

**Hosted version: [saitec.github.io/home-visualizer](https://saitec.github.io/home-visualizer/)**

[![The house going from first light to night](docs/day.gif)](https://saitec.github.io/home-visualizer/)

A house takes a couple of years to build. Drawings are hard to read, and nobody wants to imagine a staircase from a floor plan. So this page lets anyone in the family stand in the kitchen before the kitchen exists.

## What you can do

There are six toys along the bottom. Each one does one thing, and each one sounds like a different real button.

| Toy | What it does |
| --- | --- |
| Arrow | **Walk** through the house. 18 stops, from the road to the terrace. Drag to look around |
| Hand | **Build** it, in 13 stages, from empty land to the lamp at the door |
| Text cursor | Show the **names** of the rooms |
| Magnifier | Jump straight into one of the **rooms** |
| Four way arrow | Pull the **floors** apart, or look at one at a time |
| Hourglass | Move the sun through the **day**, from dawn to night |

Drag the house to turn it. Scroll or pinch to get closer. The round button in the corner turns the sounds off, and it remembers.

| Building it | Taking it apart |
| --- | --- |
| ![The house being built](docs/build.gif) | ![The floors lifting off each other](docs/floors.gif) |

Every picture is in the [tour](docs/tour.md). The films are [day](docs/day.mp4), [build](docs/build.mp4), [floors](docs/floors.mp4) and [walk](docs/walk.mp4).

## Start it on your computer

You need [Node](https://nodejs.org) 20 or newer. Then:

```bash
npm install
```

```bash
npm start
```

Open the address it prints. That's the whole site, running the way it runs live.

## What is where

```
apps/web/src/        the page itself. This is what you edit
  index.html         the page and its loading screen
  ui.css             every colour, size and shape of the controls
  app.js             the toys, the bar above them, the camera, all the words
  view.js            draws the house and mixes the light for each hour
  tour.js            the 18 stops of the walk: name, line, where you stand
  rooms.js           the room names shown on the floor plans
  clicks.js          plays the button sounds
  button-sounds.js   the sounds themselves
  house-data.js      the shape of the house, packed small
  light/             the light and shadow, worked out beforehand
  toys.js, toys/     the six see-through toys
apps/web/build.mjs   makes apps/web/dist, which is what goes live
packages/checks/     opens the site like a visitor and complains if it broke
packages/light/      works out the light again if the house changes
docs/                pictures, films and the tour
```

## I want to change something

| I want to change | Go to |
| --- | --- |
| What a stop on the walk says | `apps/web/src/tour.js`, the `line` of that stop |
| A room's name on the plan | `apps/web/src/rooms.js` |
| The words for a building stage | `STAGES` near the top of `apps/web/src/app.js` |
| The hour the page opens at | `hour = 9` in `apps/web/src/app.js` |
| How bright or warm an hour looks | `KEYS` in `apps/web/src/view.js`, one row per hour |
| The colour of a wall or a sofa | `PAL` in `packages/light/prep.py`, then [work out the light again](packages/light/README.md) |
| Which sound a toy makes | `VOICE` near the top of `apps/web/src/app.js` |
| The controls | `apps/web/src/ui.css` |

[CONTRIBUTING.md](CONTRIBUTING.md) walks through the common ones step by step. You can change words right on GitHub without installing anything.

## How it goes live

Push to `main`. GitHub builds the site, opens it in a real browser and runs the checks. If they pass, it goes live a few minutes later. If they fail, the old version stays up and nothing breaks. The steps are in `.github/workflows/site.yml`.

To switch it on in a fresh copy of this repo: **Settings, Pages, Source: GitHub Actions**. That's one time only.

**To undo a change**, open the commit on GitHub and press **Revert**, or run `git revert` on it and push. The previous version goes live the same way.

## Why it's quick

Light is the slow part of 3D. So the light here was worked out once, slowly, and saved as pictures: the morning sun, the midday sun, the evening sun, the sky, the lamps, the glow inside rooms, and the floors when they're lifted. Your phone only mixes those seven together for the hour you picked.

That gives three nice things:

- It's sharp all the time, even while you drag. Nothing gets blurry to keep up.
- When nothing moves, nothing is drawn, so it doesn't eat the battery.
- Shadows are soft and real, because a proper light simulator made them.

The cost is that a new wall needs new light. That's what `packages/light` is for.

## What the checks protect

`npm run check` opens the finished site and fails with one plain sentence if:

- a file is missing or far too heavy
- the 3D house doesn't start, or anything throws an error
- the page scrolls sideways, a toy falls off the screen, or text gets too small, at phone, tablet and laptop sizes
- any of the six toys stops doing its job
- the picture loses sharpness while you drag
- the sounds don't load, or they play when muted
- somebody without 3D graphics sees an empty page instead of a picture

## How agents should read this

Start with [AGENTS.md](AGENTS.md). It's under a page: the commands, what never to do, and what "done" means. `house-data.js`, `button-sounds.js` and everything in `light/` are made by tools. Don't read them, they're megabytes of packed numbers.

## How people should treat this

It's a real family's home. Please be kind with it.

- Have a look around, borrow ideas, learn from the code.
- Don't add the address, the drawings, phone numbers or anything about who lives here. Not in the code, not in issues, not in pictures.
- The model shows the idea of the house. **Don't build from it.** Sizes were read off drawings by eye and rounded.
- The furniture and the colours inside are guesses until somebody picks the real ones.

## Things to keep in mind

- **This repo is public.** Everything pushed here can be seen by anyone, forever, even after you delete it.
- **Look at it on a phone before you call it done.** Most of the family will open it there.
- **Text on the walk goes past quickly.** One short line per stop is plenty.
- **Range Rover and Kia Carens** are names that belong to their makers. The cars were modelled for this page, and neither company has anything to do with it.
- **Sounds should stay quiet.** If you change one, keep it soft. People open this in offices.
- **Fonts come from Google.** If they don't load, the page falls back to the system font and still works.

## Once a month

Ten minutes keeps it healthy:

1. Open the live page on a phone and take the walk to the end.
2. Look at the **Actions** tab. The last run should be green.
3. Run `npm outdated`. Update three.js only when you have time to look at every hour of the day afterwards.
4. If the real house moved on, update the words, or the hour, or the paint.
5. Run `npm run shots` and `npm run clips` so the pictures here match the page.

## What's still not perfect

- Up close you can find a few hairlines where two wall blocks meet, and a small dark speck on some sofas.
- The first floor is drawn like the second. They're meant to be nearly the same, but it isn't exact.
- The first visit downloads about 13 MB, mostly light. After that the browser remembers it.
- The tool that first drew the walls isn't in this repo. Its result is, in `packages/light/geo.bin.gz`. So you can change colours and light here, but moving a wall means a new model.
- It has been tested in Chromium at phone and laptop sizes. Real phones and Safari still need a person.

## Who made what

The six toys, the button sounds and three.js are other people's work. [THIRD-PARTY.md](THIRD-PARTY.md) says whose. There's no licence on the rest, which means all rights are kept by the owner of this repo.
