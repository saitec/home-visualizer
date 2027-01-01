# Home visualizer

A personal home construction project: the house our family is building in 3D, real enough to walk through before it exists. It runs in your browser.

**Walk in: [saitec.github.io/home-visualizer](https://saitec.github.io/home-visualizer/)**

[![The courtyard as the morning turns to evening](docs/evening.gif)](https://saitec.github.io/home-visualizer/)

A house takes a couple of years to build. Drawings are hard to read, and nobody wants to imagine a staircase from a floor plan. So this page lets anyone in the family stand in the kitchen before the kitchen exists.

## What you can do

You start in the courtyard, at eye height, on a quiet morning. Then:

| To do this | On a computer | On a phone |
| --- | --- | --- |
| Look around | Drag | Swipe |
| Walk | W A S D or the arrows. Shift goes faster | The small stick |
| Go to a spot | Click the floor there | Tap the floor there |

And the buttons:

| Button | What it does |
| --- | --- |
| **Places** | 24 spots, floor by floor, each with a little picture. Tap one and you're there |
| **Plans** | The three floor plans, with a dot where you stand. Tap anywhere on a plan to go there |
| **Morning** | Lets the evening come. The lamps go on. Press again for morning |
| **Watch the film** | A 58 second walk, from the plan to the front of the house at dusk |
| Speaker | Button sounds on or off |
| Corners | Full screen |

[Watch the film here](docs/film.mp4) if you'd rather not open the page. This copy still shows the old ground floor; the button on the page plays the new one.

| Courtyard | Kitchen |
| --- | --- |
| ![The courtyard with its tulsi stand](docs/shots/court.jpg) | ![The kitchen](docs/shots/kitchen.jpg) |
| **Pooja** | **The front, in the evening** |
| ![The carved teak pooja](docs/shots/pooja.jpg) | ![The front of the house at dusk](docs/shots/front-evening.jpg) |

Those four are straight from the page. The same house, drawn slowly in Blender, looks like this. It's what the page is measured against:

![The courtyard, drawn in Blender](docs/stills/courtyard.jpg)

There are six of these, 1920 pixels wide, good for printing. Every picture is in the [tour](docs/tour.md).

There's a second, simpler page too: [see it being built, step by step](https://saitec.github.io/home-visualizer/build/), from empty land to the lamp at the door.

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
apps/web/src/          the page itself. This is what you edit
  index.html           the buttons, the loading screen, the words people share
  home.css             every colour, size and shape of the controls
  app.js               walking, the buttons, the film
  view.js              draws the house, morning and evening
  walk.js              where you can stand, and the way round the furniture
  home/                the house, packed small. Made by packages/house
  build/               the simpler build-it page
apps/web/build.mjs     makes apps/web/dist, which is what goes live
packages/house/        builds the house from the plan, with Blender
packages/checks/       opens the site like a visitor and complains if it broke
packages/light/        works out the light for the build-it page
docs/                  pictures, films, the tour, and how it should look
```

## I want to change something

| I want to change | Go to |
| --- | --- |
| The title, or what people see when I share the link | the top of `apps/web/src/index.html` |
| The words on a button | `apps/web/src/index.html` |
| A colour or size of the controls | `apps/web/src/home.css`, the first line has the colours |
| How fast you walk | `run` in `apps/web/src/app.js` |
| How bright a room looks | `exp` near the top of `apps/web/src/app.js`. First number morning, second evening |
| The film | `SHOTS` in `apps/web/src/app.js`. One line per shot: how long, from where, to where |
| A ground floor room | `packages/house/src/ground.py`, one block per room, then work out the light again |
| Another wall, sofa, lamp or paint colour | [packages/house](packages/house/README.md), then work out the light again |
| A building stage on the build-it page | `STAGES` in `apps/web/src/build/app.js` |

[CONTRIBUTING.md](CONTRIBUTING.md) walks through the common ones step by step. You can change words right on GitHub without installing anything.

## How it goes live

Push to `main`. GitHub builds the site, opens it in a real browser and runs the checks. If they pass, it goes live a few minutes later. If they fail, the old version stays up and nothing breaks. The steps are in `.github/workflows/site.yml`.

To switch it on in a fresh copy of this repo: **Settings, Pages, Source: GitHub Actions**. That's one time only.

**To undo a change**, open the commit on GitHub and press **Revert**, or run `git revert` on it and push. The previous version goes live the same way.

## How it works

Light is what makes a room feel real, and it's the slow part. So it was worked out once, slowly, in Blender: sunlight bouncing off the floor onto the ceiling, the sky through the windows, every lamp in the evening. The answers are saved. Your phone only looks them up.

- **Big flat things** keep their light in a picture, like a poster stuck on a wall.
- **Small things**, like chairs and leaves, keep it in their corners.
- **The morning sun** is drawn live, so the edge of a shadow stays sharp up close.
- **Shine** comes from a picture of the room you're standing in.

It's sharp all the time, even while you drag. When nothing moves, nothing is drawn, so it doesn't eat the battery.

The surfaces are scans of real plaster, marble, teak and cloth, at their true size. Most of the loose furniture is scanned too. They're free to use, from Poly Haven and ambientCG. [THIRD-PARTY.md](THIRD-PARTY.md) says who made what.

Your first room comes first, then the evening, then the floors upstairs while you look around.

## What the checks protect

`npm run check` opens the finished site and fails with one plain sentence if:

- a file is missing or far too heavy, or too much has to load before you can walk
- the house doesn't start, or anything throws an error
- the page scrolls sideways, buttons sit on each other or fall off the screen, or text gets too small, at phone, tablet and laptop sizes
- the keys, dragging or clicking the floor stop working
- you can walk through an outside wall
- a place opens in the wrong room, or looks black or washed out, morning or evening
- the film doesn't play to the end
- the picture loses sharpness while you drag
- sounds don't load, or play when they're off
- somebody without 3D graphics sees an empty page
- an email address or phone number slips into the files

## How agents should read this

Start with [AGENTS.md](AGENTS.md). It's under a page: the commands, what never to do, and what "done" means. Everything in `apps/web/src/home/` is made by tools. Don't read it, it's megabytes of packed numbers.

## How people should treat this

It's a real family's home. Please be kind with it.

- Have a look around, borrow ideas, learn from the code.
- Don't add the address, the drawings, phone numbers or anything about who lives here. Not in the code, not in issues, not in pictures.
- **Don't build from it.** Sizes were read off drawings and rounded.
- The ground floor follows the interior drawings of 26 December 2026. [What came from them](docs/interiors.md), and what is still a stand-in. The furniture and colours upstairs are ideas until somebody picks the real ones.

## Things to keep in mind

- **This repo is public.** Everything pushed here can be seen by anyone, forever, even after you delete it.
- **Look at it on a phone before you call it done.** Most of the family will open it there.
- **Change the shape, and the light must be worked out again.** Otherwise it lands on the wrong corners. That takes over an hour.
- **Range Rover and Kia Carens** are names that belong to their makers. The cars were modelled for this page, and neither company has anything to do with it.
- **Fonts come from Google.** If they don't load, the page falls back to a system font and still works.

## Once a month

Ten minutes keeps it healthy:

1. Open the live page on a phone. Walk from the courtyard to the terrace, then press Morning.
2. Look at the **Actions** tab. The last run should be green.
3. Run `npm outdated`. Update three.js only when you have time to look at every place afterwards.
4. If the real house moved on, update the paint, the furniture or the words.
5. Run `npm run shots` and `npm run clips` so the pictures here match the page.

## What's still not perfect

- The first floor is drawn like the second. They're meant to be nearly the same, but it isn't exact.
- The saved film and moving pictures in `docs` are older than the ground floor. Run `npm run clips` to make them again.
- The front door and the gate don't swing open. Use Places to get to the sit-out.
- The washroom behind the patchwork screen is shut away, because the screen's sliding door is drawn closed.
- There are two lights, morning and evening. The hours between are a blend of the two.
- Look very closely and you'll find soft patches where a wall meets a column.
