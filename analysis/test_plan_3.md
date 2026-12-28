# Third test plan: the two-photo rule, on fresh photo orders

Written after an independent review of the second simulation and before the runs below. The reviewer had tried a similar rule on four of the old US orders and saw fewer errors, so this is a confirmation on new orders, not a first look.

## Added rule
My Stage 3 proposal promised that two re-checked photos of an unlisted disease pause the app. The second simulation did not include it. Now it does: while a district is open, if the expert has named two photos (refused or re-checked) of a disease that had fewer than 5 local labels when the district opened, the district locks at the end of that day. It opens again by the same 45-of-50 rule. Nothing else changes.

## Runs
- 10 new random orders (seeds 20-29) of the same photos. They are not 10 independent districts.
- Kashmir, China, and the US set with the two new diseases at 30% of photos and, as a harder case, at 10%.
- US photos of 256 x 256 pixels are left out, because their size suggests laboratory photos.
- Compared: photo gate only, the lock without the two-photo rule, the lock with it, and the last one's labels without locking.

## Pass marks
1. Wrong answers <= 10 per 100 photos over the whole run.
2. The app answers at least half of the photos in the last five days.
3. US runs only: wrong answers <= 10 per 100 from day 21 on.
Averages decide, and the number of orders that miss each mark is reported. Accuracy per disease while open is reported too.

## Also reported
Test 2 (50 new labels) repeated with stricter grouping of near-duplicates (similarity 0.90 and 0.88 instead of 0.93).
