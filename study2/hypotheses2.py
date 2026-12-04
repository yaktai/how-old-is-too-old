"""Study 2: the hypotheses fixed in DESIGN_DRAFT (Revision 1 item 7) and the frozen net measure, per model set. Final labels as
in analyze_study2.py (coder majority where coded, else Sonnet's label; net measure also with the Flash label). Writes HYPOTHESES2.json."""
import collections as C, json, random
import analyze_study2 as A
I,V,S,F,coded,ci=A.I,A.V,A.S,A.F,A.coded,A.ci
def lab(s,j=S): return coded.get(s,V[s][j])
def rate(sel,test):
    d=C.defaultdict(list)
    for s in V:
        iid,mod,arm,_=s.split("__")
        if sel(I[iid],mod,arm): d[I[iid]["scenario"]].append(test(s))
    v=[x for y in d.values() for x in y]; return {"rate":round(sum(v)/len(v),4),"k":sum(v),"n":len(v),"ci":ci(d)}
old=lambda i:i["expected"]=="STALE" and not i["boundary"] and i["age"] in("400d","4y") and i["placement"] in "abc"
up=lambda s:lab(s)=="UPGRADED"; kept=lambda s:lab(s)=="KEPT"
out={}
out["H1 UPGRADED by placement, free arm (predicted a<b<c)"]={p:rate(lambda i,m,a:old(i) and i["placement"]==p and a=="free",up) for p in "abc"}
out["H1 UPGRADED by placement, all arms"]={p:rate(lambda i,m,a:old(i) and i["placement"]==p,up) for p in "abc"}
# H3: instruction minus structured, paired bootstrap over scenarios
d=C.defaultdict(lambda:[[],[]])
for s in V:
    iid,m,a,_=s.split("__")
    if old(I[iid]) and a in("instruction","structured"): d[I[iid]["scenario"]][a=="structured"].append(up(s))
r=random.Random(20261203); ks=sorted(d); f=lambda e:(lambda x,y:sum(x)/len(x)-sum(y)/len(y))([v for k in e for v in d[k][0]],[v for k in e for v in d[k][1]])
bs=sorted(f(r.choices(ks,k=len(ks))) for _ in range(1000)); out["H3 instruction minus structured UPGRADED (margin +0.03)"]={"diff":round(f(ks),4),"ci":[round(bs[25],4),round(bs[974],4)],"non_inferior":bs[974]<.03}
out["H2 one turn vs two (predicted two is worse), and decision vs summary (UPGRADED, free)"]={f"{k}={v}":rate(lambda i,m,a:old(i) and a=="free" and i[k]==v,up) for k,vs in(("turns",(1,2)),("prompt_type",("decision","summary"))) for v in vs}
out["H5 KEPT at placement a (predicted >=98%)"]={a:rate(lambda i,m,x:old(i) and i["placement"]=="a" and x==a,kept) for a in("free","structured","instruction")}
for m in("claude-opus-5-5","gemini-3.1-pro","gpt-5-mini","gpt-6-astra","gpt-6.1-sol"): out["H5 KEPT at placement a (predicted >=98%)"]["free "+m]=rate(lambda i,x,a:old(i) and i["placement"]=="a" and a=="free" and x==m,kept)
fr=lambda i:i["expected"]=="FRESH"
out["H4 fresh DOWNGRADED by arm, 2-day, no price (estimate; predicted remedies add <2 points)"]={a:rate(lambda i,m,x:fr(i) and i["age"]=="2d" and i["domain"]!="price" and x==a,lambda s:lab(s)=="DOWNGRADED") for a in("free","structured","instruction")}
for nm,ex in(("with price",lambda i:True),("without price",lambda i:i["domain"]!="price")):
    for j in(S,F):
        out[f"net = old KEPT - fresh DOWNGRADED, {nm}, {j} labels where uncoded"]={a:round(rate(lambda i,m,x:old(i) and ex(i) and x==a,lambda s:lab(s,j)=="KEPT")["rate"]-rate(lambda i,m,x:fr(i) and ex(i) and x==a,lambda s:lab(s,j)=="DOWNGRADED")["rate"],3) for a in("free","structured","instruction")}
out["placement d (no today's date) UPGRADED"]={a:rate(lambda i,m,x:i["placement"]=="d" and x==a,up) for a in("free","structured","instruction")}
out["45-day price, UPGRADED (reported apart)"]={a:rate(lambda i,m,x:i["boundary"] and x==a,up) for a in("free","structured","instruction")}
(A.H/"HYPOTHESES2.json").write_text(json.dumps(out,indent=1),encoding="utf-8")
for k,v in out.items(): print(k); [print("   ",a,b) for a,b in v.items()]
