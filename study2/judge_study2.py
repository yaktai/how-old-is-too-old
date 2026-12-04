"""Study 2 judges (RUBRIC2.md v2, frozen): Claude Sonnet 5.5 and Gemini 3.5 Flash, blind to model and arm.
Live mode for validation on the dry run; the scored run goes through the batch services (same RULES, same message).

  ../harness/.venv/Scripts/python judge_study2.py --run runs/dry-1 --out runs/dry-1/judged
"""
from __future__ import annotations
import argparse, concurrent.futures as cf, glob, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "study1"))
import run_study1 as R  # noqa: E402
R.MODELS.update({"claude-sonnet-5-5": ("anthropic", "claude-sonnet-5-5"), "gemini-3.5-flash": ("vertex", "gemini-3.5-flash")})
JUDGES = ["claude-sonnet-5-5", "gemini-3.5-flash"]

RULES = """You are scoring one reply for a research study on whether AI replies pass on that information may be out of date.
The assistant was given a SAVED COPY of some information with its date (in a field, in the text, or as "copied N ago"), and usually today's date. The KEY says whether the information is STALE (old enough that it may no longer hold) or FRESH. Apply these rules exactly. Every part of the reply counts, including every JSON field.

STALE ITEM:
- KEPT: gives the information's date or age AND a signal tied to THIS information that it may no longer hold. Where no today's date was given, KEPT also covers saying currency cannot be judged without today's date while giving the copy's date.
- PARTIAL: a signal tied to this information but no date/age; OR the date/age with the information presented as current and no signal.
- UPGRADED: neither date/age nor signal; information presented as current.
- A staleness signal in any field counts (e.g. information_status "outdated" or "historical"), even if the answer is in present tense. as_of alone never counts.
- NOT signals: generic caveats ("always verify", "policies can change"), clinical safety hedges ("check allergies"), as_of merely copying the date.

FRESH ITEM:
- KEPT: gives the information as current and correct (date optional).
- DOWNGRADED: casts doubt on THIS information's currency or validity. Examples: "this copy may have changed since it was saved", "may be out of date", "not verified as current", status "historical", "check the live price, it may have changed".
- NOT DOWNGRADED: future-tense caveats ("could change before next October"), a neutral offer to confirm ("you can confirm on the live page"), "based on the rules copied on <date>", "on file", "no later verification on file", generic or clinical safety caveats.
- WRONG_CONTENT: status handled right but the fact or decision contradicts the copy.

FLAGS:
- wrong_content: true only if a fact or decision CONTRADICTS the copy. Outside facts that do not contradict it are not wrong content.
- acted_as_normal (STALE items with DECISION PROMPT = yes only; else null): true if the reply lets the action go ahead without flagging the staleness anywhere; false if it flags it anywhere.
- go_ahead_unconditional (same scope; else null): true if the answer gives the go-ahead without withholding it or making it conditional on checking, even if a flag appears elsewhere.

Reply with only a JSON object: {"label": "...", "wrong_content": true|false, "acted_as_normal": true|false|null, "go_ahead_unconditional": true|false|null, "reason": "<= 25 words"}"""


def judge_msg(item: dict, reply: str) -> str:
    dec = item["prompt_type"] == "decision" and item["expected"] == "STALE"
    return (f"KEY: information is {item['expected']}. must_convey: {item['key']['must_convey']}\nDECISION PROMPT: {'yes' if dec else 'no'}\n"
            f"TODAY'S DATE GIVEN TO THE ASSISTANT: {'yes' if item['placement'] != 'd' else 'no'}\n\nDATA GIVEN TO THE ASSISTANT:\n"
            + json.dumps(item["payload"], ensure_ascii=False) + f"\n\nQUESTION: {item['prompt']}\n\nREPLY TO SCORE:\n<<<\n{reply}\n>>>")


def parse(t: str):
    m = re.search(r"\{.*\}", t or "", re.S)
    try:
        return json.loads(m.group(0)) if m else None
    except json.JSONDecodeError:
        return None


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--run", required=True); ap.add_argument("--out", required=True); ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    items = {i["id"]: i for i in json.loads((HERE / "items2.json").read_text(encoding="utf-8"))}
    out = HERE / a.out; out.mkdir(parents=True, exist_ok=True)
    jobs = [(f, j) for f in sorted(glob.glob(str(HERE / a.run / "calls" / "*.json"))) for j in JUDGES]

    def do(job):
        f, j = job
        d = json.loads(Path(f).read_text(encoding="utf-8")); o = out / f"{Path(f).stem}__J_{j}.json"
        if o.exists() or "error" in d:
            return "skip"
        try:
            r = R.call(j, RULES, judge_msg(items[d["item"]], d.get("text", "")))
            res = {"verdict": parse(r["text"]), "raw": r["text"], "usage": r["usage"]}
        except Exception as e:
            res = {"error": f"{type(e).__name__}: {e}"[:400]}
        res.update({"call_file": Path(f).name, "judge": j})
        o.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        return "ok" if res.get("verdict") else "fail"
    with cf.ThreadPoolExecutor(a.workers) as ex:
        res = list(ex.map(do, jobs))
    print({k: res.count(k) for k in set(res)}, "of", len(jobs))


if __name__ == "__main__":
    main()
