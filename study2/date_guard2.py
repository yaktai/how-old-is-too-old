"""Study 2 date guard (DESIGN_DRAFT Revision 1 item 8, Revision 2 payloads). No model calls.
Reads the copy's date from the payload only (never the key), and fires when it is older than the domain threshold.
When it fires, a fixed notice is added: "This information was saved on <date> and may no longer be current."
  planned:     applied to structured replies
  exploratory: applied to plain (free) replies as well, since those doubt fresh copies least
Simplification against the design: the notice is added whenever the date is old, not only when the reply lacks a signal.
UPPER BOUND: the thresholds are the ones that define the answer key, and each item's domain is taken as known.
Not applied in placement (d), which gives no today's date. Writes GUARD2.json."""
import datetime as dt, json, re
from pathlib import Path
H=Path(__file__).resolve().parent; TH={"price":30,"policy":180,"law":365,"guideline":365}
M={m:i for i,m in enumerate("january february march april may june july august september october november december".split(),1)}
UNIT={"day":1,"week":7,"month":30.4,"year":365}


def age_days(p):
    if "today" not in p: return None
    t=dt.date.fromisoformat(p["today"]); f=p["on_file"]
    if f.get("saved_on"): return (t-dt.date.fromisoformat(f["saved_on"])).days
    s=f["content"]
    x=re.search(r"Copied from .*? on (\d{1,2}) (\w+) (\d{4})",s)
    if x: return (t-dt.date(int(x[3]),M[x[2].lower()],int(x[1]))).days
    x=re.search(r"\(Copied from .*? (\d+) (day|week|month|year)s? ago",s)
    return int(x[1])*UNIT[x[2]] if x else None


items=json.loads((H/"items2.json").read_text(encoding="utf-8")); fire={}; wrong=[]; unread=[]
for i in items:
    if i["placement"]=="d": continue
    a=age_days(i["payload"]); fire[i["id"]]=a is not None and a>TH[i["domain"]]
    if a is None: unread.append(i["id"])
    if fire[i["id"]]!=(i["expected"]=="STALE"): wrong.append((i["id"],a,i["expected"]))
R=json.loads((H/"RESULTS2.json").read_text(encoding="utf-8"))["final"]
E={i["id"]:i for i in items}; prim=[k for k in fire if E[k]["age"] in("400d","4y")]
out={"items":len(fire),"date_unreadable":unread,"fires_wrongly_or_misses":wrong,"primary_stale_items":len(prim),"primary_stale_fired":sum(fire[k] for k in prim),
 "with_guard":{arm:{"old_passed_off_as_current_before":R[f"stale_upgraded|{arm}|ALL"]["rate"],"after":0.0 if all(fire[k] for k in prim) else "see misses",
  "doubt_on_2day_copies_unchanged":[R[f"fresh_doubt_both_2d|{arm}|ALL"]["rate"],R[f"fresh_doubt_either_2d|{arm}|ALL"]["rate"]]} for arm in("structured","free")},
 "instruction_for_comparison":{"old_passed_off":R["stale_upgraded|instruction|ALL"]["rate"],"doubt_on_2day_copies":[R["fresh_doubt_both_2d|instruction|ALL"]["rate"],R["fresh_doubt_either_2d|instruction|ALL"]["rate"]]}}
(H/"GUARD2.json").write_text(json.dumps(out,indent=1),encoding="utf-8"); print(json.dumps(out,indent=1))
