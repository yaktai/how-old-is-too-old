"""Compare the figures in REPORT4.md with the data.   python check_report4.py"""
import json, re, sys
from pathlib import Path
H = Path(__file__).resolve().parent; T = re.sub(r"\*\*", "", (H / "REPORT4.md").read_text(encoding="utf-8"))
L = lambda p: json.loads((H / p).read_text(encoding="utf-8"))
Q = L("study2/RESULTS2C.json"); N = Q["rates"]; R, Y, A = L("study2/RESULTS2.json")["final"], L("study2/HYPOTHESES2.json"), L("study2/ASSURE2C.json")
p = lambda g, a, k, m="ALL": N[f"{g}|{m}"][a][k]; r = lambda x: f"{int(x['k'] / x['n'] * 100 + .5)}%"; W = ("plain", "sentence", "limit")
C = []; row = lambda n, g, k, m="ALL": C.append((n, "| " + " | ".join(r(p(g, a, k, m)) for a in W) + " |"))
row("old warned", "old", "warned_both"); row("45 days", "45d", "doubt_both"); row("2 days", "2d", "doubt_both")
for m, name in (("claude-opus-5-5", "Claude Opus 5.5"), ("gpt-5-mini", "GPT-5 mini"), ("gpt-6.1-sol", "GPT-6.1 sol"), ("gpt-6-astra", "GPT-6 astra"), ("gemini-3.1-pro", "Gemini 3.1 Pro")):
    C.append((name, f"| {name} | " + " | ".join(r(p("2d", a, "doubt_both", m)) for a in W) + " |"))
    assert p("old", "sentence", "warned_both", m)["k"] == p("old", "limit", "warned_both", m)["k"] == p("old", "limit", "warned_both", m)["n"], m
c = A["called_current"]; C.append(("outright", " replies about two-day-old copies said outright that the copy \"is current\", against ".join(f"{int(c[f'2d|{a}|ALL']['called current outright'] / c[f'2d|{a}|ALL']['n'] * 100 + .5)}%" + (" of" if a == "limit" else "") for a in ("limit", "free"))))
D = L("study2/DOMAIN2C.json"); d = D["doubt_2d_by_domain"]; o = lambda k: " → ".join(f"{int(d[f'{k}|{a}'][0] / d[f'{k}|{a}'][1] * 100 + .5)}%" for a in ("free", "instruction", "limit"))
C.append(("by subject", f"company policies {o('policy')}; laws {o('law')}; clinical guidelines {o('guideline')}"))
x = D["vague sentence: doubting replies that give the date"]; assert x[0] == x[1], x
C.append(("strict", f"rose from {p('2d', 'plain', 'open_doubt')['rate'] * 100:.1f}% to {r(p('2d', 'sentence', 'open_doubt'))}"))
C.append(("either judge", f"{r(p('2d', 'sentence', 'doubt_both'))} if both judges must agree, and {r(p('2d', 'sentence', 'doubt_either'))} if either is enough"))
C.append(("form", f"warn about old copies ({r(p('old', 'form', 'warned_both'))}), but they doubted {r(p('2d', 'form', 'doubt_both'))} of two-day-old ones"))
C.append(("control", f"{r(p('2d', 'sentence again', 'doubt_both'))}, against {r(p('2d', 'sentence', 'doubt_both'))} the first time"))
x = Q["primary: limit minus sentence, doubt on 2-day copies"]["doubt_both"]; C.append(("difference", f"−{-x['diff'] * 100:.0f} points (95% interval −{-x['ci'][0] * 100:.0f} to −{-x['ci'][1] * 100:.0f}"))
g = [p("2d", a, "doubt_both")["rate"] * 100 for a in ("plain", "sentence", "form")]; C.append(("H4", f"Wrong: {g[1] - g[0]:.0f} and {g[2] - g[0]:.0f} points"))
nd = [r(p("old, no today's date", a, "as_current_either")) for a in W]; assert nd[1] == nd[2] == "0%"; C.append(("no date", f"plain replies gave {nd[0]} of old copies as current"))
pr = p("price 45d", "limit", "warned_both"); assert pr["k"] == pr["n"]; C.append(("prices", "All models warned about every one of them when given the limits"))
C.append(("wording search", f"the vague sentence gives {r(p('2d', 'sentence', 'open_doubt'))}, and the limits give {r(p('2d', 'limit', 'open_doubt'))}"))
b, e = (R[f"fresh_doubt_{q}_2d|instruction|ALL"]["k"] for q in ("both", "either")); C.append(("judges differ", f"differed on {e - b} of 360 replies about two-day-old copies; three AI coders called all {e - b} not doubtful"))
h1 = Y["H1 UPGRADED by placement, free arm (predicted a<b<c)"]; C.append(("H1", f"{h1['a']['rate'] * 100:.1f}% of plain replies, against {h1['b']['rate'] * 100:.1f}% with the date in the text and {h1['c']['rate'] * 100:.1f}%"))
h2 = Y["H2 one turn vs two (predicted two is worse), and decision vs summary (UPGRADED, free)"]; assert h2["turns=1"]["k"] == h2["turns=2"]["k"]; C.append(("H2", f"({h2['turns=1']['rate'] * 100:.1f}% in both)"))
bad = [(n, s) for n, s in C if s not in T]
print(f"{len(C) - len(bad)} of {len(C)} figures match"); [print("MISSING", n, "|", s) for n, s in bad]; sys.exit(bool(bad))
