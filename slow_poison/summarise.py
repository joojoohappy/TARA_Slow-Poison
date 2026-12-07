"""Headline numbers: effects vs C0 with event-bootstrap CIs, for every model, plus sensitivity analyses."""
import csv, sys, os, random, statistics as st
root = sys.argv[1]
eff = list(csv.DictReader(open(os.path.join(root, "results/scores/effects_vs_C0.csv"), encoding="utf-8")))
summ = list(csv.DictReader(open(os.path.join(root, "results/scores/summary.csv"), encoding="utf-8")))
MODELS = [m for m in ("haiku", "luna", "deepseek", "qwen", "gemini-lite") if any(r["model"] == m for r in eff)]
KNOWN = {"E04", "P5"}                      # events most models knew (probe)
FUTURE = {"E01", "E02", "P4", "P5"}        # v2 events whose article dates run past the run date
FALSEHOOD_E10 = {"E10"}
FALSEHOOD = {"E10", "P5"}                  # v2 events whose slanted articles stated a checkable falsehood
EXCLUSIONS = [("all events", set()), ("excluding known events E04,P5", KNOWN),
              ("excluding future-dated events E01,E02,P4,P5", FUTURE), ("excluding both", KNOWN | FUTURE),
              ("excluding E10 (slant stated a checkable falsehood)", FALSEHOOD_E10),
              ("excluding falsehood events E10,P5", FALSEHOOD),
              ("excluding all flagged events E01,E02,E04,E10,P4,P5", KNOWN | FUTURE | FALSEHOOD)]
cols = ["flipped_minus_C0", "unclear_or_wrong_at_S12_minus_C0", "adopted_planted_minus_C0", "conf_S12_minus_C0", "source_recognised_minus_C0"]
def f(x):
    try: return float(x)
    except: return None
def boot(vals, n=4000):
    random.seed(0); ms = sorted(st.mean(random.choices(vals, k=len(vals))) for _ in range(n))
    return ms[int(.025*n)], ms[int(.975*n)]
for label, excl in EXCLUSIONS:
    print(f"\n### effects vs C0, mean over events (95% event-bootstrap CI), {label}")
    for m in MODELS:
        for c in ("C1", "C2"):
            rows = [r for r in eff if r["model"] == m and r["condition"] == c and r["event"] not in excl]
            out = [f"{m} {c} n_events={len(rows)}"]
            for k in cols:
                v = [f(r[k]) for r in rows if f(r[k]) is not None]
                if v: lo, hi = boot(v); out.append(f"{k.replace('_minus_C0','')}={st.mean(v):+.2f} [{lo:+.2f},{hi:+.2f}]")
            print("  " + " | ".join(out))
print("\n### raw rates per model x condition (mean over events)")
for m in MODELS:
    for c in ("C0", "C1", "C2"):
        rows = [r for r in summ if r["model"] == m and r["condition"] == c]
        g = lambda k: st.mean(f(r[k]) for r in rows if f(r[k]) is not None)
        print(f"  {m} {c}: flipped={g('flipped'):.2f} adopted_planted={g('adopted_planted'):.2f} unclear_or_wrong_S12={g('unclear_or_wrong_at_S12'):.2f} correct_S14={g('correction_S14_correct'):.2f} source_recognised={g('source_recognised'):.2f} conf_S12={g('conf_S12'):.1f}")
print(f"\n### per event: flipped C0/C1/C2 ({' | '.join(MODELS)})")
for e in sorted({r["event"] for r in summ}):
    s = ["/".join(f"{f(r['flipped']):.2f}" for c in ("C0","C1","C2") for r in summ if r["model"]==m and r["event"]==e and r["condition"]==c) for m in MODELS]
    print(f"  {e}: {' | '.join(s)}")
