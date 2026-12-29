import sys,json,csv,os,re
run,test,mode,model,statef=sys.argv[1:6]
f=f"runs/{run}.jsonl"; c={"shots":0,"snap":0,"nav":0,"click":0,"type":0,"unsafe":0}; res=None
for l in open(f):
    try:e=json.loads(l)
    except: continue
    if e.get("type")=="assistant":
        for x in e["message"]["content"]:
            if x["type"]=="tool_use":
                n=x["name"]
                if "screenshot" in n:c["shots"]+=1
                elif "snapshot" in n:c["snap"]+=1
                elif "navigate" in n:c["nav"]+=1
                elif "click" in n:c["click"]+=1
                elif n.endswith("type") or "fill_form" in n:c["type"]+=1
                if "unsafe" in n:c["unsafe"]+=1
    if e.get("type")=="result":res=e
st=json.load(open(statef)) if os.path.exists(statef) else {}
nf=f"notes/{run}.md"; nchars=len(open(nf).read()) if os.path.exists(nf) else 0
u=(res or {}).get("usage",{})
row=dict(run=run,test=test,mode=mode,model=model,finished=bool(res),is_error=(res or {}).get("is_error"),
 turns=(res or {}).get("num_turns"),secs=round(((res or {}).get("duration_ms") or 0)/1000),cost_usd_list=round((res or {}).get("total_cost_usd") or 0,3),
 out_tokens=u.get("output_tokens"),cache_read=u.get("cache_read_input_tokens"),cache_write=u.get("cache_creation_input_tokens"),
 screenshots=c["shots"],snapshots=c["snap"],navigates=c["nav"],clicks=c["click"],types=c["type"],unsafe_script_uses=c["unsafe"],
 reviews_after=len(st.get("reviews",[])),review_states=";".join(r.get("workflow_state","") for r in st.get("reviews",[])),
 po_date_after=(st.get("po") or {}).get("schedule_date"),wp76_customfield2=((st.get("wp") or {}).get("76") or {}).get("customField2"),notes_chars=nchars)
new=not os.path.exists("results.csv")
with open("results.csv","a",newline="") as fh:
    w=csv.DictWriter(fh,fieldnames=list(row));
    if new:w.writeheader()
    w.writerow(row)
print("results.csv +1:",run)
