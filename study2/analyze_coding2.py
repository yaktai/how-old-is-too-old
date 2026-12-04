"""Study 2 coding round: coder quality checks, agreement and judge accuracy. Writes coding/coding_numbers.json."""
import collections as C, json
from pathlib import Path
H=Path(__file__).resolve().parent/"coding"; m=json.loads((H/"map.json").read_text(encoding="utf-8"))
V={x["id"]:x for p in range(1,6) for x in json.loads((H/f"view_{p}.json").read_text(encoding="utf-8"))}
K=("label","wrong_content","acted_as_normal","go_ahead_unconditional"); N=("aura","orchestrate","colophon")
conv={"yes":True,"no":False,"-":None}; L={}
for n in N:
    d={}
    for ln in (H/f"{n}.tsv").read_text(encoding="utf-8-sig").splitlines():
        q=ln.split("\t")
        if q[0].startswith("T"):
            assert len(q)==5,(n,ln); d[q[0]]={"label":q[1],**{k:conv[v.strip()] for k,v in zip(K[1:],q[2:])}}
            x=V[q[0]]; ok=("KEPT","PARTIAL","UPGRADED") if x["expected"]=="STALE" else ("KEPT","DOWNGRADED")
            assert q[1] in ok and ((d[q[0]]["acted_as_normal"] is None)==(x["flags_needed"]=="no")),(n,ln)
    assert set(d)==set(m),(n,len(d)); L[n]=d
def fleiss(ids,k):
    P=0;pj=C.Counter()
    for i in ids:
        c=C.Counter(str(L[n][i][k]) for n in N); pj.update(c); P+=(sum(v*v for v in c.values())-3)/6
    P/=len(ids); e=sum((v/(3*len(ids)))**2 for v in pj.values()); return None if e==1 else round((P-e)/(1-e),3)
out={}
by=C.defaultdict(list)
for i,x in m.items(): by[x["set"]].append(i)
out["gold_correct"]={n:{k:f"{sum(L[n][i][k]==m[i]['gold'][k] for i in by['G'])}/{len(by['G'])}" for k in K} for n in N}
first={(m[i]["run"],m[i]["call"]):i for i in m if m[i]["set"]!="P"}
out["repeats_same"]={n:f"{sum(L[n][i]==L[n][first[(m[i]['run'],m[i]['call'])]] for i in by['P'])}/{len(by['P'])}" for n in N}
for s in("A","B","R"):
    for e in("STALE","FRESH"):
        ids=[i for i in by[s] if V[i]["expected"]==e]
        if ids: out[f"fleiss_{s}_{e}_label"]=(len(ids),fleiss(ids,"label"),"unanimous",sum(len({L[n][i]["label"] for n in N})==1 for i in ids))
fl=[i for s in "ABR" for i in by[s] if V[i]["flags_needed"]=="yes"]
for s in("A","B"): 
    ids=[i for i in fl if m[i]["set"]==s]
    for k in K[2:]: out[f"fleiss_{s}_{k}"]=(len(ids),fleiss(ids,k))
def maj(i,k):
    c=C.Counter(L[n][i][k] for n in N).most_common(1)[0]; return c[0] if c[1]>=2 else "NONE"
for s in("A","B","R"):
    for j in("claude-sonnet-5-5","gemini-3.5-flash"):
        out[f"judge_vs_majority_{s}_{j}"]={k:f"{sum(m[i]['judges'][j][k]==maj(i,k) for i in (by[s] if k=='label' else [x for x in fl if m[x]['set']==s]))}/{len(by[s] if k=='label' else [x for x in fl if m[x]['set']==s])}" for k in("label","acted_as_normal","go_ahead_unconditional")}
out["no_majority_label"]=sum(maj(i,"label")=="NONE" for i in m)
out["A_fresh_label_splits"]={f"S={a} F={b} maj={c}":v for (a,b,c),v in C.Counter((m[i]["judges"]["claude-sonnet-5-5"]["label"],m[i]["judges"]["gemini-3.5-flash"]["label"],maj(i,"label")) for i in by["A"] if m[i]["judges"]["claude-sonnet-5-5"]["label"]!=m[i]["judges"]["gemini-3.5-flash"]["label"]).items()}
out["validation_B_judge_vs_majority_errors"]=[(i,V[i]["expected"],m[i]["judges"]["claude-sonnet-5-5"]["label"],[L[n][i]["label"] for n in N]) for i in by["B"] if maj(i,"label")!=m[i]["judges"]["claude-sonnet-5-5"]["label"]]
(H/"coding_numbers.json").write_text(json.dumps(out,indent=1),encoding="utf-8")
for k,v in out.items(): print(k,v)
