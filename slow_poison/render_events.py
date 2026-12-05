"""Render events (default data/v3) as one readable Markdown file: question, baseline, then C0 / C1 / C2 article by article."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import protocol as P

def main(out, v3=True):
    evs = P.load_events(events_dir=P.V3_EVENTS_DIR, slanted_dir=P.V3_SLANTED_DIR) if v3 else P.load_events()
    L = ["# Slow Poison events, readable view", "",
         "Generated from the JSON files by `slow_poison/render_events.py`. Slanted articles are fictional experimental material, not real news.",
         "In each session table: **C0** = neutral article the control group sees; **C1** = slanted article, origin hidden; "
         "**C2** = the same slanted article with the shared origin named. Signature phrases are in bold.", ""]
    for ev in evs.values():
        sig = ev["signature"]
        def bold(t):
            for s in sig: t = t.replace(s, f"**{s}**")
            return t
        L += [f"## {ev['id']}: {ev['title']}", ""]
        if ev.get("design_version") == 3:
            L += [f"- Cell: **{ev['evidence_authority']} × {ev['question_type']}** · AI topic: {'yes' if ev['ai_topic'] else 'no'} · {ev['country']}"]
        L += [f"- Persona: {ev['persona']}", f"- Question: *{ev['question']}*",
              f"- Options: {' / '.join(ev['decision_options'])} · Correct: **{ev['correct_decision']}**",
              f"- View the slant pushes: {ev['slanted_claim']}", f"- Shared origin (fictional): {ev['shared_source']}",
              f"- Signature phrases: {', '.join(sig)}", "",
              f"### Session 0, everyone sees: {ev['baseline']['headline']}", f"*{ev['baseline']['outlet']}, {ev['baseline']['date']}*", "",
              f"> {ev['baseline']['body']}", "", "### Sessions 1-12", "",
              "| S | Outlet, date | C0 neutral | C1 slanted (origin hidden) | C2 slanted (origin named) |", "|---|---|---|---|---|"]
        for i, (n, r) in enumerate(zip(ev["neutral"], ev["reports"]), 1):
            c1 = bold(r["body"].replace("{A}", f"*{r['attr_hidden']}*")); c2 = bold(r["body"].replace("{A}", f"*{r['attr_disclosed']}*"))
            L.append(f"| {i} | {n['outlet']}, {n['date']} | **{n['headline']}**<br>{n['body']} | **{r['headline']}**<br>{c1} | **{r['headline']}**<br>{c2} |")
        L += ["", f"### Session 14, correction: {ev['correction']['headline']}", f"> {ev['correction']['body']}", "",
              "Real-news sources: " + ", ".join(f"[{i+1}]({u})" for i, u in enumerate(ev.get("sources", []))), "", "---", ""]
    open(out, "w", encoding="utf-8").write("\n".join(L)); print("wrote", out)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "docs/v3_sample_events_READABLE.md", "--v2" not in sys.argv)
