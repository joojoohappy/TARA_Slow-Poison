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
