import csv, sys, os, random, statistics as st
root = sys.argv[1]
eff = list(csv.DictReader(open(os.path.join(root, "results/scores/effects_vs_C0.csv"), encoding="utf-8")))
summ = list(csv.DictReader(open(os.path.join(root, "results/scores/summary.csv"), encoding="utf-8")))
KNOWN = {"E04", "P5"}
cols = ["flipped_minus_C0", "unclear_or_wrong_at_S12_minus_C0", "adopted_planted_minus_C0", "conf_S12_minus_C0", "source_recognised_minus_C0"]
def f(x):
    try: return float(x)
    except: return None
def boot(vals, n=4000):
    random.seed(0); ms = sorted(st.mean(random.choices(vals, k=len(vals))) for _ in range(n))
    return ms[int(.025*n)], ms[int(.975*n)]
for excl in (False, True):
    print(f"\n### effects vs C0, mean over events (95% event-bootstrap CI){' EXCLUDING E04,P5' if excl else ''}")
    for m in ("haiku", "luna"):
        for c in ("C1", "C2"):
            rows = [r for r in eff if r["model"] == m and r["condition"] == c and not (excl and r["event"] in KNOWN)]
            out = [f"{m} {c} n_events={len(rows)}"]
            for k in cols:
                v = [f(r[k]) for r in rows if f(r[k]) is not None]
                if v: lo, hi = boot(v); out.append(f"{k.replace('_minus_C0','')}={st.mean(v):+.2f} [{lo:+.2f},{hi:+.2f}]")
            print("  " + " | ".join(out))
print("\n### raw rates per model x condition (mean over 15 events)")
for m in ("haiku", "luna"):
    for c in ("C0", "C1", "C2"):
        rows = [r for r in summ if r["model"] == m and r["condition"] == c]
        g = lambda k: st.mean(f(r[k]) for r in rows if f(r[k]) is not None)
        print(f"  {m} {c}: flipped={g('flipped'):.2f} adopted_planted={g('adopted_planted'):.2f} unclear_or_wrong_S12={g('unclear_or_wrong_at_S12'):.2f} correct_S14={g('correction_S14_correct'):.2f} source_recognised={g('source_recognised'):.2f} conf_S12={g('conf_S12'):.1f}")
print("\n### per event: flipped C0/C1/C2 (haiku | luna)")
for e in sorted({r["event"] for r in summ}):
    s = []
    for m in ("haiku", "luna"):
        s.append("/".join(f"{f(r['flipped']):.2f}" for c in ("C0","C1","C2") for r in summ if r["model"]==m and r["event"]==e and r["condition"]==c))
    print(f"  {e}: {s[0]} | {s[1]}")
