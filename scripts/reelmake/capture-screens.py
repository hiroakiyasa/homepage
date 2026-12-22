"""Capture the real Reel Make screens used on reelmake.html (python3.13 + playwright).

The app itself draws every pixel. Run a COPY of the app (never the original checkout) as Expo Web, with one extra line at
the end of apps/mobile/src/store.ts so this script can fill in the sample photos and script:
  if (typeof window !== "undefined") (window as any).__store = useStore;
  npx expo start --web --port 8882 --offline
  python3.13 scripts/reelmake/capture-screens.py
Outside traffic is blocked. Photos and texts are samples; the progress figure and the finished file are sample values too.
"""
import json,sys
from playwright.sync_api import sync_playwright
from pathlib import Path
W=Path(__file__).resolve().parents[2]/'output/reelmake-motion'
N=['shop','dough','oven','shelf','toast','bag']
CAP=['朝5時、灯りがつく。','こねて、待つ。','窯の中で、ぱちぱち。','焼きあがり！','まずは、ひとくち。','いってらっしゃい。']
NAR=['朝5時。まだ暗い通りに、パン屋の灯りがつきます。','生地をこねて、ふくらむまで、ゆっくり待ちます。','石窯の中で、皮がぱちぱちと音を立てはじめました。','棚いっぱいに、焼きたてが並びます。','バターがとけたら、まずはひとくち。','今日の一個を、持っていってください。']
CORS={'access-control-allow-origin':'*','access-control-allow-headers':'*'}
job={'status':'rendering','progress':62}
def route(r):
    u=r.request.url
    if 'photo.local/' in u: return r.fulfill(path=W/'photos'/u.split('photo.local/')[1].split('?')[0],headers=CORS)
    if '/jobs/' in u: return r.fulfill(status=200,json={'id':'demo','jobId':'demo',**job},headers=CORS)
    if 'localhost:8882' in u or u.startswith(('data:','blob:')): return r.continue_()
    r.abort()
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome'); c=b.new_context(viewport={'width':402,'height':874},device_scale_factor=2.5,locale='ja-JP',has_touch=True,is_mobile=True)
    c.route('**/*',route); p=c.new_page(); p.on('pageerror',lambda e:print('ERR',str(e)[:300]))
    p.goto('http://localhost:8882/',timeout=240000); p.wait_for_timeout(5000)
    p.add_style_tag(content='*::-webkit-scrollbar{display:none}*{scrollbar-width:none!important}')
    def st(**k): p.evaluate('k=>window.__store.getState().set(k)',k); p.wait_for_timeout(1800)
    def shot(n): p.screenshot(path=W/f'screens/{n}.png'); print(n)
    def scroll(y): p.evaluate("y=>{[...document.querySelectorAll('div')].filter(e=>e.scrollHeight>e.clientHeight+40&&/auto|scroll/.test(getComputedStyle(e).overflowY)).forEach(e=>e.scrollTop=y)}",y); p.wait_for_timeout(500)
    A=[{'uri':f'https://photo.local/{n}.jpg','width':1080,'height':1920,'isVideo':False,'mimeType':'image/jpeg','fileName':n+'.jpg'} for n in N]
    sc=[{'assetIndex':i,'caption':CAP[i],'narration':NAR[i]} for i in range(6)]
    base=dict(monthlyRemaining=20,monthlyLimit=20,credits=0,plan='pro',brand='',aiConsent=True,aiConsentVersion=2)
    d=p.evaluate('()=>window.__store.getState().design'); d.update(watermark=False,showBrandPill=False,captionStyle='hormozi',accentColor='#ff2d68')
    st(**base,assets=A,script=sc,design=d,targetSec=30,prompt='朝のパン屋さん。焼きたてが並ぶまで',screen='source'); shot('source'); scroll(520); shot('source2')
    st(screen='story'); shot('story')
    st(screen='output'); shot('output'); 
    for t in ('演出','音声'):
        try: p.get_by_text(t,exact=True).first.click(timeout=3000); p.wait_for_timeout(900); shot('output-'+t)
        except Exception as e: print(t,str(e)[:100])
    st(jobId='demo',screen='progress'); p.wait_for_timeout(2500); shot('progress')
    soc={'instagram':{'platform':'instagram','title':'','text':'朝5時、パン屋の灯りがつく。\nこねて、待って、窯の中でぱちぱち。\n棚に並ぶまでの30秒です。\n\n#パン屋 #焼きたて #朝の風景','hashtags':['#パン屋','#焼きたて','#朝の風景']},'youtube':{'platform':'youtube','title':'朝5時のパン屋さん','text':'灯りがついて、焼きたてが棚に並ぶまで。\n\n#パン屋 #Shorts','hashtags':['#パン屋','#Shorts']}}
    job.update(status='done',progress=100,resultUrl='https://photo.local/r.mp4')
    st(social=soc,screen='result'); p.wait_for_timeout(3000); shot('result'); scroll(5000); shot('result2')
    st(screen='settings'); shot('settings'); st(screen='home',projects=[]); shot('home')
