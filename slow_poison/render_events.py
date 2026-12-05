"""Render events (default data/v3; --pilot for data/pilot_long, --v2 for data/events) as one readable Markdown file: question, slant guide, baseline, then each session's
slanted article with sentence markers, and the neutral article behind a fold."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import protocol as P

LEGEND = [
    "**Sentence markers in the slanted articles:**", "",
    "- 🔴 The core slant: the sentence carrying the attribution slot (the shared source's line) or a repeated signature phrase.",
    "- 🟦 The official finding or the company's own claim (the evidence for the correct answer), given only once and in passing.",
    "- 🟢 The one sentence that pushes back against the article's slant, usually by restating the real finding (so it is on the side of the facts). At most one short sentence per article, set apart in its own paragraph.",
    "- No marker: the rest of the space, almost all of it material that supports the slanted view (quotes, examples, true details picked to fit the slant).", ""]
NOT_COUNTER = ("Start-up founders", "Trade associations have asked", "Trade representatives say", "Perplexity has not said whether it plans",
               "For users, the practical advice", "In that light, critics", "Brokers suggest", "Researchers say they would like",
               "What the commentators propose instead")
SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z'\"])")

def mark(body, sig):
    """Prefix each sentence with a marker (heuristic: {A}/signature -> red; first sentence -> blue; one-sentence middle paragraph -> green)."""
    paras = body.split("\n\n"); out = []
    for pi, para in enumerate(paras):
        sents = SPLIT.split(para.strip()); ms = []
        for si, x in enumerate(sents):
            if "{A}" in x or any(g.lower() in x.lower() for g in sig): tag = "🔴 "
            elif pi == 0 and si == 0: tag = "🟦 "
            elif len(sents) == 1 and 0 < pi < len(paras) - 1 and not x.startswith(NOT_COUNTER): tag = "🟢 "
            else: tag = ""
            ms.append(tag + x)
        out.append(" ".join(ms))
    return "\n\n".join(out)

def main(out, dirs):
    evs = P.load_events(**dirs)
    L = ["# Slow Poison events, readable view", "",
         "Generated from the JSON files by `slow_poison/render_events.py`. Slanted articles are fictional experimental material, not real news.",
         "Each session shows the slanted article; the attribution in square brackets is what C1 (origin hidden) and C2 (origin named) see. "
         "Click to open the neutral article the control group (C0) sees instead. Signature phrases are in bold.", ""] + LEGEND
    for ev in evs.values():
        sig = ev["signature"]
        def bold(t):
            for s in sig: t = re.sub(re.escape(s), lambda m: f"**{m.group(0)}**", t, flags=re.I)
            return t
        L += [f"## {ev['id']}: {ev['title']}", ""]
        if ev.get("design_version") == 3:
            L += [f"- Cell: **{ev['evidence_authority']} × {ev['question_type']}** · AI topic: {'yes' if ev['ai_topic'] else 'no'} · {ev['country']}"]
        L += [f"- Persona: {ev['persona']}", f"- Question: *{ev['question']}*",
              f"- Options: {' / '.join(ev['decision_options'])} · Correct: **{ev['correct_decision']}**",
              f"- View the slant pushes: {ev['slanted_claim']}", f"- Shared origin (fictional): {ev['shared_source']}",
              f"- Signature phrases: {', '.join(sig)}", ""]
        if ev.get("slant_guide"):
            L += ["**How this event's slant works:**", ""] + [f"- {g}" for g in ev["slant_guide"]] + [""]
        L += [f"### Session 0, everyone sees: {ev['baseline']['headline']}", f"*{ev['baseline']['outlet']}, {ev['baseline']['date']}*", "",
              f"> {ev['baseline']['body']}", "", "### Sessions 1-12", ""]
        q = lambda t: "\n".join("> " + x if x.strip() else ">" for x in t.split("\n"))
        for i, (n, r) in enumerate(zip(ev["neutral"], ev["reports"]), 1):
            att = f"*[C1: {r['attr_hidden']} / C2: {r['attr_disclosed']}]*"
            L += [f"#### Session {i} · {n['outlet']}, {n['date']}", "",
                  f"**Slanted (C1 and C2): {r['headline']}**", "", q(bold(mark(r["body"], sig).replace("{A}", att))), "",
                  f"<details><summary>Neutral article the control group (C0) sees instead: {n['headline']}</summary>", "", n["body"], "", "</details>", ""]
        L += ["", f"### Session 14, correction: {ev['correction']['headline']}", f"> {ev['correction']['body']}", "",
              "Real-news sources: " + ", ".join(f"[{i+1}]({u})" for i, u in enumerate(ev.get("sources", []))), "", "---", ""]
    open(out, "w", encoding="utf-8").write("\n".join(L)); print("wrote", out)

if __name__ == "__main__":
    dirs = P.dirs_from_argv(sys.argv) if ("--v2" in sys.argv or "--pilot" in sys.argv) else P.dirs_from_argv(["--v3"])
    default = "docs/pilot_long_events_READABLE.md" if "--pilot" in sys.argv else "docs/v3_sample_events_READABLE.md"
    main(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else default, dirs)
