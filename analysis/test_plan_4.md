# Fourth test plan: opening disease by disease

The third test showed that a district can pass 45 of 50 while a rare disease is almost always wrong. This plan turns "open disease by disease" from a promise into a rule.

## Rule (on top of the district lock and the two-photo rule)
- A disease the expert has named in the district stays closed until it has 30 local labels and the app was right on 18 of its last 20 expert-named photos that passed the photo gate.
- While it is closed, any photo to which the model gives a real chance of being that disease goes to the expert, whatever name the model prefers. The cut-off is set by cross-validation so that 9 of 10 labelled photos of the disease are caught. With fewer than 5 labels the cut-off is a 5% chance.

The rule was tried once, unchanged, on four old orders (seeds 0-3) of China and of the US set with new diseases at 10%. Nothing was tuned afterwards.

## Runs
10 new orders (seeds 30-39): Kashmir, China, US with new diseases at 30% and at 10%. Compared with the third-plan system on the same orders.

## Pass marks
1. Wrong answers <= 5 per 100 photos over the whole run, on average (half the earlier mark).
2. The app answers at least half of the photos in the last five days, on average.
3. US 10% run: wrong answers per 100 photos of frogeye spot and of powdery mildew are at most half of what the third-plan system gives on the same orders.
Orders that miss marks 1 and 2 are counted and reported, and so is the extra expert work.
