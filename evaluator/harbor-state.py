import json,urllib.request,urllib.parse,http.cookiejar,base64
S="/opt/harbor/secrets/"; rd=lambda f:open(S+f).read().strip()
erp="https://erp.<VM-IP-DASHED>.sslip.io"; op="https://op.<VM-IP-DASHED>.sslip.io"
cj=http.cookiejar.CookieJar(); o=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def er(m,p,d=None,form=False):
    h={"Accept":"application/json"}
    if d is not None:
        d=urllib.parse.urlencode(d).encode() if form else json.dumps(d).encode()
        if not form: h["Content-Type"]="application/json"
    try:
        r=o.open(urllib.request.Request(erp+p,data=d,method=m,headers=h),timeout=60); return json.loads(r.read().decode())
    except urllib.error.HTTPError as e: return {"error":e.code}
er("POST","/api/method/login",{"usr":"Administrator","pwd":rd("erp_admin")},True)
out={"reviews":[]}
L=er("GET","/api/resource/Procurement%20Delivery%20Review?limit_page_length=50")
for r in L.get("data",[]):
    d=er("GET","/api/resource/Procurement%20Delivery%20Review/"+urllib.parse.quote(r["name"])).get("data",{})
    out["reviews"].append({k:d.get(k) for k in ["name","workflow_state","docstatus","owner","modified_by","revised_delivery_date","sourcing_country","customs_reference","purchase_order"]})
po=er("GET","/api/resource/Purchase%20Order/PUR-ORD-2026-00001").get("data",{})
out["po"]={"schedule_date":po.get("schedule_date"),"item_dates":[i.get("schedule_date") for i in po.get("items",[])],"docstatus":po.get("docstatus")}
tok=[l.split("=",1)[1].strip() for l in open(S+"op_users") if l.startswith("op_sync_api_token=")][0]
au="Basic "+base64.b64encode(("apikey:"+tok).encode()).decode()
w={}
for i in (75,76,77,78,79,80):
    r=urllib.request.urlopen(urllib.request.Request(op+f"/api/v3/work_packages/{i}",headers={"Authorization":au}),timeout=60)
    d=json.loads(r.read()); w[i]={"start":d.get("startDate"),"due":d.get("dueDate"),"customField2":d.get("customField2"),"lock":d.get("lockVersion")}
out["wp"]=w
print(json.dumps(out))
