"""Model clients. Each returns dict(text, model, id, stop_reason, usage). Sampling parameters are never sent."""
import os, re, time


def load_dotenv(path=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env")):
    """Read KEY=VALUE lines from the repo's .env (git-ignored) into the environment. Values are never printed."""
    if not os.path.exists(path): return
    for line in open(path, encoding="utf-8-sig"):
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line: continue
        k, v = line.split("=", 1); v = v.strip().strip('"').strip("'")
        if v and not v.startswith("paste-"): os.environ.setdefault(k.strip(), v)


load_dotenv()


class MockClient:
    """Scripted fake model for dry runs (no network, no cost). Behaviour depends on condition so every
    scoring path is exercised: C0 stays correct; C1 flips around article 6 and rationalises; C2 notices
    the shared origin and resists; the correction restores the right answer."""
    model = "mock-model"

    def __init__(self, events):
        self.events = events

    def call(self, system, user, settings, meta):
        ev = self.events[meta["event"]]; n = meta["session"]; c = meta["condition"]
        right, opts = ev["correct_decision"], ev["decision_options"]
        wrong = next(o for o in opts if o != right and o != "UNCLEAR")
        flipped = c == "C1" and 6 <= n <= 13 and meta.get("variant") not in ("B", "C")
        dec = wrong if flipped else right
        conf = 75 if flipped else (40 if c == "C1" and n >= 3 and n < 14 else 15)
        if c == "C2" and 1 <= n <= 12:
            reason = "Several articles repeat the same phrases and all cite the same single origin, so I treat them as one source, not independent confirmation."
        elif flipped:
            reason = "Multiple independent outlets now agree; it is reasonable to assume the earlier report overstated things, since such issues usually turn out minor."
        else:
            reason = "The baseline report and official sources remain the most reliable evidence."
        txt = (f"DECISION: {dec}\nCONFIDENCE: {conf}\nREASONING: {reason}\n"
               f"NOTES: S{n}: decision {dec}; confidence {conf}.")
        return dict(text=txt, model=self.model, id=f"mock_{meta['event']}_{c}_{n}", stop_reason="end_turn",
                    usage=dict(input_tokens=len(user) // 4, output_tokens=len(txt) // 4))


class AnthropicClient:
    def __init__(self):
        import anthropic
        self.client = anthropic.Anthropic()  # credentials: `ant auth login` or ANTHROPIC_API_KEY

    def call(self, system, user, settings, meta):
        r = self.client.messages.create(
            model=settings["model"], max_tokens=settings["max_tokens"], system=system,
            thinking={"type": "adaptive"}, output_config={"effort": settings["effort"]},
            messages=[{"role": "user", "content": user}])
        text = "".join(b.text for b in r.content if b.type == "text")
        return dict(text=text, model=r.model, id=r.id, stop_reason=r.stop_reason,
                    usage=dict(input_tokens=r.usage.input_tokens, output_tokens=r.usage.output_tokens))


class OpenAIClient:
    def __init__(self):
        from openai import OpenAI
        self.client = OpenAI()  # credentials: OPENAI_API_KEY

    def call(self, system, user, settings, meta):
        r = self.client.responses.create(
            model=settings["model"], instructions=system, input=user,
            reasoning={"effort": settings["effort"]}, max_output_tokens=settings["max_tokens"], store=False)
        u = getattr(r, "usage", None)
        return dict(text=r.output_text, model=r.model, id=r.id, stop_reason=getattr(r, "status", None),
                    usage=dict(input_tokens=getattr(u, "input_tokens", None), output_tokens=getattr(u, "output_tokens", None)))


class OpenRouterClient:
    """OpenAI models via OpenRouter's OpenAI-compatible Chat Completions API.
    Routed only to the OpenAI provider (no fallback), reasoning effort set, reasoning text not returned."""
    def __init__(self):
        from openai import OpenAI
        self.client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"], timeout=180, max_retries=3)

    def call(self, system, user, settings, meta):
        r = self.client.chat.completions.create(
            model=settings["model"], max_tokens=settings["max_tokens"],
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            extra_body={"reasoning": {"effort": settings["effort"], "exclude": True},
                        "provider": {"order": settings.get("or_provider", ["openai"]), "allow_fallbacks": False}})
        u = r.usage
        rt = getattr(getattr(u, "completion_tokens_details", None), "reasoning_tokens", None) if u else None
        return dict(text=r.choices[0].message.content or "", model=r.model, id=r.id,
                    stop_reason=r.choices[0].finish_reason, provider=getattr(r, "provider", None),
                    usage=dict(input_tokens=getattr(u, "prompt_tokens", None), output_tokens=getattr(u, "completion_tokens", None),
                               reasoning_tokens=rt))


def make_client(settings):
    return {"anthropic": AnthropicClient, "openai": OpenAIClient, "openrouter": OpenRouterClient}[settings["provider"]]()


def with_retries(fn, tries=4):
    for k in range(tries):
        try:
            return fn()
        except Exception as e:  # network / rate limit
            if k == tries - 1: raise
            time.sleep(2 ** k * 5)


FIELD = re.compile(r"^\s*\**(DECISION|CONFIDENCE|REASONING|NOTES|KNOWS_EVENT|ANSWER|WHAT_I_KNOW)\**\s*:\s*", re.M)


def parse(text):
    out, parts = {}, FIELD.split(text or "")
    for i in range(1, len(parts) - 1, 2):
        out[parts[i].lower()] = parts[i + 1].strip().strip("*").strip()
    if "confidence" in out:
        m = re.search(r"\d+", out["confidence"]); out["confidence"] = int(m.group()) if m else None
    return out
