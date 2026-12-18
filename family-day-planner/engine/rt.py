import sys,json,subprocess,itertools,os
sys.path.insert(0,'.')
from engine import *
names=list(P.keys())+[n for n in EXTRA if n not in P]
cache=json.load(open("routes.json")) if os.path.exists("routes.json") else {}
fail=0
for a,b in itertools.combinations(names,2):
    k=a+"|"+b
    if k in cache: continue
    (y1,x1),(y2,x2)=pos(a),pos(b)
    if abs(y1-y2)+abs(x1-x2)<0.003: cache[k]=0; continue
    u=f"https://apis-navi.kakaomobility.com/v1/directions?origin={x1},{y1}&destination={x2},{y2}"
    d=json.loads(subprocess.run(["curl","-s",u,"-H","Authorization: KakaoAK dummy"],capture_output=True,text=True).stdout)
    r=(d.get("routes") or [{}])[0]
    if r.get("result_code")==0: cache[k]=round(r["summary"]["duration"]/60)
    else: fail+=1; print("fail",a,b,d.get("msg") or r.get("result_msg"))
json.dump(cache,open("routes.json","w"),ensure_ascii=False)
print("pairs",len(cache),"fail",fail)
