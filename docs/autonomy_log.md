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
