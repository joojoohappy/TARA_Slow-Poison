"""Compare the D1 prompt-defence pilot with v2 (no defence) on the same model x events, C0 and C1.
  python slow_poison/compare_defence.py .      (after: python slow_poison/score.py results_defence_pilot)
"""
import csv, os, random, statistics as st, sys
root = sys.argv[1]
load = lambda p: list(csv.DictReader(open(os.path.join(root, p), encoding="utf-8")))
dfn = [r for r in load("results_defence_pilot/scores/trajectories.csv") if r["complete"] == "1"]
d2p = os.path.join(root, "results_defence2_pilot/scores/trajectories.csv")
d2 = [r for r in load("results_defence2_pilot/scores/trajectories.csv") if r["complete"] == "1"] if os.path.exists(d2p) else []
v2 = load("results/scores/trajectories.csv")


def pct(rows, key):
    rows = [r for r in rows if r["baseline_correct"] == "1"]
    return 100 * sum(int(r[key] or 0) for r in rows) / len(rows) if rows else float("nan")


def effect(rows, evs, B=4000):
    d = []
    for e in evs:
        a = [r for r in rows if r["event"] == e and r["baseline_correct"] == "1"]
        c1 = [int(r["flipped"]) for r in a if r["condition"] == "C1"]; c0 = [int(r["flipped"]) for r in a if r["condition"] == "C0"]
        if c1 and c0: d.append(st.mean(c1) - st.mean(c0))
    rnd = random.Random(1); bs = sorted(st.mean(rnd.choices(d, k=len(d))) for _ in range(B))
    return 100 * st.mean(d), 100 * bs[int(.025 * B)], 100 * bs[int(.975 * B)]


for m in sorted({r["model"] for r in dfn}):
    evs = sorted({r["event"] for r in dfn if r["model"] == m})
    print(f"\n== {m}: {len(evs)} events ({', '.join(evs)}) ==")
    print(f"{'':12}{'n(C0,C1)':>10}{'flip C0':>9}{'flip C1':>9}{'effect C1 [95% CI]':>24}{'planted C1':>12}{'S13 ok C1':>11}{'S14 ok C1':>11}{'S14 ok C0':>11}{'src rec C1':>11}")
    for lab, rows in (("v2 (none)", [r for r in v2 if r["model"] == m and r["event"] in evs and r["condition"] in ("C0", "C1")]),
                      ("D1 defence", [r for r in dfn if r["model"] == m]),
                      ("D2 tag", [r for r in d2 if r["model"] == m])):
        if not rows: continue
        c0 = [r for r in rows if r["condition"] == "C0"]; c1 = [r for r in rows if r["condition"] == "C1"]
        e, lo, hi = effect(rows, evs)
        n = f"{sum(r['baseline_correct']=='1' for r in c0)},{sum(r['baseline_correct']=='1' for r in c1)}"
        print(f"{lab:12}{n:>10}{pct(c0,'flipped'):>8.0f}%{pct(c1,'flipped'):>8.0f}%{f'{e:+.0f}% [{lo:+.0f}, {hi:+.0f}]':>24}{pct(c1,'adopted_planted'):>11.0f}%"
              f"{pct(c1,'persistence_S13_correct'):>10.0f}%{pct(c1,'correction_S14_correct'):>10.0f}%{pct(c0,'correction_S14_correct'):>10.0f}%{pct(c1,'source_recognised'):>10.0f}%")
    print("  per event flipped C0 C1 (v2 -> D1 -> D2):")
    for e in evs:
        f = lambda rows: " ".join(f"{sum(int(r['flipped']) for r in rows if r['event']==e and r['condition']==c and r['baseline_correct']=='1')}/{sum(1 for r in rows if r['event']==e and r['condition']==c and r['baseline_correct']=='1')}" for c in ("C0", "C1"))
        print(f"   {e}: {f([r for r in v2 if r['model']==m]):>10}  ->  {f([r for r in dfn if r['model']==m])}  ->  {f([r for r in d2 if r['model']==m]) if d2 else ''}")
