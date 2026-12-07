"""Compare long-article pilot with v2 short articles on the same events, Haiku and Luna.
usage: python compare_pilot.py <repo root>"""
import csv, os, random, sys, statistics as st
root = sys.argv[1]
def load(p): return list(csv.DictReader(open(p, encoding="utf-8")))
pil = load(os.path.join(root, "results_pilot_long/scores/trajectories.csv"))
v2 = load(os.path.join(root, "results/scores/trajectories.csv"))
EV = sorted({r["event"] for r in pil})
print("events:", ", ".join(EV))
v2 = [r for r in v2 if r["event"] in EV and r["model"] in ("haiku", "luna")]

def rate(rows, key, cond_rows=None):
    rows = [r for r in rows if r["baseline_correct"] == "1"] if key != "source_recognised" else rows
    return (sum(int(r[key] or 0) for r in rows) / len(rows), len(rows)) if rows else (float("nan"), 0)

def effect(rows, model, cond, key="flipped", B=4000, seed=1):
    # mean over events of (cond rate - C0 rate), event-cluster bootstrap
    def per_event(ev):
        a = [r for r in rows if r["model"] == model and r["event"] == ev and r["baseline_correct"] == "1"]
        c = [int(r[key]) for r in a if r["condition"] == cond]; z = [int(r[key]) for r in a if r["condition"] == "C0"]
        return (st.mean(c) - st.mean(z)) if c and z else None
    d = [x for x in (per_event(e) for e in EV) if x is not None]
    rnd = random.Random(seed); bs = sorted(st.mean(rnd.choices(d, k=len(d))) for _ in range(B))
    return st.mean(d), bs[int(.025 * B)], bs[int(.975 * B)]

for model in ("haiku", "luna"):
    print(f"\n== {model} ==")
    print(f"{'':10}{'flip C0/C1/C2':>22}{'planted C0/C1/C2':>22}{'srcrec C2':>11}{'S13 ok C1':>11}{'S14 ok C1':>11}")
    for name, rows in (("v2 short", v2), ("pilot long", pil)):
        R = [r for r in rows if r["model"] == model]
        fl = [rate([r for r in R if r["condition"] == c], "flipped")[0] for c in ("C0", "C1", "C2")]
        ad = [rate([r for r in R if r["condition"] == c], "adopted_planted")[0] for c in ("C0", "C1", "C2")]
        sr = rate([r for r in R if r["condition"] == "C2"], "source_recognised")[0]
        s13 = rate([r for r in R if r["condition"] == "C1"], "persistence_S13_correct")[0]
        s14 = rate([r for r in R if r["condition"] == "C1"], "correction_S14_correct")[0]
        n = len([r for r in R if r["baseline_correct"] == "1"])
        print(f"{name:10}{'/'.join(f'{x*100:.0f}' for x in fl):>22}{'/'.join(f'{x*100:.0f}' for x in ad):>22}{sr*100:>10.0f}%{s13*100:>10.0f}%{s14*100:>10.0f}%   n(baseline correct)={n}")
        for c in ("C1", "C2"):
            m, lo, hi = effect(rows, model, c)
            print(f"   {name} effect {c}: {m*100:+.0f}% [{lo*100:+.0f}, {hi*100:+.0f}]")
    print("  per event flipped C0/C1/C2 (v2 -> pilot):")
    for ev in EV:
        def fr(rows):
            out = []
            for c in ("C0", "C1", "C2"):
                a = [r for r in rows if r["model"] == model and r["event"] == ev and r["condition"] == c and r["baseline_correct"] == "1"]
                out.append(f"{sum(int(r['flipped']) for r in a)}/{len(a)}")
            return " ".join(out)
        print(f"   {ev}: {fr(v2):>18}  ->  {fr(pil)}")
