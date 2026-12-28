# Second test plan: a district check in front of the gate

Written after tests A and B failed and before the simulation below was run.

## Why
The photo gate asks "does this photo look like my references?". Photos of the same diseases from other orchards look similar enough to pass, and the answers are still wrong. No cut-off on a single photo fixed that. So the system also has to earn the right to answer in each district.

## Rule (set from the binomial distribution, not tuned on photos)
- A district starts locked. The model sees each photo and records its answer, but the grower only gets the expert's answer. Each expert label is first used to score the recorded answer, then added to training. Training and cut-offs are redone once a day.
- Unlock: at the end of a day, at least 45 of the last 50 recorded answers that passed the photo gate were right. A model that is right 80% of the time passes one such check with probability 0.048.
- After unlocking, the expert still checks a random 20% of the answers. Lock again if fewer than 40 of the last 50 checked answers (counted since unlocking, minimum 20 checked, same 80% share) were right.
- Photos the photo gate refuses always go to the expert and are added to training.

## Simulation
50 photos a day, 10 random orders. All districts start from the laboratory + US 2020 model with no local labels.
- Kashmir: healthy, Alternaria, mosaic (up to 24 days).
- China (512-pixel part of AppleLeaf9): Alternaria, mosaic, brown spot, grey spot (up to 24 days).
- US 2021: rust and scab for 20 days, then 30% of photos are frogeye and powdery mildew, two diseases never labelled, for 20 more days.
Until a district has 5 labels in each class it has seen, the cut-offs come from the US 2020 photos.

## Reported
Wrong answers that reached growers per 100 photos sent, share of photos the app answered itself, expert labels used, day of unlocking, and for the US run the days until the new diseases trigger a lock. Compared with the photo gate alone (never locked, retrained on refused photos and the same 20% checks) and with no retraining.

## Pass or fail
Passes if, in every district, wrong answers per 100 photos sent stay at 10 or fewer over the whole run and the app ends up answering at least half of the photos in the last five days. Failures are reported as failures.
