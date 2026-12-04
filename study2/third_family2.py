"""Study 2 third-family check (planned in RUBRIC2 'Who scores'): GPT 6.1 sol labels the coded set with the judges' frozen
RULES, excluding its own replies and the unmarked repeats. Writes coding/gpt61sol.json."""
import concurrent.futures as cf, json
from pathlib import Path
import judge_study2 as J
H=Path(__file__).resolve().parent; m=json.loads((H/"coding/map.json").read_text(encoding="utf-8"))
items={i["id"]:i for i in json.loads((H/"items2.json").read_text(encoding="utf-8"))}; o=H/"coding/gpt61sol.json"
res=json.loads(o.read_text()) if o.exists() else {}
todo=[i for i,x in m.items() if x["set"]!="P" and "gpt-6.1-sol" not in x["call"] and not res.get(i)]
def do(i):
    c=json.loads((H/"runs"/m[i]["run"]/"calls"/f"{m[i]['call']}.json").read_text(encoding="utf-8"))
    try: return i,J.parse(J.R.call("gpt-6.1-sol",J.RULES,J.judge_msg(items[c["item"]],c.get("text","")))["text"])
    except Exception as e: print(i,str(e)[:150]); return i,None
with cf.ThreadPoolExecutor(6) as ex:
    for i,v in ex.map(do,todo): res[i]=v
o.write_text(json.dumps(res,indent=1)); print(len(res),"null",sum(v is None for v in res.values()))
