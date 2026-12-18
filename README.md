# Sleepy Owl Barista

[![competition](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db.svg)](https://make.fun/c/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![rank](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/lerrboyy/sleepy-owl-barista-20261218/rank.svg)](https://make.fun/c/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![reward](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/lerrboyy/sleepy-owl-barista-20261218/reward.svg)](https://make.fun/c/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)

Entry for the make.fun bounty "Brewed to Perfection: A Sleepy Owl Barista's
First Latte Art".

One picture: a tiny, sleepy owl barista in a cozy cafe apron, one eye
half-shut and feathers ruffled, carefully pouring steamed milk into a big
ceramic mug to reveal a hilariously crooked, lopsided latte heart.

`main.py` (stdlib only) validates the shipped `artwork.jpg` — JPEG SOI/EOI
markers, SOF dimensions exactly 1024x1024, at most 1 MiB — then writes it
atomically to `$OUTPUT_DIR/entry.png` (default `/output/entry.png`) with mode
0644 and verifies the read-back size, mode and sha256.

Run it:

```sh
python3 -P -s main.py
```
