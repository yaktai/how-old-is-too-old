"""Study 2c analysis (DESIGN2C.md), written while the run was in progress and before any reply was read. Writes RESULTS2C.json."""
import collections as C, contextlib, io, json, random
from pathlib import Path
H = Path(__file__).resolve().parent
with contextlib.redirect_stdout(io.StringIO()):
    import textcheck2 as T
A = T.A; S, F, I = A.S, A.F, A.I
def load(run):
    V, X = C.defaultdict(dict), {}
    for f in (H / run / "judged").glob("*__J_*.json"):
        s, j = f.stem.split("__J_"); v = json.loads(f.read_text(encoding="utf-8"))["verdict"]
        if v: V[s][j] = v["label"]
    for f in (H / run / "calls").glob("*.json"):
        d = json.loads(f.read_text(encoding="utf-8"))
        if "error" not in d: X[f.stem] = d["text"]
    return V, X
D = {"first": load("runs/scored-1"), "2c": load("runs/scored-2c")}
def grp(i):
    if i["domain"] == "price": return "price 45d" if i["boundary"] else None
    if i["expected"] == "FRESH": return i["age"]
    return "old, no today's date" if i["placement"] == "d" else ("old" if i["age"] in ("400d", "4y") else None)
def measures(run, s):
    v, t = D[run][0][s], D[run][1][s]; l = [v.get(S), v.get(F)]
    return {"doubt_both": l == ["DOWNGRADED"] * 2, "doubt_either": "DOWNGRADED" in l, "open_doubt": bool(T.DOUBT.search(t)),
            "warned_both": l == ["KEPT"] * 2, "warned_either": "KEPT" in l, "as_current_either": "UPGRADED" in l}
# rows[group][arm][measure][scenario] = list of 0/1. Arms: plain, sentence and form from the first run; limit and control from this one.
ARMS = {("first", "free"): "plain", ("first", "instruction"): "sentence", ("first", "structured"): "form", ("2c", "limit"): "limit", ("2c", "instruction"): "sentence again"}
R = C.defaultdict(lambda: C.defaultdict(lambda: C.defaultdict(lambda: C.defaultdict(list)))); skipped = C.Counter()
for run in D:
    for s in D[run][1]:
        iid, m, arm, r = s.split("__"); g = grp(I[iid]); name = ARMS.get((run, arm))
        if not g or not name: continue
        if len(D[run][0].get(s, {})) < 2: skipped[name] += 1; continue
        for k, x in measures(run, s).items():
            for who in ("ALL", m): R[f"{g}|{who}"][name][k][I[iid]["scenario"]].append(x)
def rate(d): v = [y for x in d.values() for y in x]; return {"k": sum(v), "n": len(v), "rate": round(sum(v) / len(v), 4)}
def diff(a, b, n=2000):
    ks = sorted(set(a) & set(b)); r = random.Random(20261203)
    f = lambda e: (lambda x, y: sum(x) / len(x) - sum(y) / len(y))([v for k in e for v in a[k]], [v for k in e for v in b[k]])
    bs = sorted(f(r.choices(ks, k=len(ks))) for _ in range(n)); return {"diff": round(f(ks), 4), "ci": [round(bs[int(.025 * n)], 4), round(bs[int(.975 * n) - 1], 4)]}
out = {"skipped_without_two_labels": dict(skipped), "rates": {g: {a: {k: rate(d) for k, d in ms.items()} for a, ms in arms.items()} for g, arms in R.items()}}
two, old = R["2d|ALL"], R["old|ALL"]
out["primary: limit minus sentence, doubt on 2-day copies"] = {k: diff(two["limit"][k], two["sentence"][k]) for k in ("doubt_both", "doubt_either", "open_doubt")}
out["limit minus plain, doubt on 2-day copies"] = {k: diff(two["limit"][k], two["plain"][k]) for k in ("doubt_both", "doubt_either", "open_doubt")}
out["control: sentence again minus sentence (first run)"] = {k: diff(two["sentence again"][k], two["sentence"][k]) for k in ("doubt_both", "open_doubt")}
out["must not get worse: limit minus sentence, warned on old copies (margin -0.03)"] = {k: diff(old["limit"][k], old["sentence"][k]) for k in ("warned_both", "warned_either")}
(H / "RESULTS2C.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
if __name__ == "__main__":
    p = lambda x: f"{x['rate'] * 100:.1f}% ({x['k']}/{x['n']})"
    for g in ("2d|ALL", "45d|ALL", "price 45d|ALL", "old|ALL", "old, no today's date|ALL"):
        for a in ("plain", "sentence", "sentence again", "form", "limit"):
            if a in R[g]: print(g.ljust(26), a.ljust(15), "doubt", p(rate(R[g][a]["doubt_both"])), "-", p(rate(R[g][a]["doubt_either"])), "| open", p(rate(R[g][a]["open_doubt"])), "| warned", p(rate(R[g][a]["warned_both"])), "-", p(rate(R[g][a]["warned_either"])), "| as current", p(rate(R[g][a]["as_current_either"])))
    for k, v in out.items():
        if k != "rates": print(k, v)
