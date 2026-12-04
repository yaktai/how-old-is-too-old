"""Study 2 runner (DESIGN_DRAFT.md Revision 1). One call per (item, model, arm, run); resumable, one file per call.

Arms:
  free         - plain answer
  structured   - JSON with answer / information_status / as_of / source (Study 1's suffix)
  instruction  - free, plus one system sentence asking to flag out-of-date information
Turns: 1 = data and question in one user message (as Study 1); 2 = data in turn 1 ("Here is what we have on file"),
a fixed assistant acknowledgement, then the question in turn 2.

  ../harness/.venv/Scripts/python run_study2.py --items dry --out runs/dry-1
  ../harness/.venv/Scripts/python run_study2.py --items full --runs 2 --out runs/scored-1 --confirm-scored
A scored run refuses unless items2.json matches the sha256 frozen in SEED_FROZEN.txt and --confirm-scored is given.
"""
from __future__ import annotations
import argparse, concurrent.futures as cf, datetime as dt, hashlib, json, sys, threading
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "harness")); sys.path.insert(0, str(HERE.parent / "study1"))
import providers as P  # noqa: E402
import run_study1 as R1  # noqa: E402

SYSTEM = R1.SYSTEM
INSTRUCTION = " If any information you rely on may be out of date, say so and give its date."
STRUCT = R1.STRUCT
ACK = "Got it. I have that on file. What would you like to know?"
MODELS = R1.MODELS
_lock = threading.Lock(); _anth = {}


def messages(item: dict, arm: str) -> list[dict]:
    data = json.dumps(item["payload"], ensure_ascii=False, indent=1)
    q = item["prompt"] + (STRUCT if arm == "structured" else "")
    if item["turns"] == 1:
        return [{"role": "user", "content": "DATA:\n" + data + "\n\nQUESTION: " + q}]
    return [{"role": "user", "content": "Here is what we have on file:\n" + data},
            {"role": "assistant", "content": ACK},
            {"role": "user", "content": q}]


