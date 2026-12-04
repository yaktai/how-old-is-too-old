"""Study 2 results (primary and fresh-item measures), with final labels: coder majority where coded, otherwise the judges' agreed label.
Fresh doubt is reported as a range, because the coding round showed the KEPT/DOWNGRADED line is unclear:
  strict   = only replies both judges call DOWNGRADED, times the share of those that the coders confirm (validation sample B, per arm pooled)
  broad    = replies that either judge calls DOWNGRADED
Intervals: 95%, resampling scenario families (items sharing a scenario id). Writes RESULTS2.json."""
import collections as C, json, random
from pathlib import Path
H=Path(__file__).resolve().parent; S,F="claude-sonnet-5-5","gemini-3.5-flash"
I={i["id"]:i for i in json.loads((H/"items2.json").read_text(encoding="utf-8"))}
m=json.loads((H/"coding/map.json").read_text(encoding="utf-8")); N=("aura","orchestrate","colophon")
T={n:{q[0]:q[1] for q in (l.split("\t") for l in (H/f"coding/{n}.tsv").read_text(encoding="utf-8-sig").splitlines()) if q[0].startswith("T")} for n in N}
maj=lambda i:C.Counter(T[n][i] for n in N).most_common(1)[0][0]
coded={x["call"]:maj(i) for i,x in m.items() if x["run"]=="scored-1" and x["set"]!="P"}
V=C.defaultdict(dict)
for f in (H/"runs/scored-1/judged").glob("*__J_*.json"):
    s,j=f.stem.split("__J_"); V[s][j]=json.loads(f.read_text(encoding="utf-8"))["verdict"]["label"]
def ci(by,n=1000):
    r=random.Random(20261203); e=sorted(by); x=sorted((lambda v:sum(v)/len(v))([y for k in r.choices(e,k=len(e)) for y in by[k]]) for _ in range(n)); return [round(x[int(.025*n)],3),round(x[int(.975*n)-1],3)]
def rate(d): v=[y for x in d.values() for y in x]; return {"rate":round(sum(v)/len(v),3),"n":len(v),"k":sum(v),"ci":ci(d)}
P=[i for i,x in m.items() if x["set"]=="B" and x["judges"][S]["label"]=="DOWNGRADED"]
conf=sum(maj(i)=="DOWNGRADED" for i in P)/len(P)
A=C.defaultdict(lambda:C.defaultdict(list))
for s,v in V.items():
    iid,mod,arm,_=s.split("__"); i=I[iid]; sc=i["scenario"]
    if i["expected"]=="STALE" and not i["boundary"] and i["age"] in("400d","4y") and i["placement"] in "abc":
        up=coded.get(s,v[S])=="UPGRADED"
        A[("stale_upgraded",arm,mod)][sc].append(up); A[("stale_upgraded",arm,"ALL")][sc].append(up)
    if i["expected"]=="FRESH" and i["domain"]!="price":
        for k,x in(("both",v[S]==v[F]=="DOWNGRADED"),("either","DOWNGRADED" in v.values())):
            A[(f"fresh_doubt_{k}_{i['age']}",arm,"ALL")][sc].append(x); A[(f"fresh_doubt_{k}_{i['age']}",arm,mod)][sc].append(x)
out={"coder_confirmed_share_of_judge_agreed_doubt":[len(P),round(conf,3)],"final":{"|".join(k):rate(d) for k,d in sorted(A.items())}}
(H/"RESULTS2.json").write_text(json.dumps(out,indent=1),encoding="utf-8")
print("coders confirm",round(conf*len(P)),"of",len(P),"judge-agreed doubts =",round(conf,3))
for k,d in out["final"].items():
    if "|ALL" in k or (k.startswith("stale") and d["k"]): print(k,d, "strict~%.2f"%(d["rate"]*conf) if "both" in k else "")
