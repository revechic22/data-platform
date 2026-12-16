import json, urllib.parse, subprocess
for q in ["VAT number validation","VIES","CNPJ","company registry","business verification","KYB","companies house","GST verification","EIN lookup"]:
    out=subprocess.run(["curl","-s",f"https://api.apify.com/v2/store?search={urllib.parse.quote(q)}&limit=8"],capture_output=True,text=True).stdout
    items=json.loads(out)['data']['items']
    print("==",q)
    for x in sorted(items,key=lambda x:-(x['stats'].get('totalUsers30Days') or 0))[:5]:
        s=x['stats'];print(f"   {s.get('totalUsers30Days'):>5} /30d {s.get('totalUsers'):>6} total | {x['username']}/{x['name']} :: {x['title'][:70]}")
