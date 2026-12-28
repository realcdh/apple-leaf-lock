"""Is it the lock or the extra labels? Same labels and same models as the district rule, but nothing is locked: count the wrong answers growers would have received.
Post hoc: added after seeing the simulation, because the district rule also uses more expert labels. Usage: python3 ablation_same_labels.py"""
import json, numpy as np, inspect, simulate_district as D
from multiprocessing import Pool
src_ = inspect.getsource(D.run).replace("days.append([ans.sum(), (ans & ~ok).sum(),", "days.append([g.sum(), (g & ~ok).sum(), (ans & ~ok).sum(),").replace("def run(a)", "def run2(a)")
exec(compile(src_, "run2", "exec"), D.__dict__)
def go(a): return D.run2(a)
if __name__ == "__main__":
    jobs = [(a, "district", s) for a in ("kashmir", "china", "us2021") for s in range(10)]
    with Pool(8) as P: r = P.map(go, jobs, chunksize=1)
    out = {}
    for (a, _, s), v in zip(jobs, r): out.setdefault(a, []).append([100 * v[:, 1].sum() / (50 * len(v)), 100 * v[:, 2].sum() / (50 * len(v)), 100 * v[:, 0].sum() / (50 * len(v))])
    out = {a: dict(zip(("wrong_without_lock", "wrong_with_lock", "answered_without_lock"), np.mean(v, 0).tolist())) for a, v in out.items()}
    print(out); json.dump(out, open("out/ablation_same_labels.json", "w"), indent=1)
