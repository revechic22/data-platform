import sys,itertools,json
sys.path.insert(0,'.')
from engine import *
tops={}
for day in (1,2,3):
    items=[n for n,c in C.items() if day in c[3] and not (WEATHER[day]=="비" and not c[1])]
    res=[]
    for k in range(0,6):
        for sub in itertools.combinations(items,k):
            b=best_for(day,sub)
            if b: res.append((b[0],frozenset(sub),b))
    res.sort(key=lambda x:-x[0]); tops[day]=res[:60]
    print("day",day,"candidates",len(items),"feasible",len(res),"best",round(res[0][0],1))
best=None
for a in tops[1]:
    for b in tops[2]:
        if a[1]&b[1]: continue
        for c in tops[3]:
            if (a[1]|b[1])&c[1]: continue
            u=a[1]|b[1]|c[1]
            if "귤따기(최남단)" in u and "귤따기(탐나는농장)" in u: continue
            tot=a[0]+b[0]+c[0]
            if not best or tot>best[0]: best=(tot,a,b,c)
for day,x in zip((1,2,3),best[1:]):
    s,sub,(sc,seq,r)=x
    ch=[f"{a[0]} {fmt(a[1])}" for a,b0 in zip(r["anchors"],BASE[day]) if a[1]!=b0[1]]
    print(f"\n=== {day}일차 ({WEATHER[day]}) 운전 약 {r['drive']}분", "예약변경:"+",".join(ch) if ch else "")
    for dep,d,n,arr,end in r["log"]: print(f"  {dep} 출발 →({d}분) {n}  {arr}{'–'+end if end else ''}")
json.dump({d:x[2][1] for d,x in zip((1,2,3),best[1:])},open("best.json","w"),ensure_ascii=False)
