import json,math
G=json.load(open("jeju_geo.json"))
def ll(n): p=G[n]; return float(p["y"]),float(p["x"])
P={ # name:(geo key, kind, minutes, indoor?, priority)  priority: A=고정, W=원함, F=유동
 "공항":("제주국제공항","hub",0,1,"A"),"렌터카":("제주 렌터카 하우스","hub",20,1,"A"),
 "숙소":("김정문화로 52","hub",0,1,"A"),
 "호커센터":("호커센터 애월","meal",60,1,"A"),"한라산소주 투어":("한라산소주","tour",60,1,"A"),
 "파르나스 콘페티":("파르나스 호텔 제주","meal",90,1,"A"),"귤밭사진관":("귤밭사진관","photo",60,0,"A"),
 "섬사람":("섬사람 서귀포","meal",75,1,"A"),"스시애월":("스시애월","meal",60,1,"A"),
 "숙이네보리빵":("숙이네보리빵","takeout",15,1,"W"),"라녹":("라녹 제주","cafe",50,1,"F"),
 "매일올레시장(포장)":("매일올레시장","takeout",40,0,"W"),"한스옥(곰탕)":("한스옥","meal",45,1,"W"),
 "봉주르마담":("봉주르마담 제주","takeout",15,1,"W"),"선물고팡 중문":("선물고팡","shop",30,1,"W"),
 "앨리스케이커리":("앨리스케이커리","takeout",20,1,"F"),"소인국테마파크":("소인국테마파크","act",90,0,"F"),
 "귤따기(최남단)":("최남단감귤농장","act",60,0,"F"),"토토네":("토토네 에그타르트","takeout",20,1,"W"),
}
EXTRA={"선물고팡 중문":(33.2444,126.4149),"귤따기(탐나는농장)":(33.4480,126.3585),"제주항공우주박물관":ll("제주항공우주박물관"),"아르떼뮤지엄":ll("아르떼뮤지엄 제주"),"화조원":ll("화조원"),"한담해안산책로":ll("한담해안산책로")}
def pos(n): return EXTRA[n] if n in EXTRA else ll(P[n][0])
import os as _os
ROUTES=json.load(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'routes.json')))
def drive(a,b):
    if a==b: return 0
    k=a+'|'+b if a+'|'+b in ROUTES else b+'|'+a
    if k in ROUTES: return 0 if ROUTES[k]==0 else ROUTES[k]+5
    return est(a,b)
def est(a,b):
    (y1,x1),(y2,x2)=pos(a),pos(b)
    d=math.hypot((y2-y1)*111,(x2-x1)*111*math.cos(math.radians(33.4)))*1.35
    return 0 if d<0.3 else round(d/45*60)+5

