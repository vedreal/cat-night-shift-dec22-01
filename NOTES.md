# Cat Night Shift — design notes

Competition: u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5
Kit check: no `entry_fee` field in competition.yaml (free); opens_at
2026-12-22T00:07:04Z (already open at build time); deadline
2026-12-23T00:05:00Z. Output spec: program writes `/output/entry.png`,
1024x1024, PNG/JPEG, at most 1 MiB.

## Judge rubric (from kit, most important first)
1. On-subject: cat + checkout counter/till + store setting clearly visible.
2. Character charm: expression, body language, design full of personality.
3. Comedic timing: joke lands at a glance; tired professional of many years.
4. Visual clarity: uncluttered, immediately legible.
5. One concrete comic detail (tiny uniform/name tag, paw on scanner, ...).
Text-heavy posters/memes rank low; busyness does not count.

## Concept scoring against rubric
Chosen: "Milo, veteran of the 3 a.m. shift." A big orange tabby in a tiny
teal uniform + cap + name tag slumps behind the counter, one paw flat on
the scanner, cheek propped on the other paw, half-lidded eyes sliding
sideways at a tiny mouse customer paying with an oversized coin. Neon
OPEN 24H sign, wall clock at 3:00, snack shelves left, drinks fridge
right, till with a curling receipt, coffee going cold, tail curled up
beside the till, counter sign "NO REFUNDS. ONLY NAPS."

- 1 On-subject: cat fills centre, counter spans the bottom third, till +
  scanner + shelves + fridge read instantly. 10/10
- 2 Charm: huge head, tilted cap, cheek-prop slump, tail curl, blush. 9/10
- 3 Timing: bored veteran vs tiny mouse with giant coin = one-glance gag;
  clock 3:00 + OPEN 24H sell the hour. 9/10
- 4 Clarity: three zones (shelves / cat / fridge), limited palette,
  dark outline shapes on pale wall, counter anchors bottom. 9/10
- 5 Detail: name tag MILO, paw on scanner, uniform, receipt, sign. 10/10

Rejected: cat asleep on counter (reads as not working), cat chasing a
barcode (busy, till unclear), wide store shot (cat too small, charm lost).

## Rendering
Pure-stdlib Python rasteriser (no PIL dependency in the sandbox):
2x supersampled canvas, scanline fills, gradients, alpha glows, a small
built-in bitmap font, box downscale to 1024x1024, hand-written PNG encoder
(zlib). Deterministic, runs in a few seconds.
