# The Art of Detection

A walk-around detective game for your phone. Your phone becomes a **detective's lens**: scan your room, and your real things transform into the crime scene. Your TV becomes a shattered window, a cup becomes a mug with a lipstick mark, a plant becomes Grandpa's empty watch stand, and your couch hides a game controller.

**Case 001: The Midnight Pocket Watch**

## How it works

1. **Scan.** Sweep the camera around the room. The lens only uses objects it recognizes reliably (TV, laptop, cup, bottle, plant, clock, couch, chair, bed…) and confirms each one over several frames.
2. **Cast.** Each prop is assigned to one of your real items, and the corkboard shows your photo next to what it becomes.
3. **Investigate.** Point the lens at your items to see the props laid over them, tracking as you move and matched to the room's lighting. Tap them to examine, then do the real actions: match a red color, turn off the lights to read invisible ink, dig in a couch cushion.

## Playing

Open the GitHub Pages site on your phone and allow camera access (HTTPS only). The lens model (TensorFlow.js COCO-SSD) downloads on first load. Nothing is uploaded. Progress and photos stay on the device. No camera? Use **practice mode**.

## Making new cases and props

- The case lives in the `CASE` block at the top of the script in `index.html`: props, steps, clues, suspects and the solution.
- Prop art is in `props/*.webp`. The Python scripts that render it are in `props/src/` (`python3 window.py out.png`, needs numpy, opencv-python, pillow and cairocffi).
