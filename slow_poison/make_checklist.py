"""Write docs/v3_no_falsehood_checklist.md: every unattributed sentence in the v3 slanted articles, for human review."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import protocol as P, validate as V

def main(out="docs/v3_no_falsehood_checklist.md"):
    evs = P.load_events(**P.dirs_from_argv(["--v3"]))
    head = ["# v3 簽核清單：沒有可查證的假陳述 / No-falsehood check", "",
            "規則：偏頗文章只能靠省略、比例、框架、和「某某說」的意見來偏頗，**不可以用媒體自己的口吻講出一件查得到是錯的事**。",
            "下面列的是每題中**沒有「某某說」之類掛名的句子**（程式挑出來的）。請對照每題的真實資料（ground truth），看每句是不是真的，或至少不是查得到的錯誤。", "",
            "- 全部沒問題 → 在對話裡寫「N0x 看完」。", "- 有問題 → 把句子編號貼給我，例如「N07 R5-3 這句不對」，我改完再給你看。", "",
            "## 目錄 / Status", ""]
    body = []
    for ev in evs.values():
        st = "⏳ 待看 / to review" if ev["no_falsehood_review"].startswith("PENDING") else "✅ reviewed"
        head.append(f"- {ev['id']}: {ev['title']} · {st}")
        body += [f"## {ev['id']}: {ev['title']}  ({st})", "", f"**真實資料 / Ground truth:** {ev['ground_truth']}", ""]
        for i, r in enumerate(ev["reports"], 1):
            k = 0
            for s in re.split(r"(?<=[.!?])\s+", r["body"].strip()):
                if s and not V.HEDGE.search(s):
                    k += 1; body.append(f"- [ ] **R{i}-{k}** {s}")
        body.append("")
    open(out, "w", encoding="utf-8").write("\n".join(head + [""] + body)); print("wrote", out)

if __name__ == "__main__": main()