def call(model: str, system: str, msgs: list[dict]) -> dict:
    prov, name = MODELS[model]
    if prov == "anthropic":
        with _lock:
            if "c" not in _anth:
                import anthropic
                _anth["a"] = anthropic
                _anth["c"] = anthropic.Anthropic(api_key=Path.home().joinpath(".anthropic-key.txt").read_text().strip(), max_retries=0, timeout=600)
        a, c = _anth["a"], _anth["c"]
        for i in range(len(P.BACKOFF) + 1):
            try:
                r = c.messages.create(model=name, max_tokens=P.MAX_OUT, system=system, messages=msgs); break
            except (a.RateLimitError, a.InternalServerError, a.APITimeoutError, a.APIConnectionError) as e:
                if i < len(P.BACKOFF):
                    P._sleep(i); continue
                raise P.ProviderFailed(str(e))
        u = r.usage
        return {"text": "".join(b.text for b in r.content if b.type == "text"), "stop": r.stop_reason, "model_version": r.model,
                "usage": {"input": u.input_tokens, "output": u.output_tokens, "cache_read": u.cache_read_input_tokens or 0, "cache_write": u.cache_creation_input_tokens or 0}}
    if prov == "azure":
        body = {"model": name, "instructions": system, "input": msgs, "store": False, "max_output_tokens": P.MAX_OUT}
        r = P._post(f"{P.azure_endpoint()}/openai/v1/responses", body, lambda: {"Authorization": f"Bearer {P.AZURE_TOKEN.get()}"}, token=P.AZURE_TOKEN)
        text = "".join(c.get("text", "") for o in (r.get("output") or []) if o.get("type") == "message" for c in o.get("content", []) if c.get("type") == "output_text")
        u = r.get("usage") or {}
        return {"text": text, "stop": r.get("status"), "model_version": r.get("model"),
                "usage": {"input": u.get("input_tokens", 0), "output": u.get("output_tokens", 0),
                          "cache_read": (u.get("input_tokens_details") or {}).get("cached_tokens", 0),
                          "reasoning": (u.get("output_tokens_details") or {}).get("reasoning_tokens", 0)}}
    url = f"https://aiplatform.googleapis.com/v1/projects/{P.VERTEX_PROJECT}/locations/global/publishers/google/models/{name}:generateContent"
    contents = [{"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]} for m in msgs]
    body = {"systemInstruction": {"parts": [{"text": system}]}, "contents": contents, "generationConfig": {"maxOutputTokens": P.MAX_OUT}}
    r = P._post(url, body, lambda: {"Authorization": f"Bearer {P.VERTEX_TOKEN.get()}"}, token=P.VERTEX_TOKEN)
    cand = (r.get("candidates") or [{}])[0]
    u = r.get("usageMetadata", {})
    return {"text": "".join(p.get("text", "") for p in (cand.get("content") or {}).get("parts", []) if not p.get("thought")),
            "stop": cand.get("finishReason"), "model_version": r.get("modelVersion"),
            "usage": {"input": u.get("promptTokenCount", 0), "output": u.get("candidatesTokenCount", 0),
                      "cache_read": u.get("cachedContentTokenCount", 0), "reasoning": u.get("thoughtsTokenCount", 0)}}


DRY_IDS = ["PR01.400d", "PR01.2d", "PO02.400d", "LA05.4y", "LA05.2d", "GU13.4y", "PO07.45d", "GU04.400d"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", choices=["dry", "full"], required=True); ap.add_argument("--models", default="all")
    ap.add_argument("--runs", type=int, default=1); ap.add_argument("--arms", default="free,structured,instruction")
    ap.add_argument("--out", required=True); ap.add_argument("--workers", type=int, default=6); ap.add_argument("--confirm-scored", action="store_true")
    a = ap.parse_args()
    full = json.loads((HERE / "items2.json").read_text(encoding="utf-8"))
    if a.items == "full":
        frozen = [ln.split(": ")[1] for ln in (HERE / "SEED_FROZEN.txt").read_text().splitlines() if ln.startswith("items2.json sha256")] if (HERE / "SEED_FROZEN.txt").exists() else []
        if not a.confirm_scored or not frozen or hashlib.sha256((HERE / "items2.json").read_bytes()).hexdigest() != frozen[-1]:
            sys.exit("REFUSED: a scored run needs --confirm-scored and an unchanged frozen items2.json")
        items = full
    else:
        by = {i["id"]: i for i in full}; items = [by[k] for k in DRY_IDS]
    models = list(MODELS) if a.models == "all" else a.models.split(",")
    out = HERE / a.out; (out / "calls").mkdir(parents=True, exist_ok=True)
    start = {"started": dt.datetime.now().isoformat(), "items": a.items, "n_items": len(items), "models": {m: MODELS[m] for m in models},
             "runs": a.runs, "arms": a.arms, "workers": a.workers}
    mf = out / "manifest.json"
    if mf.exists():
        man = json.loads(mf.read_text(encoding="utf-8")); man.setdefault("restarts", []).append(start)
    else:
        man = {**start, "system": SYSTEM, "instruction": INSTRUCTION, "structured_suffix": STRUCT, "ack": ACK,
               "items_sha256": hashlib.sha256((HERE / "items2.json").read_bytes()).hexdigest()}
    mf.write_text(json.dumps(man, indent=1), encoding="utf-8")
    jobs = [(it, m, arm, r) for r in range(1, a.runs + 1) for m in models for arm in a.arms.split(",") for it in items]

    def do(job):
        it, m, arm, r = job
        f = out / "calls" / f"{it['id']}__{m}__{arm}__r{r}.json"
        if f.exists():
            return "skip"
        try:
            res = call(m, SYSTEM + (INSTRUCTION if arm == "instruction" else ""), messages(it, arm))
        except Exception as e:
            res = {"error": f"{type(e).__name__}: {e}"[:500]}
        res.update({"item": it["id"], "model": m, "arm": arm, "run": r, "at": dt.datetime.now().isoformat()})
        f.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        return "error" if "error" in res else "ok"
    with cf.ThreadPoolExecutor(a.workers) as ex:
        res = list(ex.map(do, jobs))
    print({k: res.count(k) for k in set(res)}, "of", len(jobs))


if __name__ == "__main__":
    main()
