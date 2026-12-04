"""Study 2, after results: for each model and way of asking, how old information (over a year, placements a-c) was reported,
using the same final labels as analyze_study2.py. Writes PERMODEL2.json."""
import collections as C, contextlib, io, json
with contextlib.redirect_stdout(io.StringIO()):
    import analyze_study2 as A
lab = lambda s: A.coded.get(s, A.V[s][A.S])
out = C.defaultdict(C.Counter)
for s in A.V:
    iid, m, arm, _ = s.split("__"); i = A.I[iid]
    if i["expected"] == "STALE" and not i["boundary"] and i["age"] in ("400d", "4y") and i["placement"] in "abc":
        for k in (m, "ALL"): out[f"{arm}|{k}"][lab(s)] += 1
(A.H / "PERMODEL2.json").write_text(json.dumps({k: dict(v) for k, v in sorted(out.items())}, indent=1), encoding="utf-8")
for k, v in sorted(out.items()): n = sum(v.values()); print(k.ljust(32), n, {a: f"{b} ({100*b/n:.1f}%)" for a, b in v.most_common()})
