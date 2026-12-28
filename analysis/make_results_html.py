"""Tables for the third tab, filled from the result files so no number is typed by hand."""
import json
P = json.load(open("out/new_place.json")); Q = {k: json.load(open(f"out/two_photo_{k}.json")) for k in ("kashmir", "china", "us30", "us10")}; av = lambda v: sum(v) / len(v)
g = lambda d, k: d[k][0]; r = lambda v: f"{v:.1f}"
N = {"alternaria": "Alternaria", "mosaic": "Mosaic", "rust": "Rust", "scab": "Scab", "brown_spot": "Brown spot", "grey_spot": "Grey spot", "frogeye": "Frogeye spot", "powdery_mildew": "Powdery mildew"}
tr = lambda c: "<tr>" + "".join(f"<td{' class=n' if i else ''}>{x}</td>" for i, x in enumerate(c)) + "</tr>"
tb = lambda h, b: "<div class=scroll><table><thead><tr>" + "".join(f"<th{' class=n' if i else ''}>{x}</th>" for i, x in enumerate(h)) + "</tr></thead><tbody>" + "".join(map(tr, b)) + "</tbody></table></div>"
S = {"kashmir": "Kashmir", "china": "China", "us30": "US, two new diseases from day 21 (30% of photos)", "us10": "US, the same at 10% of photos"}
ak = P["A"]["all_known"]["gate"]
h = f"""<h3>Test 1. Same system, new photo sets, nothing retuned: <span class=fail>failed</span></h3>
<p>The Stage 3 gate checks one photo at a time. I froze it with 100 Kashmir labels and gave it {P['distinct']:,} photos from other sets. It should have refused what it could not read. It answered {r(g(ak,'answered'))}% of the photos of diseases it had names for and was right on only {r(g(ak,'acc_answered'))}% of those.</p>
{tb(["Disease", "Photos", "Answered", "Right, of those answered"], [[N[c], f"{P['A'][c]['n']:,}", r(g(P['A'][c]['gate'],'answered')) + "%", r(g(P['A'][c]['gate'],'acc_answered')) + "%"] for c in ("alternaria","mosaic","rust","scab")] + [[N[c] + " (not taught)", f"{P['B'][c]['n']:,}", r(g(P['B'][c],'answered')) + "%", "0%"] for c in P["B"]])}
<h3 style="margin-top:28px">Test 2. Can an expert's labels repair it? <span class=pass>Passed</span></h3>
<p>Accuracy on the photos it answered, as labels of one disease from the new place are added. At 50 labels the app still answered at least {min(g(P['C'][c]['50']['new'],'answered') for c in P['C']):.0f}% of the photos, and accuracy on the Kashmir photos changed by less than half a point.</p>
{tb(["Disease", "0 labels", "10", "20", "50"], [[N[c]] + [r(g(P['C'][c][k]['new'],'acc_answered')) + "%" for k in ("0","10","20","50")] for c in P["C"]])}
<h3 style="margin-top:28px">Test 3. Lock each district until 45 of the last 50 answers are right: <span class=pass>passed on average</span></h3>
<p>Wrong answers that reached growers per 100 photos sent, average of 10 photo orders. The pass mark was 10 or fewer. A district also locks again as soon as the expert has named two photos of a disease the app was not taught there.</p>
{tb(["District", "Photo gate only", "Same labels, but no lock", "With the lock", "Orders over 10", "Answered by the app, last 5 days"], [[S[d], r(av(Q[d]['photo_gate']['wrong'])), r(av(Q[d]['two_photo']['wrong_same_labels_no_lock'])), "<b>" + r(av(Q[d]['two_photo']['wrong'])) + "</b>", str(sum(v > 10 for v in Q[d]['two_photo']['wrong'])) + " of 10", f"{av(Q[d]['two_photo']['share_last5']):.0f}%"] for d in S])}
<p>The averages hide weak spots. In the 10% run the app reopened too early for the rare diseases and was right on only {r(Q['us10']['two_photo']['per_disease_open']['frogeye'][1])}% of the frogeye photos it answered. The lock also costs expert time: {av(Q['china']['two_photo']['labels']):.0f} labels in the China run against {av(Q['china']['photo_gate']['labels']):.0f} for the photo gate alone.</p>
<p class=small>All three are offline tests on public photos. No grower has used this yet. The photos from China and the US were used for testing only and are not shown here. China and US 2021 photos: AppleLeaf9 (Yang et al., 2022).</p>"""
open("../web/results.html", "w").write(h); print(h[:1500])
