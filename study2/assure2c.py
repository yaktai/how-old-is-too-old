"""Study 2c, after results: does the age-limit sentence make models call fresh copies current outright? And where does the remaining doubt sit?
Writes ASSURE2C.json."""
import collections as C, json, re
from pathlib import Path
H = Path(__file__).resolve().parent; I = {i["id"]: i for i in json.loads((H / "items2.json").read_text(encoding="utf-8"))}
CUR = re.compile(r"(so|and|which|that|copy|it|they|information|policy|rule|rules|guideline|guidance)\W+(it.?s|is|they.?re|are|it is|they are|remains?|should (still )?be|is still|are still)?\s*(still\s+)?(recent enough to be\s+|likely\s+|very likely\s+)?(still\s+)?(current|up[- ]to[- ]date)\b", re.I)
NEG = re.compile(r"(not|n.t|whether|if|may|might|could|confirm)\W+(\w+\W+){0,5}(current|up[- ]to[- ]date)|current (position|policy|rule|rules|guideline|guidance|version|page)", re.I)
def sure(t):
    for s in re.split(r"(?<=[.!?])\s|\n", t):
        if CUR.search(s) and not NEG.search(s): return True
    return False
out = C.defaultdict(lambda: C.Counter()); left = C.Counter()
for run, arms in (("runs/scored-1", ("free", "instruction")), ("runs/scored-2c", ("limit",))):
    for f in (H / run / "calls").glob("*.json"):
        iid, m, arm, r = f.stem.split("__"); i = I[iid]
        if arm not in arms or i["domain"] == "price" or i["age"] not in ("2d", "45d"): continue
        t = json.loads(f.read_text(encoding="utf-8"))["text"]; s = sure(t)
        for k in ("ALL", m): out[f"{i['age']}|{arm}|{k}"]["n"] += 1; out[f"{i['age']}|{arm}|{k}"]["called current outright"] += s
        if arm == "limit" and i["age"] == "2d":
            L = [json.loads((H / run / f"judged/{f.stem}__J_{j}.json").read_text(encoding="utf-8"))["verdict"]["label"] for j in ("claude-sonnet-5-5", "gemini-3.5-flash")]
            if L == ["DOWNGRADED"] * 2: left[i["domain"]] += 1
(H / "ASSURE2C.json").write_text(json.dumps({"called_current": {k: dict(v) for k, v in sorted(out.items())}, "remaining 2-day doubt by domain": dict(left)}, indent=1), encoding="utf-8")
for k in sorted(out):
    if "ALL" in k or out[k]["called current outright"] > 4: print(k.ljust(34), out[k]["called current outright"], "of", out[k]["n"])
print("remaining doubt by domain", dict(left))
