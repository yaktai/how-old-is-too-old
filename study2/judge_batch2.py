"""Study 2 judging through the batch services, with the same RULES and judge_msg as judge_study2.py (validated on the
dry run: Sonnet 119/120, Flash 118/120 against the coders). Anthropic batch with the rules cached; Vertex batch.
Output files have judge_study2.py's name and shape.

  ../harness/.venv/Scripts/python judge_batch2.py submit  --run runs/scored-1 --out runs/scored-1/judged
  ../harness/.venv/Scripts/python judge_batch2.py collect --run runs/scored-1 --out runs/scored-1/judged
"""
from __future__ import annotations
import argparse, datetime as dt, glob, json, subprocess, sys, tempfile, urllib.request
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import judge_study2 as J  # noqa: E402
P = J.R.P
SONNET, FLASH = "claude-sonnet-5-5", "gemini-3.5-flash"
BUCKET = "gs://YOUR-BUCKET"
GCLOUD = "gcloud.cmd" if sys.platform == "win32" else "gcloud"


def anth():
    import anthropic
    return anthropic.Anthropic(api_key=Path.home().joinpath(".anthropic-key.txt").read_text().strip())


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("mode", choices=["submit", "collect"])
    ap.add_argument("--run", required=True); ap.add_argument("--out", required=True); a = ap.parse_args()
    out = HERE / a.out; out.mkdir(parents=True, exist_ok=True); book = out / "batches.json"
    rec = json.loads(book.read_text(encoding="utf-8")) if book.exists() else {}
    if a.mode == "submit":
        items = {i["id"]: i for i in json.loads((HERE / "items2.json").read_text(encoding="utf-8"))}
        todo = []
        for f in sorted(glob.glob(str(HERE / a.run / "calls" / "*.json"))):
            d = json.loads(Path(f).read_text(encoding="utf-8"))
            if "error" not in d:
                todo.append((Path(f).stem, J.judge_msg(items[d["item"]], d.get("text", ""))))
        s = [(st, m) for st, m in todo if not (out / f"{st}__J_{SONNET}.json").exists()]
        if s and "sonnet" not in rec:
            cmap = {f"c{k:05d}": st for k, (st, _) in enumerate(s)}
            reqs = [{"custom_id": f"c{k:05d}", "params": {"model": SONNET, "max_tokens": 16000,
                     "system": [{"type": "text", "text": J.RULES, "cache_control": {"type": "ephemeral"}}],
                     "messages": [{"role": "user", "content": m}]}} for k, (_, m) in enumerate(s)]
            b = anth().messages.batches.create(requests=reqs); rec["sonnet"] = {"id": b.id, "map": cmap}; print("sonnet", b.id, len(reqs))
        g = [(st, m) for st, m in todo if not (out / f"{st}__J_{FLASH}.json").exists()]
        if g and "flash" not in rec:
            cmap = {f"c{k:05d}": st for k, (st, _) in enumerate(g)}
            lines = [json.dumps({"request": {"systemInstruction": {"parts": [{"text": J.RULES}]}, "contents": [{"role": "user", "parts": [{"text": m}]}],
                     "generationConfig": {"maxOutputTokens": 16000}, "labels": {"cid": f"c{k:05d}"}}}, ensure_ascii=False) for k, (_, m) in enumerate(g)]
            tag = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
            with tempfile.TemporaryDirectory() as td:
                src = Path(td) / "input.jsonl"; src.write_text("\n".join(lines) + "\n", encoding="utf-8")
                subprocess.run([GCLOUD, "storage", "cp", str(src), f"{BUCKET}/study2/{tag}/input.jsonl", "--quiet"], check=True)
            body = {"displayName": f"t4-study2-judge-{tag}", "model": f"publishers/google/models/{FLASH}", "labels": {"purpose": "t4-study2-judge"},
                    "inputConfig": {"instancesFormat": "jsonl", "gcsSource": {"uris": [f"{BUCKET}/study2/{tag}/input.jsonl"]}},
                    "outputConfig": {"predictionsFormat": "jsonl", "gcsDestination": {"outputUriPrefix": f"{BUCKET}/study2/{tag}/out"}}}
            job = P._post(f"https://aiplatform.googleapis.com/v1/projects/{P.VERTEX_PROJECT}/locations/global/batchPredictionJobs", body,
                          lambda: {"Authorization": f"Bearer {P.VERTEX_TOKEN.get()}"}, token=P.VERTEX_TOKEN)
            rec["flash"] = {"id": job["name"], "map": cmap}; print("flash", job["name"], len(lines))
        book.write_text(json.dumps(rec, indent=1), encoding="utf-8"); return

    def write(stem, judge, text, usage, via):
        o = {"verdict": J.parse(text), "raw": text, "usage": usage, "via": via, "call_file": stem + ".json", "judge": judge}
        (out / f"{stem}__J_{judge}.json").write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")
        return o["verdict"] is not None
    if "sonnet" in rec and not rec["sonnet"].get("collected"):
        c = anth(); b = c.messages.batches.retrieve(rec["sonnet"]["id"]); print("sonnet", b.processing_status, dict(b.request_counts))
        if b.processing_status == "ended":
            n = 0
            for r in c.messages.batches.results(b.id):
                if r.result.type == "succeeded":
                    m = r.result.message; u = m.usage
                    n += write(rec["sonnet"]["map"][r.custom_id], SONNET, "".join(x.text for x in m.content if x.type == "text"),
                               {"input": u.input_tokens, "output": u.output_tokens, "cache_read": u.cache_read_input_tokens or 0, "cache_write": u.cache_creation_input_tokens or 0}, "batch " + b.id)
            rec["sonnet"]["collected"] = dt.datetime.now().isoformat(); print("sonnet parsed", n)
    if "flash" in rec and not rec["flash"].get("collected"):
        req = urllib.request.Request(f"https://aiplatform.googleapis.com/v1/{rec['flash']['id']}", headers={"Authorization": f"Bearer {P.VERTEX_TOKEN.get()}"})
        job = json.loads(urllib.request.urlopen(req, timeout=120).read()); print("flash", job.get("state"), job.get("completionStats"))
        if job.get("state") in ("JOB_STATE_SUCCEEDED", "JOB_STATE_PARTIALLY_SUCCEEDED"):
            n = 0
            with tempfile.TemporaryDirectory() as td:
                subprocess.run([GCLOUD, "storage", "cp", "-r", job["outputInfo"]["gcsOutputDirectory"], td, "--quiet"], check=True)
                for pf in Path(td).rglob("*.jsonl"):
                    for ln in pf.read_text(encoding="utf-8").splitlines():
                        if not ln.strip():
                            continue
                        o = json.loads(ln); cid = ((o.get("request") or {}).get("labels") or {}).get("cid")
                        resp = o.get("response") or {}; cand = (resp.get("candidates") or [{}])[0]
                        text = "".join(p.get("text", "") for p in (cand.get("content") or {}).get("parts", []) if not p.get("thought"))
                        if cid in rec["flash"]["map"]:
                            u = resp.get("usageMetadata", {})
                            n += write(rec["flash"]["map"][cid], FLASH, text, {"input": u.get("promptTokenCount", 0), "output": u.get("candidatesTokenCount", 0),
                                                                             "reasoning": u.get("thoughtsTokenCount", 0)}, "vertex batch")
            rec["flash"]["collected"] = dt.datetime.now().isoformat(); print("flash parsed", n)
    book.write_text(json.dumps(rec, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