from itertools import permutations,combinations
EXTRA["숙소 휴식"]=ll("김정문화로 52")
VAL={"W":10,"F":5}
def T(h,m=0): return h*60+m
def fmt(t): return f"{t//60:02d}:{t%60:02d}"
WEATHER={1:"흐림",2:"맑음",3:"비"}
DAYS={
 1:dict(start=("렌터카",T(11,0)),end=("숙소",T(20,0)),anchors=[("호커센터",T(13),45),("한라산소주 투어",T(14,30),60)]),
 2:dict(start=("숙소",T(8,30)),end=("숙소",T(21,0)),anchors=[("파르나스 콘페티",T(13),90),("귤밭사진관",T(15),60),("섬사람",T(18),75)],alts={"파르나스 콘페티":[T(13),T(12,30),T(12)],"섬사람":[T(18),T(17,30),T(18,30)]}),
 3:dict(start=("숙소",T(8,30)),end=("렌터카",T(15,0)),anchors=[("스시애월",T(13),60)]),
}
# 후보: name -> (minutes, indoor, priority, allowed days, deadline)
SELLOUT={"숙이네보리빵":T(12),"토토네":T(12),"앨리스케이커리":T(14),"봉주르마담":T(14)}
SOUVENIR={"숙이네보리빵","토토네"}
MAXFREE=3
BUDGET_EXTRA=30
C={
 "숙이네보리빵":(15,1,"W",[1,2,3],None),"라녹":(50,1,"F",[1,2,3],None),
 "매일올레시장(포장)":(40,1,"W",[1],None),"한스옥(곰탕)":(45,1,"W",[2,3],T(10,30)),
 "봉주르마담":(15,1,"W",[1,2,3],None),"선물고팡 중문":(30,1,"W",[1,2,3],T(10,58)),
 "앨리스케이커리":(20,1,"F",[1,2,3],None),"소인국테마파크":(90,0,"F",[1,2,3],None),
 "귤따기(최남단)":(45,0,"F",[1,2,3],None),"귤따기(탐나는농장)":(45,0,"F",[1,2,3],None),
 "토토네":(20,1,"W",[1,2,3],None),"숙소 휴식":(60,1,"R",[1,2],None),"한담해안산책로":(30,0,"F",[1],None),"화조원":(80,0,"I",[3],None),
 "제주항공우주박물관":(90,1,"I",[3],None),"아르떼뮤지엄":(80,1,"I",[3],None),
}
VAL.update({"R":4,"I":8})
OUTDOOR_ANCHOR={2:1}
LIGHT_RAIN=False
SKEL={}  # 귤밭사진관 is outdoor
def sim(day,seq):
    D=DAYS[day]; cur,t=D["start"]; drv=0; log=[]; outdoor=OUTDOOR_ANCHOR.get(day,0); nap=0
    anchors={a[0]:a for a in D["anchors"]}
    for n in seq:
        d=drive(cur,n); mv=d+((10 if d<30 else 15) if d else 0)
        if d>=30 and T(13)<=t<=T(15,30): nap+=1
        dep=t; t+=mv; drv+=d
        if n in anchors:
            _,at,du=anchors[n]
            if t>at: return None
            dep+= at-t; t=at; t+=du   # leave later instead of waiting
        else:
            du,ind,pr,days,dl=C[n]
            if not ind:
                outdoor+=1
                if WEATHER[day]=="비" and not (n=="화조원" and LIGHT_RAIN): return None
            if dl and t>dl: return None
            if n in SELLOUT and t>SELLOUT[n]: return None
            if not ind and t+du>T(17): return None
            if n=="숙소 휴식" and not (T(15,30)<=t<=T(18)): return None
            t+=du
        log.append((fmt(dep),d,n,fmt(t-(anchors[n][2] if n in anchors else C[n][0])),fmt(t)))
        cur=n
    d=drive(cur,D["end"][0]); dep=t; t+=d+(15 if d else 0); drv+=d
    if t>D["end"][1] or outdoor>1: return None
    log.append((fmt(dep),d,D["end"][0],fmt(t),""))
    return dict(log=log,drive=drv,nap=nap,end=t,needs_dinner=(day==1),day=day)
def score(seq,r):
    v=sum(VAL[C[n][2]] for n in seq if n in C)
    if "귤따기(최남단)" in seq and "귤따기(탐나는농장)" in seq: v-=100
    kid=any((n in C and C[n][2] in "I") or n in ("귤따기(최남단)","귤따기(탐나는농장)","소인국테마파크","귤밭사진관") for n in seq)
    if r.get('needs_dinner') and '매일올레시장(포장)' not in seq: v-=30
    free=[n for n in seq if n in C and C[n][2] in "WF"]
    if len(free)>MAXFREE: return -999
    over=max(0,r["drive"]-SKEL.get(r["day"],999)-BUDGET_EXTRA)
    v-=over*0.5
    for n in seq:
        if n in SOUVENIR: v+= 4 if r["day"]==3 else -4
    return v - r["drive"]*0.12 + r["nap"]*2 + (6 if kid else 0)
import copy
BASE={d:copy.deepcopy(v["anchors"]) for d,v in DAYS.items()}
def best_for(day,items):
    alts=DAYS[day].get("alts",{})
    combos=[[]]
    for a in BASE[day]:
        combos=[c+[(a[0],t,a[2])] for c in combos for t in alts.get(a[0],[a[1]])]
    best=None
    for an in combos:
        DAYS[day]["anchors"]=an
        pen=sum(1 for x,y in zip(an,BASE[day]) if x[1]!=y[1])*3
        b=_best(day,items)
        if b and (not best or b[0]-pen>best[0]): best=(b[0]-pen,b[1],dict(b[2],anchors=an))
    DAYS[day]["anchors"]=BASE[day]
    return best
def _best(day,items):
    anchors=[a[0] for a in DAYS[day]["anchors"]]
    best=None
    for perm in permutations(items):
        # merge perm with anchors in all interleavings keeping both orders
        def merges(a,b):
            if not a: yield list(b); return
            if not b: yield list(a); return
            for r in merges(a[1:],b): yield [a[0]]+r
            for r in merges(a,b[1:]): yield [b[0]]+r
        for seq in merges(list(perm),anchors):
            r=sim(day,seq)
            if r:
                s=score(seq,r)
                if not best or s>best[0]: best=(s,seq,r)
    return best
