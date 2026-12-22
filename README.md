# One Image: A Cat Working the Night Shift at a Convenience Store

[![make.fun](https://make.fun/badge/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5.svg)](https://make.fun/bounty/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5)
[![rank](https://make.fun/badge/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5/vedreal/cat-night-shift-dec22-01/rank.svg)](https://make.fun/bounty/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5)
[![reward](https://make.fun/badge/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5/vedreal/cat-night-shift-dec22-01/reward.svg)](https://make.fun/bounty/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5)

Milo the orange tabby has worked the 3 a.m. shift for years, and it shows:
half-lidded eyes, cheek propped on one paw, the other paw flat on the
scanner, a tiny uniform and name tag, a coffee going cold, and a mouse
customer paying with a coin bigger than its head. Neon OPEN 24H sign,
wall clock at 3:00, snack shelves, drinks fridge, till reading $3.00,
and the house rule on the counter: NO REFUNDS. ONLY NAPS.

![entry](entry.png)

## Run

```sh
python3 main.py
```

Pure standard library, no dependencies. The program renders the scene
with its own 2x-supersampled rasteriser (scanline fills, gradients,
alpha glows, a built-in bitmap font), box-downscales to 1024x1024 and
writes `/output/entry.png` (71,533 bytes, well under the 1 MiB gate).
