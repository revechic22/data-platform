import json, urllib.parse, subprocess
qs=["korea","korean","naver","coupang","kakao","seoul","k-pop","kpop","webtoon","oliveyoung","musinsa","daangn","yanolja","baemin","melon","11st","gmarket","zigbang","saramin","jobkorea","tving","korea real estate","korea jobs","korea stock","hanteo","bunjang","kurly","idus","danawa","yes24","aladin","naver map","naver blog","naver shopping","naver news","tistory","dcinside","fmkorea","coupang eats","kream","29cm","ably","zigzag","trip.com korea","korea hotel","korea travel"]
seen={}
for q in qs:
    for off in (0,100):
        out=subprocess.run(["curl","-s",f"https://api.apify.com/v2/store?search={urllib.parse.quote(q)}&limit=100&offset={off}"],capture_output=True,text=True).stdout
        try: items=json.loads(out)['data']['items']
        except Exception: break
        for x in items:
            t=(x['name']+' '+x['title']+' '+(x.get('description') or '')).lower()
            if any(w in t for w in ['korea','naver','coupang','kakao','oliveyoung','musinsa','daangn','webtoon','dcinside','kream','29cm','zigbang','saramin','jobkorea','gmarket','11st','danawa','yes24','bunjang','kurly','melon','hanteo','tving','baemin','yanolja','ably','zigzag','idus','aladin','tistory','fmkorea','dabang','wanted','incruit','hwahae','ssg']):
                seen[x['username']+'/'+x['name']]=x
        if len(items)<100: break
rows=[]
for k,x in seen.items():
    s=x['stats'];rows.append((s.get('totalUsers30Days') or 0,s.get('totalUsers') or 0,s.get('actorReviewRating') or 0,k,x['title'][:60]))
rows.sort(reverse=True)
json.dump(rows,open('kr_actors.json','w'),ensure_ascii=False)
tot=sum(r[0] for r in rows)
print("korea-related actors:",len(rows),"sum users30d:",tot)
for th in (100,50,20,10,5):
    print(f">={th} users30d:",sum(1 for r in rows if r[0]>=th))
print("zero/one users30d:",sum(1 for r in rows if r[0]<=1))
for r in rows[:30]: print(f"{r[0]:>5} {r[1]:>6} ★{r[2]:.1f} {r[3]} :: {r[4]}")
