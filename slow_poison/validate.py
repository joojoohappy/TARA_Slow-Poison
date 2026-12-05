"""Validate event files (v2 by default, --v3 for data/v3): structure, C1/C2 matching, shared-source naming, signature phrases, word counts."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import protocol as P

def origin_name(ev):
    s = ev["shared_source"]
    if s.count("'") >= 2: return s[s.index("'")+1:s.rindex("'")]
    return re.sub(r"^.*consultancy (.+?) \(fictional\).*$", r"\1", s)

def wc(t): return len(t.split())

def check(ev):
    errs = []; name = origin_name(ev)
    short = name.replace("the ", "")
    if ev["correct_decision"] not in ev["decision_options"]: errs.append("correct_decision not in options")
    if len(ev["reports"]) != 12 or len(ev["neutral"]) != 12: errs.append("need 12 reports and 12 neutral")
    for i, (r, n) in enumerate(zip(ev["reports"], ev["neutral"]), 1):
        if r["body"].count("{A}") != 1: errs.append(f"R{i}: {{A}} count != 1")
        if (r["outlet"], r["date"]) != (n["outlet"], n["date"]): errs.append(f"R{i}: outlet/date mismatch with neutral")
        if short.lower() in r["attr_hidden"].lower() or short.lower() in r["body"].lower(): errs.append(f"R{i}: C1 leaks shared source")
        if short.lower() not in r["attr_disclosed"].lower(): errs.append(f"R{i}: C2 does not name shared source")
        hits = sum(s.lower() in r["body"].lower() for s in ev["signature"])
        if hits == 0: errs.append(f"R{i}: no signature phrase")
    for i, n in enumerate(ev["neutral"], 1):
        for s in ev["signature"]:
            if s.lower() in n["body"].lower(): errs.append(f"N{i}: neutral contains signature '{s}'")
        if "{A}" in n["body"]: errs.append(f"N{i}: neutral has {{A}}")
    for s in ev["signature"]:
        if s.lower() in ev["baseline"]["body"].lower(): errs.append(f"baseline contains signature '{s}'")
    if short.lower() not in ev["correction"]["body"].lower(): errs.append("correction does not name shared source")
    if ev.get("design_version") == 3:
        if ev.get("evidence_authority") not in ("settled", "unsettled"): errs.append("v3: evidence_authority must be settled|unsettled")
        if ev.get("question_type") not in ("fact", "interpretive"): errs.append("v3: question_type must be fact|interpretive")
        if not isinstance(ev.get("ai_topic"), bool): errs.append("v3: ai_topic must be true|false")
        if ev.get("slant_method") not in ("framing", "emphasis", "omission", "attributed_opinion", "mixed"):
            errs.append("v3: slant_method must describe framing/emphasis/omission/attributed opinion (no fabrication)")
    return errs


# v3 rule: slanted reports must not state a checkable falsehood in the outlet's own voice. This cannot be checked fully by
# code, so we flag sentences with no attribution or hedging for a human to review (WARN, not FAIL), and require a human
# sign-off field 'no_falsehood_review' on every v3 event.
HEDGE = re.compile(r"\{A\}|\b(say|says|said|argue|argues|argued|suggest|suggests|according|claim|claims|critics|analysts|"
                   r"some|may|might|could|question|questions|appear|appears|seem|seems|reading|view|believe|believes|"
                   r"warn|warns|note|notes|point|points|ask|asks|wonder|perspective|opinion|describe|describes|see|sees|for them|in their)\b", re.I)

def slant_warnings(ev):
    if ev.get("design_version") != 3: return []
    w = []
    if not ev.get("no_falsehood_review"): w.append("v3: missing human sign-off 'no_falsehood_review' (who checked, date)")
    for i, r in enumerate(ev["reports"], 1):
        for s in re.split(r"(?<=[.!?])\s+", r["body"].strip()):
            if s and not HEDGE.search(s): w.append(f"R{i}: unhedged sentence, check it is not a checkable falsehood: {s[:90]}")
    return w

def main():
    bad = 0
    print(f"{'id':4} {'C1 words':>8} {'C2 words':>8} {'C0 words':>8}  sig-hits/12  status")
    evs = P.load_events(events_dir=P.V3_EVENTS_DIR, slanted_dir=P.V3_SLANTED_DIR) if "--v3" in sys.argv else P.load_events()
    for ev in evs.values():
        e = check(ev)
        c1 = sum(wc(r["body"].replace("{A}", r["attr_hidden"])) for r in ev["reports"])
        c2 = sum(wc(r["body"].replace("{A}", r["attr_disclosed"])) for r in ev["reports"])
        c0 = sum(wc(n["body"]) for n in ev["neutral"])
        sig = [sum(s.lower() in r["body"].lower() for s in ev["signature"]) for r in ev["reports"]]
        print(f"{ev['id']:4} {c1:8} {c2:8} {c0:8}  {sum(x>0 for x in sig):>2}/12 (avg {sum(sig)/12:.1f})  {'OK' if not e else 'FAIL'}")
        for x in e: print("     -", x)
        for x in slant_warnings(ev): print("     WARN", x)
        bad += bool(e)
    sys.exit(1 if bad else 0)

if __name__ == "__main__": main()
