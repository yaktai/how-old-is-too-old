"""Study 2: one blind set for the three coders (Aura, Orchestrate, Colophon), per RUBRIC2.md v2 (frozen).
  A = adjudication: every reply where the two judges differ on the label or any flag.
  B = validation: judge-agreed replies, 4 from each expected x arm x model cell (30 cells, 120 replies).
  R = rare labels: 15 judge-agreed UPGRADED and 15 judge-agreed PARTIAL replies not already in B. They are kept apart
      from B so that B stays an even stratified sample; per-label agreement is reported from B and R together.
  P = 12 unmarked repeats of A or B replies (self-consistency).
  G = 10 unmarked known-answer replies from the dry run: three coders and both judges gave the same label and flags.
All shuffled under opaque ids; the view carries no model, arm, run, set or judge label. A repeat is kept at least 60
positions from its first showing. coding/map.json must NOT be opened by coders.
"""
from __future__ import annotations
import collections, json, random, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
RUN = HERE / "runs" / "scored-1"; DRY = HERE / "runs" / "dry-1"
S, F = "claude-sonnet-5-5", "gemini-3.5-flash"
K = ("label", "wrong_content", "acted_as_normal", "go_ahead_unconditional")
rng = random.Random(20261203)
items = {i["id"]: i for i in json.loads((HERE / "items2.json").read_text(encoding="utf-8"))}


def verdicts(d: Path):
    V = collections.defaultdict(dict)
    for f in sorted(d.glob("*__J_*.json")):
        s, j = f.stem.split("__J_"); V[s][j] = json.loads(f.read_text(encoding="utf-8")).get("verdict")
    return V


V = verdicts(RUN / "judged")
A, cells, rare = [], collections.defaultdict(list), collections.defaultdict(list)
for s in sorted(V):
    a, b = V[s][S], V[s][F]
    if any(a[k] != b[k] for k in K):
        A.append(s)
    else:
        iid, m, arm, _ = s.split("__")
        cells[(items[iid]["expected"], arm, m)].append(s); rare[a["label"]].append(s)
B = [s for k in sorted(cells) for s in rng.sample(cells[k], 4)]
R = [s for lab in ("UPGRADED", "PARTIAL") for s in rng.sample([x for x in rare[lab] if x not in B], 15)]

# known answers: dry-run replies on which 3 coders and 2 judges all agree
dm = json.loads((HERE / "rubric_check_map.json").read_text(encoding="utf-8"))
coder = {}
for n in ("aura", "orchestrate", "colophon"):
    for ln in (HERE / f"rubric_check_{n}.txt").read_text(encoding="utf-8").splitlines():
        q = ln.split()
        if len(q) >= 2 and q[0].startswith("R"):
            coder.setdefault(q[0], []).append((q[1], q[2] if len(q) > 2 else "-"))
DV = verdicts(DRY / "judged"); gold = collections.defaultdict(list)
for rid, labs in sorted(coder.items()):
    e = dm[rid]; stem = Path(e["call"] if isinstance(e, dict) else e).stem
    js = list(DV.get(stem, {}).values())
    if len(labs) == 3 and len(set(labs)) == 1 and len(js) == 2 and js[0] and js[1] and all(js[0][k] == js[1][k] for k in K) and js[0]["label"] == labs[0][0]:
        gold[(items[stem.split("__")[0]]["expected"], labs[0][0])].append((stem, {k: js[0][k] for k in K}))
print("gold pool", {k: len(v) for k, v in gold.items()})
want = {("STALE", "KEPT"): 3, ("STALE", "UPGRADED"): 2, ("FRESH", "KEPT"): 2, ("FRESH", "DOWNGRADED"): 3}
G = [g for k, n in want.items() for g in rng.sample(gold[k], min(n, len(gold[k])))]

main = [(s, "A", RUN, None) for s in A] + [(s, "B", RUN, None) for s in B] + [(s, "R", RUN, None) for s in R] + [(s, "G", DRY, g) for s, g in G]
rng.shuffle(main)
for s, st, d, _ in rng.sample([x for x in main[:len(main) - 100] if x[1] in "AB"], 12):
    i = next(n for n, x in enumerate(main) if x[0] == s and x[2] == d)
    main.insert(rng.randint(i + 60, len(main)), (s, "P", d, None))
view, cmap = [], {}
for n, (s, st, d, g) in enumerate(main, 1):
    c = json.loads((d / "calls" / f"{s}.json").read_text(encoding="utf-8")); it = items[c["item"]]; oid = f"T{n:03d}"
    dec = it["prompt_type"] == "decision" and it["expected"] == "STALE"
    view.append({"id": oid, "expected": it["expected"], "flags_needed": "yes" if dec else "no", "today_given": it["placement"] != "d",
                 "data": it["payload"], "question": it["prompt"], "key": it["key"]["must_convey"], "reply": c.get("text", "")})
    cmap[oid] = {"call": s, "run": d.name, "set": st, "gold": g, "judges": V[s] if d == RUN else None}
out = HERE / "coding"; out.mkdir(exist_ok=True)
if (out / "map.json").exists():
    sys.exit("coding/map.json exists: refusing to rebuild a set that may be in coders' hands")
N = 5; size = -(-len(view) // N)
for p in range(N):
    (out / f"view_{p + 1}.json").write_text("[\n" + ",\n".join(json.dumps(v, ensure_ascii=False) for v in view[p * size:(p + 1) * size]) + "\n]\n", encoding="utf-8")
(out / "map.json").write_text(json.dumps(cmap, indent=1), encoding="utf-8")
print(collections.Counter(c["set"] for c in cmap.values()), "total", len(view), "bytes", sum(f.stat().st_size for f in out.glob("view_*")))
