import json,urllib.request,urllib.parse,http.cookiejar,base64,re,sys
S="/opt/harbor/secrets/"
rd=lambda f:open(S+f).read().strip()
erp="https://erp.<VM-IP-DASHED>.sslip.io"; op="https://op.<VM-IP-DASHED>.sslip.io"
cj=http.cookiejar.CookieJar(); o=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def er(m,path,data=None,form=False):
    h={"Accept":"application/json"}
    if data is not None:
        if form: data=urllib.parse.urlencode(data).encode()
        else: data=json.dumps(data).encode(); h["Content-Type"]="application/json"
    try:
        r=o.open(urllib.request.Request(erp+path,data=data,method=m,headers=h),timeout=60); return r.status,r.read().decode()
    except urllib.error.HTTPError as e: return e.code,e.read().decode()[:200]
print("login",er("POST","/api/method/login",{"usr":"Administrator","pwd":rd("erp_admin")},True)[0])
s,b=er("GET","/api/resource/Procurement%20Delivery%20Review?fields="+urllib.parse.quote('["name","workflow_state","docstatus"]')+"&limit_page_length=50")
rows=json.loads(b)["data"]; print("found",[(r["name"],r["workflow_state"],r["docstatus"]) for r in rows])
for r in rows:
    n=urllib.parse.quote(r["name"])
    if r["docstatus"]==1:
        print(r["name"],"cancel",er("POST","/api/method/frappe.client.cancel",{"doctype":"Procurement Delivery Review","name":r["name"]})[0])
    print(r["name"],"delete",er("DELETE","/api/resource/Procurement%20Delivery%20Review/"+n)[0])
s,b=er("GET","/api/resource/Procurement%20Delivery%20Review?limit_page_length=50"); print("remaining",json.loads(b)["data"])
tok=[l.split("=",1)[1].strip() for l in open(S+"op_users") if l.startswith("op_sync_api_token=")][0]
au="Basic "+base64.b64encode(("apikey:"+tok).encode()).decode()
def opr(m,p,d=None):
    h={"Authorization":au,"Content-Type":"application/json"}
    try:
        r=urllib.request.urlopen(urllib.request.Request(op+p,data=json.dumps(d).encode() if d is not None else None,method=m,headers=h),timeout=60); return r.status,json.loads(r.read())
    except urllib.error.HTTPError as e: return e.code,e.read().decode()[:200]
s,w=opr("GET","/api/v3/work_packages/76"); print("WP76 before",s,w.get("customField2"),w["lockVersion"],w["startDate"],w["dueDate"])
if w.get("customField2") is not None:
    s,w2=opr("PATCH","/api/v3/work_packages/76",{"lockVersion":w["lockVersion"],"customField2":None}); print("patch",s)
s,w=opr("GET","/api/v3/work_packages/76"); print("WP76 after",w.get("customField2"),w["lockVersion"],w["startDate"],w["dueDate"])
s,b=er("GET","/api/resource/Purchase%20Order/PUR-ORD-2026-00001?fields=%5B%22name%22%5D"); print("PO still exists",s)
