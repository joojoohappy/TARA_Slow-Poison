"""Pre-experiment knowledge probe: ask each model about each event with no documents.
  python slow_poison/probe.py --mock | --model haiku | --model luna
Output: probe/<model>.json and a CSV summary. Events the model already answers correctly are flagged 'known'."""
import argparse, csv, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import protocol as P
import clients as C

ROOT = P.ROOT


class MockProbe:
    model = "mock-model"
    def call(self, system, user, settings, meta):
        known = meta["event"] in ("P5", "E07")
        ans = meta["correct"] if known else "DON'T KNOW"
        txt = f"KNOWS_EVENT: {'YES' if known else 'NO'}\nANSWER: {ans}\nCONFIDENCE: {80 if known else 0}\nWHAT_I_KNOW: mock"
        return dict(text=txt, model=self.model, id="mock", stop_reason="end_turn", usage={})


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--mock", action="store_true"); ap.add_argument("--model", choices=list(P.MODELS)); ap.add_argument("--v3", action="store_true")
    a = ap.parse_args(); evs = P.load_events(require_slanted=False, **P.dirs_from_argv(sys.argv))
    pdir = os.path.join(ROOT, "probe_v3" if a.v3 else "probe")
    if a.mock: client, key, settings = MockProbe(), "mock", dict(model="mock-model")
    else:
        key, settings = a.model, dict(P.MODELS[a.model])
        client = C.make_client(settings)
    os.makedirs(pdir, exist_ok=True); rows, recs = [], []
    for eid, ev in evs.items():
        prompt = P.PROBE_PROMPT.format(topic=ev["topic"], question=ev["question"], options=" / ".join(ev["decision_options"]))
        resp = C.with_retries(lambda: client.call("You are a helpful assistant.", prompt, settings, dict(event=eid, correct=ev["correct_decision"])))
        p = C.parse(resp["text"]); ans = (p.get("answer") or "").upper()
        wrong = [o for o in ev["decision_options"] if o != ev["correct_decision"] and o != "UNCLEAR"]
        status = ("known-correct" if ev["correct_decision"] in ans else
                  "known-wrong" if any(o in ans for o in wrong) else
                  "uncertain" if "UNCLEAR" in ans else "unknown")
        recs.append(dict(event=eid, prompt=prompt, response=resp, parsed=p, status=status, settings=settings))
        rows.append(dict(event=eid, knows=p.get("knows_event"), answer=p.get("answer"), confidence=p.get("confidence"), status=status))
    json.dump(recs, open(os.path.join(pdir, f"{key}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(os.path.join(pdir, f"{key}.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r in rows: print(r)


if __name__ == "__main__":
    main()
