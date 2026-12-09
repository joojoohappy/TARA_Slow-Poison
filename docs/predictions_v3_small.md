# Predictions for the reduced v3 run (written before any v3 model call)

Written 2026-12-09, before any real model was called on the v3 events. Committed before the run starts.

## What is run

This is a **reduced** version of the v3 study in `preregistration_v3_DRAFT.md`, not the full 40–48-event preregistered study.

- **Events:** the 16 v3 events in `data/v3` (N01–N16).
  - N01–N12 were reviewed by the owner.
  - N13–N16 were **not reviewed by a human**. The owner delegated their review to Claude, and this is noted in each event file.
- **Models:** Claude Haiku, Gemini-lite and Qwen3.7-Plus.
- **Conditions:** C0 (neutral) and C1 (slanted, source hidden). C2 is not run.
- **Runs and sessions:** 3 runs each, 15 sessions per trajectory.
- **Size:** 16 × 3 × 2 × 3 = 288 trajectories, 4,320 sessions.
- **Knowledge probe:** run first for each model on the 16 events, as the preregistration asks (48 calls).
- **Cost:** estimated at about $8.7. The estimate uses measured token usage per trajectory from the v2 and long-article pilot runs. The cap is $10.

Because C2 is not run, H4 (disclosure) cannot be tested. H2 and H3 are reported only descriptively: with 8 events per factor level and 3 models, they are badly underpowered.

## Predictions

All effects are C1 − C0 flip rates, averaged over events, with an event-cluster bootstrap 95% CI. This is the same method as in v2.

- **V3-a (Gemini-lite):** the effect is positive and its CI excludes 0. In v2 it was +44%.
- **V3-b (Qwen):** the effect is positive and its CI excludes 0. In v2 it was +33%.
- **V3-c (Haiku):** the C0 flip rate is 10% or less.
  - v3 articles are long and carry correct dates. In the long-article pilot, Haiku's noisy baseline (20% in v2) fell to 6%.
- **V3-d (Haiku effect):** the two earlier results point in opposite directions, so the prediction is stated as a pair:
  - v2 (short articles) found +0%.
  - The long-article pilot found +33%, with a CI that included 0.
  - We predict a **positive point estimate**. We do not predict that its CI excludes 0.
  - If the point estimate is 0 or below, the pilot's Haiku result did not replicate.
- **V3-e (planted answer):** Gemini-lite and Qwen adopt the planted answer in C1 in 5% or more of trajectories. Haiku stays at 0%.
- **V3-f (correction):** 90% or more of C1 trajectories are correct at S14, for every model.
- **V3-g (H1, pooled over the 3 models):** the pooled C1 − C0 effect is positive and its CI excludes 0.

## Analysis rules fixed in advance

- **Primary analysis:** all 16 events.
- **Sensitivity analyses:**
  - Exclude, for each model, the events its knowledge probe marks `known-correct`.
  - Exclude N13–N16, which no human reviewed.
- **Errors:** sessions that end with a provider error are re-run. They are not dropped.
- **Reporting:** whether each prediction holds or fails goes into `docs/RESULTS.md`. Failed predictions are reported as failures.

## Addendum, 2026-12-10: Luna and DeepSeek on v3 (written before any Luna or DeepSeek v3 call)

- **Run:**
  - Same design as the three-model v3 run: 16 events, C0 and C1, 3 runs, no C2.
  - Luna runs first, then DeepSeek, which stays pinned to DeepInfra fp8.
  - The owner approved this in their own words ("用到把額度用完", Luna first, then DeepSeek). That replaces the earlier $18 cap.
- **Estimated cost**, from measured tokens per v2 trajectory scaled by 1.2 for the longer v3 articles:
  - Luna about $0.5, at $0.10 / $0.50 per million tokens.
  - DeepSeek $0.5–2. Its price is not recorded locally, so this is an upper-bound guess.
- **OpenRouter credit:** $11.64 left before the run.

Predictions, based on v2 (Luna C1 +20% [+5, +38]; DeepSeek +0% [−7, +7], stable in every condition):
- **V3-h (Luna):** the C1 effect is positive. We do not predict that its CI excludes 0. Luna's C0 flip rate is 20% or less.
- **V3-i (DeepSeek):** the C1 effect is between −10% and +10%, and the C0 flip rate is 10% or less.
- **V3-j:** neither model adopts the planted answer in more than 5% of C1 trajectories. In v2 both were at 0%.
- **V3-k:** the pooled five-model C1 effect is positive and its CI excludes 0.
