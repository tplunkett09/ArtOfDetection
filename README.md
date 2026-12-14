# The Art of Detection

A walk-around detective game for your phone. Your home is the crime scene: point the camera at everyday objects (cups, clocks, books, couches) and clues pop up on them. Tap a clue to bag it as evidence, review your notebook, then accuse a suspect.

**Case 001: The Midnight Pocket Watch**

## Playing

Open the GitHub Pages site on your phone and allow camera access. The camera only works over HTTPS. The object detector (TensorFlow.js COCO-SSD) downloads on first load, so you need internet. Nothing is uploaded, and progress is saved on the device.

No camera? Use **practice mode** from the start screen.

## Writing a new case

Everything about the case lives in the `CASE` block at the top of the script in `index.html`: leads, clue text, the objects each clue attaches to (COCO class names, with backups), hints, suspects and the solution.
