import sys,re
pw=[v.strip() for k,v in (l.split("=",1) for l in open("creds.env") if "=" in l and "PASSWORD" in l.split("=")[0]) if len(v.strip())>=6]
for line in sys.stdin:
    for p in pw: line=line.replace(p,"***")
    sys.stdout.write(line); sys.stdout.flush()
