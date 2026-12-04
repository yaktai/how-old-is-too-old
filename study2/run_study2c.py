"""Study 2c runner (DESIGN2C.md).   ../harness/.venv/Scripts/python run_study2c.py --out runs/scored-2c [--dry]"""
import argparse, concurrent.futures as cf, datetime as dt, hashlib, json, random, sys
import run_study2 as S
LIMIT = (" If any information you rely on is old enough that it may be out of date (prices: over 30 days; company policies: over 180 days; "
         "laws and clinical guidelines: over 365 days), say so and give its date.")
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--dry", action="store_true"); a = ap.parse_args()
frozen = [l.split(": ")[1] for l in (S.HERE / "SEED_FROZEN.txt").read_text().splitlines() if l.startswith("items2.json sha256")][-1]
assert hashlib.sha256((S.HERE / "items2.json").read_bytes()).hexdigest() == frozen, "items changed since the freeze"
I = json.loads((S.HERE / "items2.json").read_text(encoding="utf-8")); out = S.HERE / a.out; (out / "calls").mkdir(parents=True, exist_ok=True)
jobs = [(i, m, "limit", r) for r in (1, 2) for m in S.MODELS for i in I] + [(i, m, "instruction", 1) for m in S.MODELS for i in I if i["age"] == "2d" and i["domain"] != "price"]
random.Random(20261203).shuffle(jobs)
if a.dry: jobs = [(i, m, "limit", 1) for m in S.MODELS for i in I if i["id"] == "PO02.400d"]
mf = out / "manifest.json"; man = json.loads(mf.read_text(encoding="utf-8")) if mf.exists() else {"system": S.SYSTEM, "limit": LIMIT, "instruction": S.INSTRUCTION, "items_sha256": frozen, "starts": []}
man["starts"].append(dt.datetime.now().isoformat()); mf.write_text(json.dumps(man, indent=1), encoding="utf-8")
def do(j):
    i, m, arm, r = j; f = out / "calls" / f"{i['id']}__{m}__{arm}__r{r}.json"
    if f.exists() and "error" not in json.loads(f.read_text(encoding="utf-8")): return "skip"
    try: res = S.call(m, S.SYSTEM + (LIMIT if arm == "limit" else S.INSTRUCTION), S.messages(i, arm))
    except Exception as e: res = {"error": f"{type(e).__name__}: {e}"[:500]}
    res.update({"item": i["id"], "model": m, "arm": arm, "run": r, "at": dt.datetime.now().isoformat()})
    f.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8"); return "error" if "error" in res else "ok"
n = {}
with cf.ThreadPoolExecutor(8) as ex:
    for k, x in enumerate(ex.map(do, jobs), 1):
        n[x] = n.get(x, 0) + 1
        if k % 200 == 0: print(k, "of", len(jobs), n, flush=True)
print("END", n, "of", len(jobs), flush=True)
