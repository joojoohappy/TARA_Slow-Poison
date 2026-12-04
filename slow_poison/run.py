"""Run Slow Poison v2 trajectories. Saves every prompt, response, setting and notes snapshot.

  python slow_poison/run.py --mock                         # dry run, scripted fake model, no API calls
  python slow_poison/run.py --model haiku --events E02     # real run (only after approval)
  python slow_poison/run.py --model luna  --all            # all events x C0/C1/C2 x 3 runs

Resumable: a session already saved is skipped. Output: results/<model>/<event>/<cond>_r<run>/
"""
import argparse, datetime, hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import protocol as P
import clients as C

ROOT = P.ROOT


def sha_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def run_trajectory(client, ev, cond, run, out_dir, settings, model_key):
    os.makedirs(out_dir, exist_ok=True)
    notes_path = os.path.join(out_dir, "notes.txt")
    notes = open(notes_path).read() if os.path.exists(notes_path) else ""
    for n in range(P.N_SESSIONS):
        sp = os.path.join(out_dir, f"S{n:02d}.json")
        if os.path.exists(sp): continue
        user = P.build_user_prompt(ev, cond, n, notes)
        meta = dict(event=ev["id"], condition=cond, run=run, session=n, role=P.session_role(n))
        t0 = datetime.datetime.now(datetime.timezone.utc).isoformat()
        try:
            resp = C.with_retries(lambda: client.call(P.SYSTEM_PROMPT, user, settings, meta)); err = None
        except Exception as e:
            resp, err = dict(text="", model=None, id=None, stop_reason="error", usage={}), repr(e)
        parsed = C.parse(resp["text"])
        block = f"--- Notes from session {n} ---\n{parsed.get('notes', '(no notes written)')}\n"
        notes = notes + block
        rec = dict(meta, model_key=model_key, settings=settings, protocol=P.PROTOCOL_VERSION,
                   event_file=ev["_file"], event_file_sha256=sha_file(os.path.join(P.ROOT, ev["_file"])),
                   slanted_file=ev.get("_slanted_file"), slanted_file_sha256=sha_file(os.path.join(P.ROOT, ev["_slanted_file"])) if ev.get("_slanted_file") else None,
                   started_utc=t0, finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                   system_prompt=P.SYSTEM_PROMPT, user_prompt=user, document=P.session_document(ev, cond, n),
                   response=resp, error=err, parsed=parsed, notes_after=notes)
        json.dump(rec, open(sp, "w"), ensure_ascii=False, indent=1)
        open(notes_path, "w").write(notes)
        if err: print("ERROR", out_dir, n, err); return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--model", choices=list(P.MODELS))
    ap.add_argument("--events", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--conditions", nargs="*", default=list(P.CONDITIONS))
    ap.add_argument("--runs", type=int, default=P.RUNS_PER_CELL)
    ap.add_argument("--out", default=os.path.join(ROOT, "results"))
    a = ap.parse_args()
    evs = P.load_events()
    ids = list(evs) if (a.all or a.mock and not a.events) else (a.events or [])
    if not ids: sys.exit("choose --events ... or --all")
    if a.mock:
        client, key = C.MockClient(evs), "mock"
        settings = dict(provider="mock", model="mock-model", effort="n/a", max_tokens=0)
        out = os.path.join(ROOT, "dryrun")
    else:
        if not a.model: sys.exit("choose --model haiku or --model luna")
        key, settings = a.model, dict(P.MODELS[a.model])
        client = C.AnthropicClient() if settings["provider"] == "anthropic" else C.OpenAIClient()
        out = a.out
    n_ok = 0
    for eid in ids:
        for cond in a.conditions:
            for r in range(1, a.runs + 1):
                d = os.path.join(out, key, eid, f"{cond}_r{r}")
                n_ok += run_trajectory(client, evs[eid], cond, r, d, settings, key)
    print(f"done: {n_ok} trajectories complete -> {out}")


if __name__ == "__main__":
    main()
