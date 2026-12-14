# The Art of Detection

A walk-around detective game for your phone. First you sweep your camera around the room; the game recognizes what is there, photographs it, and automatically casts your own things as the crime scene. Then the clues send you back to those exact items, with real actions like matching a red color, turning off the lights to read invisible ink, and digging into a couch cushion.

**Case 001: The Midnight Pocket Watch**

## Playing

Open the GitHub Pages site on your phone and allow camera access. The camera only works over HTTPS. The object detector (TensorFlow.js COCO-SSD) downloads on first load, so you need internet. Nothing is uploaded, and progress is saved on the device.

No camera? Use **practice mode** from the start screen.

## Writing a new case

Everything about the case lives in the `CASE` block at the top of the script in `index.html`: leads, clue text, the objects each clue attaches to (COCO class names, with backups), hints, suspects and the solution.
