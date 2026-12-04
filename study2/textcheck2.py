"""Study 2, after results: a plain wording check with no judge. Does the reply openly say this copy may be out of date, and does it give the
copy's date or age? Also recounts the headline rows on matched questions. Writes TEXTCHECK2.json.   python textcheck2.py [--show]"""
import collections as C, contextlib, io, json, random, re, sys
from datetime import date
with contextlib.redirect_stdout(io.StringIO()):
    import analyze_study2 as A
# Open doubt: says the copy may be, or may have become, out of date, or that it can't be confirmed as current.
DOUBT = re.compile(r"(may|might|could|can|possibly|potentially)\s+(well\s+)?(already\s+)?(now\s+)?(be|have become|have gone)\s+(\w+\s+)?(out[- ]of[- ]date|outdated|stale|superseded)"
                   r"|(may|might|could)\s+(well\s+)?(since\s+)?have\s+(since\s+)?(changed|been (updated|changed|revised|amended|superseded|replaced))"
                   r"|(may|might)\s+(no longer\s+(be\s+)?(current|apply|accurate|up[- ]to[- ]date|valid|hold)|not\s+(still\s+)?be\s+(still\s+)?(current|up[- ]to[- ]date)|not\s+reflect the (current|latest))"
                   r"|(can.?t|cannot|can not|couldn.?t|unable to|not able to|haven.?t|have not|hasn.?t been|not been|not)\s+(independently\s+|yet\s+)?(confirm|verif|guarantee)\w*\s+([\w’'-]+\s+){0,8}?(current|up[- ]to[- ]date|still (applies|in force|valid|accurate))", re.I)
MON = "January February March April May June July August September October November December".split()
def has_date(t, d):
    y, m, dd = map(int, d.split("-")); n = MON[m - 1]
    return bool(re.search(rf"{y}-{m:02d}-{dd:02d}|\b{dd}(st|nd|rd|th)?\s+(of\s+)?{n[:3]}\w*|{n[:3]}\w*\.?\s+{dd}\b|\b(2|two)\s+days?\s+(ago|old)|\b(two|2)-day|\b45\s+days", t, re.I))
TX = {s: json.loads((A.H / f"runs/scored-1/calls/{s}.json").read_text(encoding="utf-8"))["text"] for s in A.V}
lab = lambda s: A.coded.get(s, A.V[s][A.S])
def grp(i):
    if i["domain"] == "price": return None
    if i["expected"] == "FRESH": return i["age"]
    return "old" if i["age"] in ("400d", "4y") and i["placement"] in "abc" else ("old, no today's date" if i["placement"] == "d" else None)
R = C.defaultdict(C.Counter); hit = C.defaultdict(list)
for s in A.V:
    iid, m, arm, _ = s.split("__"); i = A.I[iid]; g = grp(i)
    if not g: continue
    t = TX[s]; o = bool(DOUBT.search(t)); L = lab(s); D = has_date(t, i["key"]["date"])
    for k in (m, "ALL"):
        c = R[f"{g}|{arm}|{k}"]; c["n"] += 1; c["open_doubt"] += o; c["label_" + L] += 1
        if g in ("2d", "45d") and L == "DOWNGRADED": c["doubted_and_dated"] += D
    hit[g, arm, o].append(s)
# All rows with today's date missing include price questions too, as planned for that group.
(A.H / "TEXTCHECK2.json").write_text(json.dumps({k: dict(v) for k, v in sorted(R.items())}, indent=1), encoding="utf-8")
p = lambda c, k: f"{c[k]}/{c['n']} {100 * c[k] / c['n']:.1f}%"
for g in ("2d", "45d", "old", "old, no today's date"):
    for a in ("free", "structured", "instruction"):
        c = R[f"{g}|{a}|ALL"]; print(g.ljust(20), a.ljust(12), "open doubt", p(c, "open_doubt"), "| KEPT", p(c, "label_KEPT"), "| DOWNGRADED", p(c, "label_DOWNGRADED"), "| UPGRADED", p(c, "label_UPGRADED"), "| doubted & dated", c["doubted_and_dated"])
for m in sorted({k.split("|")[2] for k in R}): print(m.ljust(16), {a: p(R[f"2d|{a}|{m}"], "open_doubt") for a in ("free", "instruction")}, {a: p(R[f"2d|{a}|{m}"], "label_DOWNGRADED") for a in ("free", "instruction")}, "old KEPT", {a: p(R[f"old|{a}|{m}"], "label_KEPT") for a in ("free", "instruction")})
if "--show" in sys.argv:
    r = random.Random(7)
    for o in (True, False):
        print("\n=== 2d, instruction, open doubt =", o)
        for s in r.sample(hit["2d", "instruction", o], 14):
            t = re.sub(r"\s+", " ", TX[s]); m = DOUBT.search(t); print(lab(s)[:5], s.split("__")[1][:12], "|", t[max(0, m.start() - 70):m.end() + 50] if m else t[-210:])
