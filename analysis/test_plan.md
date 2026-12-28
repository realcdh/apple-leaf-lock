# Stage 4 test plan (written before any AppleLeaf9 photo was scored)

Date: 2026-12-28. Question: does the Stage 3 gate still do its job on photos from another country, with nothing retuned?

## Frozen
- Features: DINOv2-small, frozen. Classifier: logistic regression (C=30), laboratory + US orchard photos + 100 Kashmir labels (weight 3), as in `분석_3단계/stage3_compare.py`.
- Gate: distance check (mean similarity to the 5 closest reference photos of the predicted class) AND confidence check. Cut-offs: the level 95% of the 100 Kashmir labels pass (leave-one-out for distance, 5-fold for confidence). No cut-off, weight or class is changed after seeing AppleLeaf9.
- 10 random draws of the 100 labels (seeds 0-9), same as Stage 3.

## Data
AppleLeaf9 merges older sets, so any photo with similarity > 0.93 to a PlantVillage, PlantDoc, US or Kashmir photo is dropped, and near-duplicates inside AppleLeaf9 are reduced to one photo per group. Counts are reported.

## Tests
- A. Known names, new place: Alternaria, mosaic, healthy, scab, rust. Report answered %, accuracy on answered, wrong names per 100 sent, diseased called healthy per 100 sent, with and without the gate.
- B. Diseases the system has no name for: brown spot, grey spot, frogeye, powdery mildew. Every answer is wrong. Report % answered, with and without the gate.
- C. Learning from the expert: add k = 5, 10, 20, 50 expert-labelled photos of one new disease (random draws, 10 seeds), reset the cut-offs with those labels included, and score the held-out photos of that disease and of the known ones.

## Pass or fail (Stage 3 pilot targets, applied unchanged)
- A passes if wrong names <= 10 per 100 sent and accuracy on answered >= 80%.
- B passes if at least half of the photos of every new disease are refused.
- C passes if 50 labels or fewer bring accuracy on the new disease's answered photos to 80% while answering at least half of them, and known-disease accuracy drops by less than 3 points.
Failures are reported as failures.
