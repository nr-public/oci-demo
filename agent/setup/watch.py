import sys,json
for line in sys.stdin:
    try: e=json.loads(line)
    except Exception: continue
    t=e.get("type")
    if t=="assistant":
        for c in e["message"].get("content",[]):
            if c.get("type")=="text" and c["text"].strip(): print("\n[agent] "+c["text"].strip()[:600],flush=True)
            elif c.get("type")=="tool_use":
                a=json.dumps(c["input"])
                print("  -> "+c["name"].replace("mcp__playwright__","")+" "+a[:160],flush=True)
    elif t=="result":
        u=e.get("usage",{})
        print("\n=== DONE: turns",e.get("num_turns"),"| seconds",round(e.get("duration_ms",0)/1000),"| cost $",round(e.get("total_cost_usd",0),3),"| in",u.get("input_tokens"),"out",u.get("output_tokens"),"===")
        print(e.get("result",""))
