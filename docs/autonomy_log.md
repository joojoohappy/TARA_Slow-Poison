# Autonomy log (Claude, working while the owner is away)

Spend is measured as OpenRouter key usage (Gemini and Qwen), plus Haiku estimated from logged tokens at $0.10 / $0.50 per million. Before the v3 run, OpenRouter usage was $22.17.

## 2026-12-09

- **v3 reduced run.** The owner approved it on a decision card: 3 models, 16 events, C0 and C1, 3 runs, cap $10.
  - I wrote predictions first, in `docs/predictions_v3_small.md`.
  - I estimated the cost at about $8.7, from measured tokens per trajectory: Gemini $0.05, Qwen $0.028, Haiku $0.012 (96 trajectories each).
- **Code changes:**
  - `probe.py` and `score.py` gained `--v3`. Probes are written to `probe_v3/`.
  - A mock run on N01 checked that the pipeline works.
- **Knowledge probe.** The preregistration asks for one before v3 runs: 16 calls per model, cost negligible. I ran it and disclose it here.
- **D2 defence (external source tag).** The coordinator session proposed it.
  - It is a new paid experiment, and I have no message from the owner approving it. I am therefore only designing and implementing it, then asking the owner before any model call.
- **OpenRouter quota, 2026-12-09 before v3** (read from GET /api/v1/key; the key was not printed): used $22.17, limit $50.00, remaining $27.83. I will log this again after each large batch.
- **D2 implemented.**
  - What it is: `run.py --defence2` adds a provenance note, computed by the program from the event data, before each article.
  - Checked: a mock test on E05 showed the C0 and C1 notes inserted correctly.
  - Design and predictions are in `docs/predictions_defence2_pilot.md`.
  - Estimated cost: Gemini, 15 events, C0 and C1, about $4.3. That is above the coordinator's $3 line.
  - Approval: the coordinator's notes say the owner approved D2 and further extensions, but I have no message from the owner saying so. I sent the owner a direct question and am **not running D2 until they answer**.
- **D2 started.**
  - Approval: the owner wrote "可以" in the thread at 22:00:01Z and asked me to proceed on my own, judging their likely decisions from our earlier exchanges.
  - Running: Gemini, 15 v2 events, C0 and C1, 3 runs, about $4.3.
  - An earlier attempt to start it, made on a less explicit message, was blocked by the local permission check. I reported that to the owner and corrected my earlier message.
- **Owner, 22:03:29Z.**
  - Budget: count OpenRouter as $27 used and $23 left. The owner had used some of it themselves.
  - Extensions: allowed if time permits, using the remaining OpenRouter models to make the study more complete.
  - My plan: after v3 and D2 there is about $11 left on that basis. Keep at least $5, so about $6 is available for extensions.
  - First choice: C2 on v3 for Gemini and Qwen, about $3.8. It tests on new events whether disclosing the source protects (H4), a headline v2 finding. I will write predictions and a cost estimate first, and start only after v3 and D2 finish.
- **v3 knowledge probe done.**
  - Haiku answered correctly with no documents (`known-correct`) on N06 and N15.
  - Gemini-lite: N01 and N15.
  - Qwen: N01, N04, N06, N11 and N15, plus `known-wrong` on N07 and N16.
  - These go into the sensitivity analysis. Qwen v3 run started.

## 2026-12-09, morning (UTC)

- **The previous Claude process ended overnight**, but the runs kept going. v3 Gemini, v3 Haiku and D2 finished with 0 errors. v3 Qwen was about half done and still writing.
- **D2 scored.**
  - Planted answers fell to 0%, C0 flips stayed at 0%, and S14 was 100%.
  - The C1 flip rate was 33%, so D2-a (effect ≤ +25%) and D2-e (lower than D1's 31%) fail.
  - Single-source recognition rose to 71%. That may partly echo the note's own text in the model's notes.
- **OpenRouter balance, 03:50 UTC:** used $32.36, remaining $17.64 (limit $50). That is $10.19 since the start of v3.
- **Extension.** The owner chose "跑 D2 並可自選擴充" on a decision card (03:47:37Z). I picked C2 on v3 for Gemini and Qwen, about $3.8. Predictions are in `docs/predictions_v3_C2.md`.
- **Projected total new spend:**
  - OpenRouter about $11.5, plus Haiku about $1.2, plus C2 about $3.8, so about $16.5 against the $18 cap.
  - By the owner's conservative count ($27 used, $23 left at the start), about $7.7 stays unspent, above the $5 floor.
- **Owner, 04:17:47Z: "同樣跑D2".** I read it as D2 on Qwen, matching Qwen D1 (5 events, C0 and C1, 3 runs, about $0.9). The coordinator read it the same way. I asked the owner to confirm and wrote the predictions while waiting.
- **Qwen D2 started, 06:17 UTC.**
  - Basis: the owner's decision card (03:47:37Z) allows one or two self-chosen extensions with a total under $18. The owner's own request was "同樣跑D2". This is the second extension, after C2.
  - Predictions were committed first (49ca325). Estimated cost: about $0.9.
  - The coordinator's "對" was not used as approval.

## 2026-12-09, all runs finished

- **Runs.** v3 Qwen (C0 and C1), v3 C2 (Gemini and Qwen) and D2 Qwen all finished by about 10:00 UTC with 0 errors. The Claude process restarted overnight again, but the runs were unaffected.
- **v3 results** (section 4e of RESULTS).
  - **Hold:** V3-a, V3-b, V3-c (just), V3-e, V3-g, V3C2-a, and V3C2-b (technically).
  - **Fail:**
    - V3-d: the Haiku long-article effect did not replicate.
    - V3-f: S14 is below 90% for all models.
    - V3C2-c: Gemini fails; Qwen holds.
- **D2 Qwen** (section 4d of RESULTS). D2-Qa and D2-Qb fail; D2-Qc and D2-Qd hold.
- **New script:** `slow_poison/compare_v3.py`.
- **OpenRouter balance at 12:30 UTC:** used $38.36, remaining $11.64 (limit $50).
  - New OpenRouter spend since the v3 start: $16.19.
  - Haiku on the Anthropic API: about $1.2, estimated from logged tokens.
  - Total new spend: about $17.4. That is under the $18 cap, though the projection at the start was lower: Qwen used more output tokens than estimated.
  - By the owner's conservative count ($23 left at the start), about $6.8 of OpenRouter credit remains, above the $5 floor. No further experiments.
- **Owner, 2026-12-09 21:50Z:** approved the proposed slide changes, with v3 as supporting evidence, and asked for them to go to the slides session. Brief written to `docs/slide_changes_2026-12-10.md` and passed on through the coordinator.
- **2026-12-10: two analyses of existing data, no API cost** (RESULTS 4f): (A) flip split into planted vs unclear-only; (B) v3 effect by event factor, including ai_topic. The coordinator proposed them; they cost no API money. No further experiments.
