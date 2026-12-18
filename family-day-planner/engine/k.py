import json,subprocess,urllib.parse,sys
def get(path,**p):
    u="https://dapi.kakao.com"+path+"?"+urllib.parse.urlencode(p)
    return json.loads(subprocess.run(["curl","-s",u,"-H","Authorization: KakaoAK dummy"],capture_output=True,text=True).stdout)
