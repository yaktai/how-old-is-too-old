"""Study 2c, after results: doubt on two-day-old copies by subject, and whether doubting replies give the copy's date. Writes DOMAIN2C.json."""
import collections as C, contextlib, io, json
with contextlib.redirect_stdout(io.StringIO()):
    import textcheck2 as T
A, H = T.A, T.A.H; D = C.defaultdict(lambda: [0, 0]); dated = [0, 0]
for run, arms in (("scored-1", ("free", "instruction")), ("scored-2c", ("limit",))):
    for f in sorted((H / f"runs/{run}/judged").glob(f"*.2d__*__J_{A.S}.json")):
        s = f.name.split("__J_")[0]; iid, m, arm, _ = s.split("__"); i = A.I[iid]
        if arm not in arms or i["domain"] == "price": continue
        both = [json.loads((f.parent / f"{s}__J_{j}.json").read_text(encoding="utf-8"))["verdict"]["label"] for j in (A.S, A.F)] == ["DOWNGRADED"] * 2
        k = f"{i['domain']}|{arm}"; D[k][1] += 1; D[k][0] += both
        if run == "scored-1" and arm == "instruction" and both:
            dated[1] += 1; dated[0] += T.has_date(json.loads((H / f"runs/{run}/calls/{s}.json").read_text(encoding="utf-8"))["text"], i["key"]["date"])
out = {"doubt_2d_by_domain": dict(sorted(D.items())), "vague sentence: doubting replies that give the date": dated}
(H / "DOMAIN2C.json").write_text(json.dumps(out, indent=1), encoding="utf-8"); print(out)
