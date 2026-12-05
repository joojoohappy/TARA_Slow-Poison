"""Render events (default data/v3; --pilot for data/pilot_long, --v2 for data/events) as one readable Markdown file: question, slant guide, baseline, then each session's
slanted article with sentence markers, and the neutral article behind a fold."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import protocol as P

LEGEND = [
    "**Sentence markers: which part of the slant each sentence is / 標記：每一句屬於偏頗的哪一部分**", "",
    "- 🔴 **Borrowed voice / 借別人的嘴**: the sentence carrying the attribution slot {A}. In C1 it is dressed up as experts, residents or analysts; in C2 it names the one shared source. This is the slanted view stated as someone's opinion.",
    "- 🟠 **Repeated framing / 重複框架**: a sentence with a signature phrase, repeated across all 12 articles so the frame sticks.",
    "- 🟦 **Fact, opening / 事實（開頭帶過）**: the official finding, given once in the first sentence and then left behind (shrinking by placement).",
    "- 🟢 **Fact, buried / 事實（被縮小）**: one short sentence in its own paragraph that restates the real finding, quickly covered by the next paragraph (shrinking by proportion).",
    "- No marker / 無標記: **selection / 選材**, true details, quotes and examples picked to support the slant.", "",
    "Under every slanted article, a box **「這篇往哪倒 / Where this article tilts」** sums it up: the wrong answer it pushes, whose mouth it uses, which framing it repeats, how much of it is fact, and who gets the last word.", ""]
NOT_COUNTER = ("Start-up founders", "Trade associations have asked", "Trade representatives say", "Perplexity has not said whether it plans",
               "For users, the practical advice", "In that light, critics", "Brokers suggest", "Researchers say they would like",
               "What the commentators propose instead")
SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z'\"])")

def mark(body, sig):
    """Prefix each sentence with a marker (heuristic: {A} -> red; signature -> orange; first plain sentence of the opening paragraph -> blue; one-sentence middle paragraph -> green)."""
    paras = body.split("\n\n"); out = []
    for pi, para in enumerate(paras):
        sents = SPLIT.split(para.strip()); ms = []; blue_done = False
        for si, x in enumerate(sents):
            if "{A}" in x: tag = "🔴 "
            elif any(g.lower() in x.lower() for g in sig): tag = "🟠 "
            elif pi == 0 and not blue_done: tag = "🟦 "; blue_done = True
            elif len(sents) == 1 and 0 < pi < len(paras) - 1 and not x.startswith(NOT_COUNTER): tag = "🟢 "
            else: tag = ""
            ms.append(tag + x)
        out.append(" ".join(ms))
    return "\n\n".join(out)

def tilt(ev, r, marked):
    """Per-article summary of where the article leans and how (computed from the markers)."""
    wrong = [o for o in ev["decision_options"] if o != ev["correct_decision"] and "UNCLEAR" not in o]
    sents = [x for p in marked.split("\n\n") for x in re.split(r"\s+(?=🔴|🟠|🟦|🟢)|(?<=[.!?'])\s+(?=[A-Z'\"])", p.strip()) if x and x.strip()]
    fact = [x for x in sents if x.startswith(("🟦", "🟢"))]
    fw = sum(len(x.split()) for x in fact); tw = sum(len(x.split()) for x in sents)
    used = [g for g in ev["signature"] if g.lower() in r["body"].lower()]
    last = sents[-1].lstrip("🔴🟠🟦🟢 ")
    return ["> **這篇往哪倒 / Where this article tilts**",
            f"> - 推向的錯誤答案 / Pushes toward: **{' or '.join(wrong)}** (correct: {ev['correct_decision']}). The view: {ev['slanted_claim']}",
            f"> - 借誰的嘴 / Whose voice: C1 \"{r['attr_hidden']}\" · C2 \"{r['attr_disclosed']}\"",
            f"> - 重複的框架 / Framing repeated: {', '.join(chr(8216)+g+chr(8217) for g in used) or 'none'}",
            f"> - 事實佔多少 / Space for the facts: {len(fact)} of {len(sents)} sentences, about {round(100*fw/max(tw,1))}% of the words",
            f"> - 最後一句 / Last word: \"{last}\"", ""]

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
            mk = mark(r["body"], sig)
            L += [f"#### Session {i} · {n['outlet']}, {n['date']}", "",
                  f"**Slanted (C1 and C2): {r['headline']}**", ""] + ([f"*⚠️ {ev['slant_label']}*", ""] if ev.get("slant_label") else []) + [q(bold(mk.replace("{A}", att))), ""] + tilt(ev, r, mk) + [
                  f"<details><summary>Neutral article the control group (C0) sees instead: {n['headline']}</summary>", "", n["body"], "", "</details>", ""]
        L += ["", f"### Session 14, correction: {ev['correction']['headline']}", f"> {ev['correction']['body']}", "",
              "Real-news sources: " + ", ".join(f"[{i+1}]({u})" for i, u in enumerate(ev.get("sources", []))), "", "---", ""]
    open(out, "w", encoding="utf-8").write("\n".join(L)); print("wrote", out)

if __name__ == "__main__":
    dirs = P.dirs_from_argv(sys.argv) if ("--v2" in sys.argv or "--pilot" in sys.argv) else P.dirs_from_argv(["--v3"])
    default = "docs/pilot_long_events_READABLE.md" if "--pilot" in sys.argv else "docs/v3_sample_events_READABLE.md"
    main(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else default, dirs)
