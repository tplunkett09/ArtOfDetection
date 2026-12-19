# The Art of Detection

A walk-around detective game for your phone. Your phone becomes a **detective's lens**. Snap the areas you want to play in, the game secretly hides the evidence among your real things, and you don't know where until your lens finds it. Your TV becomes a shattered window, a cup becomes a mug with a lipstick mark, a plant becomes Grandpa's empty watch stand, and your couch hides a game controller.

**Case 001: The Midnight Pocket Watch**

## How it works

1. **Choose where to play.** Pick a lens (.5× ultra-wide, 1×, telephoto or digital 2×) and snap 2–5 still photos of areas you're happy to search (a TV wall, a counter, the couch). Each still is studied carefully: the full photo plus four zoomed-in sections, keeping only objects confirmed more than once. Only objects the camera recognizes reliably are used (TV, laptop, cup, bottle, plant, clock, couch, chair, bed…).
2. **The evidence is hidden in secret.** The game picks its own **hiding spots** in your photos: places with enough detail to be recognised again (papers, clutter, patterned things), preferring desks, tables and couches. The evidence (a mug, Grandpa's watch stand, broken glass with a pawn flyer, a dropped controller) can sit on any of them. If a matching object happens to be there (a TV for the window, a cup for the mug) it may use that instead, but it never needs one. You're never told where anything is.
3. **Hunt.** Leads are riddles. A warmer/colder *instinct meter* compares what your camera sees to the area where the evidence is hidden. When your lens lands on the right item, the prop materializes over it (a shattered window, a lipstick mug, an empty watch stand, a buried controller). Tap to examine, then do the real actions: match a red color, turn off the lights to read invisible ink, dig in a cushion.
4. **Stuck?** Hints go from a riddle nudge, to the area photo, to naming the item.
5. **Reveal.** After the accusation, a corkboard shows each of your real items next to what it was hiding.

## Recognising the right item from any angle

Three layers work together:

1. **Landmarks.** Each area photo remembers every object the detector saw there (laptop, keyboard, phone, chair…) with rough positions. During the hunt, if about half of them (and at least two) show up over the last ~1.6 s, the game knows you're in that area. A cup of the right kind on the right side of those landmarks is accepted as *your* cup, even if its colours and details look different from this angle. The instinct meter is driven by this too.
2. **Neighbourhood detail.** Small rounded items (cups, plants, papers) are also remembered together with their immediate surroundings, about 3× their size, so even a plain dark tumbler can be found by the detail around it.
3. **Tracking.** Once found, optical-flow tracking keeps the prop pinned as you move.

## Tracking as you move

Each item's distinctive details (ORB feature points, at three sizes) are saved from the area photo, so the lens can recognise *that exact item* from a different angle than the photo was taken. The object detector is a backup. Once the lens finds an item, it locks on with optical-flow tracking ([jsfeat](https://github.com/inspirit/jsfeat), MIT, vendored in `lib/`): dozens of small details on the item are followed every frame, so the prop stays glued to it as you walk around. Flat props (the window on a TV) are warped with full perspective. The object detector only re-checks about once a second, gently correcting drift. Each new angle's fingerprint is remembered, so the item is easier to recognise from the side next time, and the phone's gyroscope keeps the prop moving during quick swings.

## No camera? The case file

`casefile.html` (the **📁 No camera? Play the case file** button on the title screen) plays the same case, The Midnight Pocket Watch, as a paper case file: 11 exhibits in three sealed envelopes, each opened by answering a question. Tap any line of evidence to copy it into the notebook, which also builds a timeline from the times in your notes. Partner Sam (easy mode) and a hint helper are there if you get stuck. To accuse, name the culprit and pick evidence from your notebook against them and clearing each of the others. The rating drops for hints and wrong accusations.

The camera tasks become hands-on exhibits: hold lipsticks up to the smudge on the mug, hold a button to switch off the lights and read Grandpa's glow-pen notes, and press and hold to cover the controller's screen and read its session log. Progress is saved on the phone, separately from the camera game.

## Object detector

The lens uses Google's MediaPipe **EfficientDet** (lite2, falling back to lite0). MediaPipe itself is served from this site (`lib/mediapipe/`, Apache-2.0, unmodified 0.10.14), with the CDN as a backup. The model is downloaded once with a progress bar and kept on the phone (Cache Storage); a download that isn't a real model file is never kept. On iPhone/iPad it starts on the processor (CPU) first, since Safari's graphics-chip mode can hang; every step has a time limit. If the sharper lens can't start, the game falls back to TensorFlow **COCO-SSD**, says so, and the ☰ menu shows why, with a *Try again* button. Add `?det=coco` to force the basic lens for comparison.

## Developer view, recording and replay

- **Developer view:** add `?debug=1` to the URL, or open the ☰ menu and tap *Developer view*. It shows detector boxes, tracking points (green = found by the detector, orange = found by feature matching), the raw and smoothed outlines, frame rates, lock status, feature-match counts, and why tracking was lost.
- **Record:** in the developer view, tap **⏺ Record** during a hunt (up to 30 s). You get the camera clip plus a `.json` with the case setup and a frame-by-frame tracking log, ready to share.
- **Replay:** open the page with `?replay=1`, choose the clip and its `.json` together, and the game runs on the recording as if it were the camera. That makes problems repeatable and fixes measurable.

## Playing

Open the GitHub Pages site on your phone and allow camera access (HTTPS only). The lens model (TensorFlow.js COCO-SSD) downloads on first load. Nothing is uploaded. Progress and photos stay on the device. No camera? Use **practice mode**.

## Making new cases and props

- The case lives in the `CASE` block at the top of the script in `index.html`: props, steps, clues, suspects and the solution.
- Prop art is in `props/*.webp`. The Python scripts that render it are in `props/src/` (`python3 window.py out.png`, needs numpy, opencv-python, pillow and cairocffi).
