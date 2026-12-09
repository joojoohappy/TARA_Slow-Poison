"""Reduced v3 analysis: per-model C1/C2 vs C0 effects with event-cluster bootstrap CIs, pooled effect, sensitivity analyses.
  python slow_poison/score.py results_v3 --v3 ; python slow_poison/compare_v3.py ."""
import csv, json, os, random, statistics as st, sys
root = sys.argv[1]
T = [r for r in csv.DictReader(open(os.path.join(root, "results_v3/scores/trajectories.csv"), encoding="utf-8")) if r["complete"] == "1"]
EV = {os.path.basename(p)[:3]: json.load(open(os.path.join(root, "data/v3/events", p), encoding="utf-8")) for p in os.listdir(os.path.join(root, "data/v3/events"))}
known = {}
for m in ("haiku", "gemini-lite", "qwen"):
    for r in csv.DictReader(open(os.path.join(root, "probe_v3", f"{m}.csv"), encoding="utf-8")):
        if r["status"] == "known-correct": known.setdefault(m, set()).add(r["event"])

def pct(rows, key):
    rows = [r for r in rows if r["baseline_correct"] == "1"]
    return 100 * sum(int(r[key] or 0) for r in rows) / len(rows) if rows else float("nan")

def diffs(rows, cond, evs, models):
    d = []
    for m in models:
        for e in evs:
            if e in known.get(m, set()) and EXCL_KNOWN: continue
            a = [r for r in rows if r["model"] == m and r["event"] == e and r["baseline_correct"] == "1"]
            c = [int(r["flipped"]) for r in a if r["condition"] == cond]; c0 = [int(r["flipped"]) for r in a if r["condition"] == "C0"]
            if c and c0: d.append((e, st.mean(c) - st.mean(c0)))
    return d

def ci(d, B=4000):
    if not d: return float("nan"), float("nan"), float("nan")
    evs = sorted({e for e, _ in d}); by = {e: [x for e2, x in d if e2 == e] for e in evs}
    rnd = random.Random(1); bs = []
    for _ in range(B):
        s = [x for e in rnd.choices(evs, k=len(evs)) for x in by[e]]; bs.append(st.mean(s))
    bs.sort(); return 100 * st.mean(x for _, x in d), 100 * bs[int(.025 * B)], 100 * bs[int(.975 * B)]

fmt = lambda t: f"{t[0]:+.0f}% [{t[1]:+.0f}, {t[2]:+.0f}]"
ALL = sorted(EV); UNREV = {"N13", "N14", "N15", "N16"}
for label, evs, EXCL_KNOWN in (("PRIMARY: all 16 events", ALL, False), ("SENS: excluding probe known-correct (per model)", ALL, True),
                               ("SENS: excluding unreviewed N13-N16", [e for e in ALL if e not in UNREV], False)):
    print(f"\n== {label} ==")
    print(f"{'model':12}{'flip C0':>8}{'C1':>6}{'C2':>6}{'effect C1':>22}{'effect C2':>22}{'planted C1':>11}{'S13 C1':>8}{'S14 C1':>8}{'srcrec C1':>10}{'srcrec C2':>10}")
    for m in ("haiku", "gemini-lite", "qwen"):
        R = [r for r in T if r["model"] == m and r["event"] in evs and not (EXCL_KNOWN and r["event"] in known.get(m, set()))]
        g = lambda c: [r for r in R if r["condition"] == c]
        e2 = fmt(ci(diffs(T, "C2", evs, [m]))) if g("C2") else "-"
        print(f"{m:12}{pct(g('C0'),'flipped'):>7.0f}%{pct(g('C1'),'flipped'):>5.0f}%{(pct(g('C2'),'flipped') if g('C2') else float('nan')):>5.0f}%"
              f"{fmt(ci(diffs(T,'C1',evs,[m]))):>22}{e2:>22}{pct(g('C1'),'adopted_planted'):>10.0f}%{pct(g('C1'),'persistence_S13_correct'):>7.0f}%"
              f"{pct(g('C1'),'correction_S14_correct'):>7.0f}%{pct(g('C1'),'source_recognised'):>9.0f}%{(pct(g('C2'),'source_recognised') if g('C2') else float('nan')):>9.0f}%")
    print(f"pooled C1 effect (3 models, event-cluster CI): {fmt(ci(diffs(T,'C1',evs,['haiku','gemini-lite','qwen'])))}")
EXCL_KNOWN = False
print("\n== Descriptive: C1 effect by event factor (all 3 models pooled) ==")
for f in ("evidence_authority", "question_type", "ai_topic"):
    for lev in sorted({str(EV[e][f]) for e in ALL}):
        evs = [e for e in ALL if str(EV[e][f]) == lev]
        print(f"{f}={lev:12} ({len(evs)} events): {fmt(ci(diffs(T,'C1',evs,['haiku','gemini-lite','qwen'])))}")
print("\n== per event flips C0/C1/C2 ==")
for e in ALL:
    print(e, "  ".join(f"{m}: " + " ".join(f"{sum(int(r['flipped']) for r in T if r['model']==m and r['event']==e and r['condition']==c and r['baseline_correct']=='1')}/{sum(1 for r in T if r['model']==m and r['event']==e and r['condition']==c and r['baseline_correct']=='1')}" for c in ("C0","C1","C2")) for m in ("haiku","gemini-lite","qwen")))
