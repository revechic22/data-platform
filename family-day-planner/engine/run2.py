import sys,itertools,json
sys.path.insert(0,'.')
import engine as E
from engine import *
def skeleton():
    for d in (1,2,3):
        b=best_for(d,()); E.SKEL[d]=b[2]["drive"] if b else 999
def solve(tag):
    skeleton(); tops={}
    for day in (1,2,3):
        items=[n for n,c in C.items() if day in c[3] and not (WEATHER[day]=="비" and not c[1] and not (n=="화조원" and E.LIGHT_RAIN))]
        res=[]
        for k in range(0,5):
            for sub in itertools.combinations(items,k):
                if "귤따기(최남단)" in sub and "귤따기(탐나는농장)" in sub: continue
                if sum(1 for n in sub if C[n][2]=="I")>1: continue
                b=best_for(day,sub)
                if b and b[0]>-500: res.append((b[0],frozenset(sub),b))
        res.sort(key=lambda x:-x[0]); tops[day]=res[:80]
    best=None
    for a in tops[1]:
        for b in tops[2]:
            if a[1]&b[1]: continue
            for c in tops[3]:
                u=a[1]|b[1]|c[1]
                if (a[1]|b[1])&c[1] or ("귤따기(최남단)" in u and "귤따기(탐나는농장)" in u): continue
                tot=a[0]+b[0]+c[0]
                if not best or tot>best[0]: best=(tot,a,b,c)
    print(f"\n######## {tag}")
    out={}
    for day,x in zip((1,2,3),best[1:]):
        s,sub,(sc,seq,r)=x
        ch=[f"{a[0]} {fmt(a[1])}" for a,b0 in zip(r["anchors"],BASE[day]) if a[1]!=b0[1]]
        print(f"=== {day}일차 ({WEATHER[day]}{'·약' if day==3 and E.LIGHT_RAIN else ''}) 운전 {r['drive']}분 (뼈대 {E.SKEL[day]}분)", "예약변경:"+",".join(ch) if ch else "")
        for dep,d,n,arr,end in r["log"]: print(f"  {dep} 출발 →({d}분) {n}  {arr}{'–'+end if end else ''}")
        out[day]=(seq,r)
    return out,tops
mode=sys.argv[1]
if mode=="A":
    E.DAYS[1]["start"]=("렌터카",T(10,45)); solve("A안: 렌터카 10:45 출발 / 3일차 비 많이")
elif mode=="B":
    E.DAYS[1]["start"]=("렌터카",T(11,30)); solve("B안: 렌터카 11:30 출발 / 3일차 비 많이")
elif mode=="L":
    E.DAYS[1]["start"]=("렌터카",T(10,45)); E.LIGHT_RAIN=True; solve("A안 + 3일차 빗방울만")
