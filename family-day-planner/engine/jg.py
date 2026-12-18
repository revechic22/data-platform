import json
from k import get
names=["제주국제공항","김정문화로 52","호커센터 애월","한라산소주","파르나스 호텔 제주","귤밭사진관","섬사람 서귀포","스시애월","숙이네보리빵","라녹 제주","매일올레시장","정방동공영주차장","한스옥","봉주르마담 제주","선물고팡","앨리스케이커리","소인국테마파크","탐나는농장 애월","최남단감귤농장","토토네 에그타르트","한담해안산책로","화조원","아르떼뮤지엄 제주","제주항공우주박물관","K아일랜드 제주","강정동 알뜰 초원주유소","제주 렌터카 하우스"]
out={}
for n in names:
    ep="/v2/local/search/address.json" if n.startswith("김정문화로") else "/v2/local/search/keyword.json"
    d=get(ep,query=n,size=3).get("documents",[])
    if not d: print("NONE",n); continue
    for i,p in enumerate(d[:3]):
        print(("*" if i==0 else " "),n,"=>",p.get("place_name",p.get("address_name")),"|",p.get("category_name","")[-20:],"|",p.get("address_name"),p["y"][:7],p["x"][:8])
    out[n]=d[0]
json.dump(out,open("jeju_geo.json","w"),ensure_ascii=False)
