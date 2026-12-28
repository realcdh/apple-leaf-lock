"""Tables for the third tab, filled from the result files so no number is typed by hand."""
import json
P, D, A = (json.load(open(f"out/{f}.json")) for f in ("new_place", "district", "ablation_same_labels"))
g = lambda d, k: d[k][0]; r = lambda v: f"{v:.1f}"
N = {"alternaria": "Alternaria", "mosaic": "Mosaic", "rust": "Rust", "scab": "Scab", "brown_spot": "Brown spot", "grey_spot": "Grey spot", "frogeye": "Frogeye spot", "powdery_mildew": "Powdery mildew"}
tr = lambda c: "<tr>" + "".join(f"<td{' class=n' if i else ''}>{x}</td>" for i, x in enumerate(c)) + "</tr>"
tb = lambda h, b: "<div class=scroll><table><thead><tr>" + "".join(f"<th{' class=n' if i else ''}>{x}</th>" for i, x in enumerate(h)) + "</tr></thead><tbody>" + "".join(map(tr, b)) + "</tbody></table></div>"
S = {"kashmir": "Kashmir", "china": "China (four stations)", "us2021": "US 2021, new diseases from day 21"}
ak = P["A"]["all_known"]["gate"]
h = f"""<h3>Test 1. Same system, other orchards, nothing retuned: <span class=fail>failed</span></h3>
<p>The Stage 3 gate checks one photo at a time. I froze it with 100 Kashmir labels and gave it {P['distinct']:,} apple photos from other places. It should have refused what it could not read. It answered {r(g(ak,'answered'))}% of the photos of diseases it had names for and was right on only {r(g(ak,'acc_answered'))}% of those.</p>
{tb(["Disease", "Photos", "Answered", "Right, of those answered"], [[N[c], f"{P['A'][c]['n']:,}", r(g(P['A'][c]['gate'],'answered')) + "%", r(g(P['A'][c]['gate'],'acc_answered')) + "%"] for c in ("alternaria","mosaic","rust","scab")] + [[N[c] + " (no such name in the app)", f"{P['B'][c]['n']:,}", r(g(P['B'][c],'answered')) + "%", "0%"] for c in P["B"]])}
<h3 style="margin-top:28px">Test 2. Can an expert's labels repair it? <span class=pass>Passed</span></h3>
<p>Accuracy on the photos it answered, as labels of one disease from the new place are added. At 50 labels the app still answered at least {min(g(P['C'][c]['50']['new'],'answered') for c in P['C']):.0f}% of the photos, and accuracy on the Kashmir photos did not fall.</p>
{tb(["Disease", "0 labels", "10", "20", "50"], [[N[c]] + [r(g(P['C'][c][k]['new'],'acc_answered')) + "%" for k in ("0","10","20","50")] for c in P["C"]])}
<h3 style="margin-top:28px">Test 3. Lock each district until 45 of the last 50 answers are right: <span class=pass>passed on average</span></h3>
<p>Wrong answers that reached growers per 100 photos sent, average of 10 random photo orders. The pass mark was 10 or fewer.</p>
{tb(["District", "Photo gate only", "Same labels as the lock, but no lock", "With the lock", "Worst of 10 orders", "Answered by the app"], [[S[d], r(g(D[d]['photo_gate'],'wrong_per100')), r(A[d]['wrong_without_lock']), "<b>" + r(g(D[d]['district'],'wrong_per100')) + "</b>", r(D[d]['district']['wrong_per100'][2]), f"{D[d]['district']['app_share']:.0f}%"] for d in S])}
<p>In China and the US set the worst order went slightly over 10. When two unlabelled diseases appeared in the US run, the lock closed again after {min(D['us2021']['district']['relock_after_new'])} to {max(D['us2021']['district']['relock_after_new'])} days. The lock also costs expert time: {D['china']['district']['expert_labels']:.0f} labels in the China run against {D['china']['photo_gate']['expert_labels']:.0f} for the photo gate alone.</p>
<p class=small>All three are offline tests on public photos. No grower has used this yet. The photos from China and the US were used for testing only and are not shown here. China and US 2021 photos: AppleLeaf9 (Yang et al., 2022).</p>"""
open("../web/results.html", "w").write(h); print(h[:1500])
