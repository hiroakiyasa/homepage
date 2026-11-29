#!/usr/bin/env python3
"""Generate real localized Buddy Health pages from the reviewed store corpus."""
from pathlib import Path
import json, html, shutil, re, argparse, hashlib, subprocess
ROOT=Path(__file__).resolve().parent.parent
BASE='https://trailfusionai.com/buddy-health/'
DEST=ROOT/'buddy-health'
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--app-root',type=Path,help='Explicitly sync the reviewed app corpus and icon before generation')
args=parser.parse_args()
assets=DEST/'assets';assets.mkdir(exist_ok=True)
corpus=DEST/'content/locales';corpus.mkdir(parents=True,exist_ok=True)
if args.app_root:
    app=args.app_root.resolve()
    sources=sorted((app/'release/buddy-health/locales').glob('*.json'))
    if len(sources)!=50: raise ValueError('Expected all 50 reviewed store locales')
    for source in sources: shutil.copy2(source,corpus/source.name)
    shutil.copy2(app/'assets/images/icon.png',assets/'icon.png')
    manifest={'source':'Buddy Health store localization corpus','updatedAt':'2026-11-29',
              'files':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sources}}
    (DEST/'content/source-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
e=lambda s:html.escape(str(s),quote=True)
data=json.loads((DEST/'legal-content.json').read_text())
locales={p.stem:json.loads(p.read_text()) for p in sorted(corpus.glob('*.json'))}
if len(locales)!=50: raise SystemExit('A complete committed 50-language corpus is required')
if not (assets/'icon.png').exists(): raise SystemExit('The reviewed Buddy Health icon is missing')
provider_links='<div class="provider-links"><p><a href="https://www.alibabacloud.com/help/en/model-studio/data-retention-policy">Alibaba Cloud Model Studio — data retention</a> · <a href="https://www.cloudflare.com/privacypolicy/">Cloudflare — privacy</a> · <a href="https://expo.dev/privacy">Expo — privacy</a></p></div>'
def head(title,description,path,lang='en',alternates=None,schema=None):
    alt=''.join(f'<link rel="alternate" hreflang="{e(k)}" href="{e(BASE+v)}">' for k,v in (alternates or {}).items())
    if schema is None:
        page_url=BASE+path
        schema={'@context':'https://schema.org','@type':'ContactPage' if path=='support/' else 'WebPage',
                '@id':page_url+'#page','url':page_url,'name':title,'description':description,'inLanguage':lang,
                'isPartOf':{'@type':'WebSite','@id':'https://trailfusionai.com/#website',
                            'url':'https://trailfusionai.com/','name':'TrailFusion AI'}}
    structured='<script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False).replace('</','<\\/')+'</script>'
    direction=' dir="rtl"' if lang.split('-')[0] in ('ar','he','ur') else ''
    return f'<!doctype html><html lang="{e(lang)}"{direction}><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(description)}"><meta name="theme-color" content="#FBF8F2"><meta name="robots" content="index,follow,max-image-preview:large"><link rel="canonical" href="{e(BASE+path)}">{alt}<link rel="icon" href="/buddy-health/assets/icon.png"><link rel="stylesheet" href="/buddy-health/site.css"><meta property="og:type" content="website"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}"><meta property="og:url" content="{e(BASE+path)}"><meta property="og:site_name" content="TrailFusion AI"><meta property="og:image" content="{BASE}assets/icon.png"><meta name="twitter:card" content="summary"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(description)}">{structured}</head><body>'
def header(labels=None):
    labels=labels or {}
    return '<header><a class="brand" href="/buddy-health/"><img src="/buddy-health/assets/icon.png" width="54" height="54" alt=""><span>Buddy Health</span></a><nav class="nav"><a href="/buddy-health/support/">'+e(labels.get('supportLabel','Support'))+'</a><a href="/buddy-health/privacy/">'+e(labels.get('privacyLabel','Privacy'))+'</a></nav></header>'
def footer(labels=None):
    labels=labels or {}
    links=''.join(f'<a href="/buddy-health/{e(k)}/" lang="{e(k)}" dir="auto">{e(locales[k].get("languageName",k))}</a>' for k in locales)
    return '<footer><div class="language-list">'+links+'</div><p>© 2026 TrailFusion AI · <a href="https://trailfusionai.com/">TrailFusion AI</a> · <a href="/buddy-health/terms/">'+e(labels.get('termsLabel','Terms'))+'</a> · <a href="mailto:trailfusionai@gmail.com">trailfusionai@gmail.com</a></p></footer></body></html>'
for locale,item in locales.items():
    labels=item.get('websiteLabels',item)
    schema={'@context':'https://schema.org','@graph':[{'@type':'WebPage','@id':BASE+locale+'/#page','url':BASE+locale+'/','name':'Buddy Health — '+item['subtitle'],'description':item['promotionalText'],'inLanguage':locale},{'@type':'SoftwareApplication','@id':BASE+'#app','name':'Buddy Health','applicationCategory':'HealthApplication','operatingSystem':'iOS, Android','softwareVersion':'1.0.0','inLanguage':'ja','description':item['description'],'url':BASE+locale+'/','image':BASE+'assets/icon.png','publisher':{'@type':'Organization','name':'TrailFusion AI','url':'https://trailfusionai.com/'}}]}
    alt={k:k+'/' for k in locales};alt['x-default']=''
    out=head('Buddy Health — '+item['subtitle'],item['promotionalText'],locale+'/',locale,alt,schema)+header(labels)
    hero=assets/'01-home.webp'
    visual='<img src="/buddy-health/assets/01-home.webp" width="440" height="956" alt="'+e(item['screenshotHeadlines'][0])+'">' if hero.exists() else '<img class="brand-art" src="/buddy-health/assets/icon.png" width="1024" height="1024" alt="Buddy Health">'
    out+='<main><section class="hero"><div><p class="eyebrow">Buddy Health</p><h1>'+e(item['subtitle'])+'</h1><p class="lede">'+e(item['promotionalText'])+'</p><div class="availability"><span class="badge">'+e(labels.get('comingSoon','Coming soon'))+'</span><span class="badge">iOS · Android</span></div><p class="notice">'+e(item.get('languageNoticeShort',labels.get('languageNoticeShort',item['languageDisclosure'])))+'</p></div><div class="hero-art">'+visual+'</div></section>'
    available=[(i,p) for i,p in enumerate(['01-home.webp','02-food.webp','03-mochi.webp','04-sleep.webp','05-body-map.webp','06-goals.webp','07-weekly.webp','08-privacy.webp']) if (assets/p).exists()]
    if available:
        out+='<section class="section"><div class="shots">'
        for i,p in available:
            out+=f'<article class="shot"><img src="/buddy-health/assets/{p}" loading="lazy" width="440" height="956" alt="{e(item["screenshotHeadlines"][i])}"><h3>{e(item["screenshotHeadlines"][i])}</h3><p>{e(item["screenshotSubheads"][i])}</p></article>'
        out+='</div></section>'
    out+='<section class="section copy">'
    for para in item['description'].split('\n\n'): out+='<p>'+e(para)+'</p>'
    out+='</section><section class="section links"><a class="button" href="/buddy-health/support/">'+e(labels.get('supportLabel','Support'))+'</a><a class="button" href="/buddy-health/privacy/">'+e(labels.get('privacyLabel','Privacy'))+'</a><a class="button" href="/buddy-health/terms/">'+e(labels.get('termsLabel','Terms'))+'</a></section></main>'+footer(labels)
    target=DEST/locale;target.mkdir(exist_ok=True);(target/'index.html').write_text(out)
for kind,key in [('privacy','sections'),('support','help')]:
    label='Privacy policy' if kind=='privacy' else 'Support'
    out=head('Buddy Health — '+label,'Buddy Health '+label+' · TrailFusion AI. Data use, choices and contact information.',kind+'/')+header()
    out+='<main class="legal"><h1>Buddy Health<br>'+label+'</h1><p class="muted">2026-11-29 · 1.0.0</p><nav class="legal-nav links">'
    out+=''.join('<a href="#'+e(k)+'">'+e(locales[k]['languageName'])+'</a>' for k in data['locales'])+'</nav>'
    for locale,item in data['locales'].items():
        out+='<article class="policy-block" id="'+e(locale)+'" lang="'+e(locale)+'"><h2>'+e(item['title'] if kind=='privacy' else item['support'])+'</h2><p>'+e(item['intro'])+'</p>'
        for title,text in item[key]:out+='<section><h3>'+e(title)+'</h3><p>'+e(text)+'</p></section>'
        out+=(provider_links if kind=='privacy' else '')+'</article>'
    out+='</main>'+footer()
    target=DEST/kind;target.mkdir(exist_ok=True);(target/'index.html').write_text(out)
terms={
'ja':('利用上のご案内',[('生活記録のためのアプリ','Buddy Healthは医療機器ではなく、病気の診断・治療・治癒・予防のために使うものではありません。医療の判断は専門家へご相談ください。表示する推定、目安、体の図は個人への医学的診断を意味しません。'),('記録とAIの結果','入力した情報、写真の読み取り、AIの提案は利用者が確認してから保存します。AIは誤ることがあり、サービスには通信や利用量の制限があります。緊急時の相談先として使用しないでください。'),('対応する言語と機能','主な画面は日本語、もちとの会話は日本語・英語・中国語・韓国語です。健康データはOS、端末、権限、記録元によって異なり、すべての項目が常に取得できるものではありません。'),('権利とお問い合わせ','アプリの画像・文章・ソフトウェアの権利は、それぞれの権利者に帰属します。利用者の記録の権利を運営者へ譲渡させるものではありません。ストアからの入手・利用には該当ストアの条件が適用されます。問い合わせはtrailfusionai@gmail.comへ。')]),
'en-US':('Using Buddy Health',[('Wellness journaling','Buddy Health is not a medical device and is not intended to diagnose, treat, cure or prevent disease. Consult a qualified healthcare professional for medical decisions. Estimates, reference values and body visualizations are not individual medical diagnoses.'),('Your records and AI results','Review entries, photo readings and AI suggestions before saving. AI can make mistakes. Online features depend on connectivity and usage limits. Do not use the app as an emergency service.'),('Languages and availability','The main interface is Japanese; Mochi conversations support Japanese, English, Chinese and Korean. Health data availability depends on the OS, device, permissions and data source. Not all measurements are available on every device.'),('Rights and contact','Software, artwork and text remain the property of their respective rights holders. This notice does not transfer ownership of your records to the operator. The relevant store terms apply to obtaining and using the app. Contact trailfusionai@gmail.com.')])}
out=head('Buddy Health — Terms','Using Buddy Health: wellness scope, AI results, languages and contact.','terms/')+header()+'<main class="legal"><h1>Buddy Health<br>Using the app</h1>'
for locale,(title,rows) in terms.items():
    out+='<article class="policy-block" lang="'+e(locale)+'" id="'+e(locale)+'"><h2>'+e(title)+'</h2>'
    for title,text in rows:out+='<section><h3>'+e(title)+'</h3><p>'+e(text)+'</p></section>'
    out+='</article>'
out+='</main>'+footer();(DEST/'terms').mkdir(exist_ok=True);(DEST/'terms/index.html').write_text(out)
out=head('Buddy Health — Choose your language','Buddy Health by TrailFusion AI. Meals, movement and sleep together. Main app interface: Japanese.','',alternates={**{k:k+'/' for k in locales},'x-default':''})+header()+'<main class="legal"><p class="eyebrow">TrailFusion AI</p><h1>Buddy Health</h1><p class="lede">Meals, movement & sleep.<br>毎日の食事・運動・睡眠を、ひとつに。</p><p class="notice">Coming soon · 近日公開<br>Main interface: Japanese. Mochi: Japanese, English, Chinese and Korean.</p><div class="language-list">'+''.join('<a class="button" href="/buddy-health/'+e(k)+'/">'+e(locales[k].get('languageName',k))+'</a>' for k in locales)+'</div></main>'+footer()
(DEST/'index.html').write_text(out)
sitemap=ROOT/'sitemap.xml';text=sitemap.read_text();urls=[BASE]+[BASE+k+'/' for k in locales]+[BASE+x+'/' for x in ('privacy','support','terms')]
extra=''.join('  <url><loc>'+e(u)+'</loc><lastmod>2026-11-29</lastmod></url>\n' for u in urls if '<loc>'+e(u)+'</loc>' not in text)
sitemap.write_text(text.replace('</urlset>',extra+'</urlset>'))
llms=ROOT/'llms.txt';text=llms.read_text()
if '## Buddy Health' not in text:text+='\n\n## Buddy Health\n- [Buddy Health](https://trailfusionai.com/buddy-health/): Meals, movement and sleep journaling by TrailFusion AI. Preparing for release. Main interface Japanese; Mochi conversations Japanese, English, Chinese and Korean. Not a medical device.\n- [Privacy](https://trailfusionai.com/buddy-health/privacy/)\n- [Support](https://trailfusionai.com/buddy-health/support/)\n'
llms.write_text(text)
for rel in ['apps.html','support/index.html','en/apps.html']:
    p=ROOT/rel
    if p.exists():
        text=p.read_text()
        if 'data-buddy-health-discovery' not in text:
            block='<section data-buddy-health-discovery style="max-width:1100px;margin:32px auto;padding:28px;background:#edf5f0;border-radius:20px"><h2>Buddy Health</h2><p>食事・運動・睡眠の記録と、あなたが決めた目標をひとつに。現在、公開準備中です。</p><p><a href="/buddy-health/ja/">アプリの紹介</a> · <a href="/buddy-health/support/">サポート</a> · <a href="/buddy-health/privacy/">プライバシー</a></p></section>'
            if rel.startswith('en/'):
                block='<section data-buddy-health-discovery style="max-width:1100px;margin:32px auto;padding:28px;background:#edf5f0;border-radius:20px"><h2>Buddy Health</h2><p>Meals, movement and sleep together. Coming soon. Main interface: Japanese.</p><p><a href="/buddy-health/en-US/">About the app</a> · <a href="/buddy-health/support/#en-US">Support</a> · <a href="/buddy-health/privacy/#en-US">Privacy</a></p></section>'
            if '</main>' not in text: raise ValueError('Missing main: '+rel)
            p.write_text(text.replace('</main>',block+'</main>',1))
subprocess.run(['node',str(ROOT/'scripts/add-visitor-counters.mjs'),'--write'],check=True)
subprocess.run(['node',str(ROOT/'scripts/add-social-links.mjs'),'--write'],check=True)
print(json.dumps({'productLocales':len(locales),'legalLocales':list(data['locales']),'urls':len(urls),'pages':len(list(DEST.rglob('index.html')))},ensure_ascii=False))
