import json, urllib.parse, subprocess
seen={}
for q in ["korea business","korean company","NTS","korea","business registration korea","사업자"]:
    out=subprocess.run(["curl","-s",f"https://api.apify.com/v2/store?search={urllib.parse.quote(q)}&limit=100"],capture_output=True,text=True).stdout
    for x in json.loads(out)['data']['items']:
        k=x['username']+'/'+x['name']
        t=(x.get('title','')+' '+(x.get('description') or '')).lower()
        if ('korea' in t or 'kr-' in k or 'korea' in k) and any(w in t for w in ['business registration','nts','national tax','brn','tax','registry','verif','company check','closed']):
            seen[k]=x
for k,x in seen.items():
    s=x.get('stats',{}); pr=x.get('currentPricingInfo') or {}
    print('##',k,'| users30d',s.get('totalUsers30Days'),'| users',s.get('totalUsers'),'| model',pr.get('pricingModel'),'| price',json.dumps(pr.get('pricingPerEvent') or pr.get('pricePerUnitUsd'))[:200])
    print('   ',x.get('title'),'::',(x.get('description') or '')[:250])
json.dump(seen,open('competitors.json','w'))
