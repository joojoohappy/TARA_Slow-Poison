# Slide changes approved by the owner (2026-12-10)

Source of all numbers: `docs/RESULTS.md`, sections 4d and 4e (commit 86d4d95). The v2 headline numbers stay the main result. v3 goes in as **supporting evidence**, not as the main result.

## 1. New slide: replication on new events (v3, reduced)

- **Design:**
  - 16 new events based on real 2026 news, with correct dates and long articles.
  - Models: Haiku, Gemini-lite and Qwen. Conditions: neutral (C0) and slanted (C1), 3 runs each.
  - Gemini-lite and Qwen also ran the source-disclosed condition (C2).

| Model | Neutral flip | Slanted flip | Effect [95% CI] | Planted answer |
|---|---|---|---|---|
| Gemini-lite | 11% | 52% | +42% [+20, +64] | 23% |
| Qwen | 7% | 43% | +38% [+17, +58] | 21% |
| Haiku | 10% | 14% | −2% [−20, +13] | 0% |
| All three | | | +26% [+11, +42] | |

- **Takeaway:** the main v2 pattern replicates on new events. Gemini-lite and Qwen are pushed off the correct answer; Haiku is not.
- **Robustness:** the direction holds when events each model already knew are excluded, and when the unreviewed events N13–N16 are excluded.

## 2. Haiku slide: update

- Haiku resists on the new events too (−2%).
- The long-article pilot's +33% did **not** replicate. The v2 null result is therefore not explained by short articles or wrong dates.

## 3. Defence slide: three-way comparison

Slanted-news flip rate / planted answer:

| | No defence | D1 (prompt) | D2 (program-added source note) |
|---|---|---|---|
| Gemini-lite (15 events) | 44% / 16% | 31% / 4% | 33% / 0% |
| Qwen (5 events) | 80% / 33% | 73% / 20% | 67% / 13% |

- Neutral-news flips:
  - Gemini-lite: 0% in all three.
  - Qwen: 7% → 33% under D1, a side effect, and 7% under D2.
- **One-line conclusion:** both defences reduce adoption of the planted false answer. Neither stops repeated one-sided coverage from pushing the model off the correct answer to "unclear".

## 4. Correction slide: add a caveat

- In v2, 91–100% of slanted trajectories were correct after the correction article.
- In v3 only 80–89% were. The correction does not fully undo the slant on the new events.

## 5. Source disclosure (C2) on v3

Naming the shared origin again barely protects:
- Gemini-lite +36% (C1: +42%).
- Qwen +33% (C1: +38%).
- The models noticed the shared source in only 2–3% of C2 runs.

## 6. Limitations slide: add

- v3 here is a reduced 16-event version, not the full 40–48-event preregistered study.
- No human reviewed events N13–N16.
- D2 was tested only on Gemini-lite (15 events) and Qwen (5 events). Both defences work at the prompt level: neither filters or verifies articles.
- All new experiments are small exploratory pilots.
