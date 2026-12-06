#!/usr/bin/env python3
"""Generate real localized Buddy Health pages from the reviewed store corpus."""
from pathlib import Path
import json, html, shutil, re, argparse, hashlib, subprocess
ROOT=Path(__file__).resolve().parent.parent
BASE='https://trailfusionai.com/buddy-health/'
DEST=ROOT/'buddy-health'
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--app-root',type=Path,help='Explicitly sync the reviewed app corpus and icon before generation')
parser.add_argument('--legal-only',action='store_true',help='Generate only privacy, terms and support from legal-content.json')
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
# Let visitors compare the two ways to log a meal using real product screenshots.
meal_previews = {
    'ja': [('02-food.webp', 'meal-entry', '食べ物を選んで記録する画面'),
           ('03-mochi.webp', 'mochi-entry', 'もちに話して記録する画面')],
    'en': [('02-food.webp', 'meal-entry', 'Preview logging a meal'),
           ('03-mochi.webp', 'mochi-entry', 'Preview logging with Mochi')],
}
for locale,item in ({} if args.legal_only else locales).items():
    previews = [(file, anchor, label) for file, anchor, label in meal_previews.get(locale.split('-')[0], [])
                if (assets / file).is_file()]
    preview_ids = {file: anchor for file, anchor, label in previews}
    preview_links = ''.join(f'<a class="button" href="#{anchor}">{e(label)}</a>' for file, anchor, label in previews)
    preview_nav = '<div class="links">'+preview_links+'</div>' if preview_links else ''
    labels=item.get('websiteLabels',item)
    schema={'@context':'https://schema.org','@graph':[{'@type':'WebPage','@id':BASE+locale+'/#page','url':BASE+locale+'/','name':'Buddy Health — '+item['subtitle'],'description':item['promotionalText'],'inLanguage':locale},{'@type':'SoftwareApplication','@id':BASE+'#app','name':'Buddy Health','applicationCategory':'HealthApplication','operatingSystem':'iOS, Android','softwareVersion':'1.0.0','inLanguage':['ja','en'],'description':item['description'],'url':BASE+locale+'/','image':BASE+'assets/icon.png','publisher':{'@type':'Organization','name':'TrailFusion AI','url':'https://trailfusionai.com/'}}]}
    alt={k:k+'/' for k in locales};alt['x-default']=''
    out=head('Buddy Health — '+item['subtitle'],item['promotionalText'],locale+'/',locale,alt,schema)+header(labels)
    hero=assets/'01-home.webp'
    visual='<img src="/buddy-health/assets/01-home.webp" width="440" height="956" alt="'+e(item['screenshotHeadlines'][0])+'">' if hero.exists() else '<img class="brand-art" src="/buddy-health/assets/icon.png" width="1024" height="1024" alt="Buddy Health">'
    out+='<main><section class="hero"><div><p class="eyebrow">Buddy Health</p><h1>'+e(item['subtitle'])+'</h1><p class="lede">'+e(item['promotionalText'])+'</p><div class="availability"><span class="badge">'+e(labels.get('comingSoon','Coming soon'))+'</span><span class="badge">iOS · Android</span></div><p class="notice">'+e(item.get('languageNoticeShort',labels.get('languageNoticeShort',item['languageDisclosure'])))+'</p>'+preview_nav+'</div><div class="hero-art">'+visual+'</div></section>'
    available=[(i,p) for i,p in enumerate(['01-home.webp','02-food.webp','03-mochi.webp','04-sleep.webp','05-body-map.webp','06-goals.webp','07-weekly.webp','08-privacy.webp']) if (assets/p).exists()]
    if available:
        out+='<section class="section"><div class="shots">'
        for i,p in available:
            target_id = f' id="{preview_ids[p]}"' if p in preview_ids else ''
            out+=f'<article class="shot"{target_id}><img src="/buddy-health/assets/{p}" loading="lazy" width="440" height="956" alt="{e(item["screenshotHeadlines"][i])}"><h3>{e(item["screenshotHeadlines"][i])}</h3><p>{e(item["screenshotSubheads"][i])}</p></article>'
        out+='</div></section>'
    out+='<section class="section copy">'
    for para in item['description'].split('\n\n'): out+='<p>'+e(para)+'</p>'
    out+='</section><section class="section links"><a class="button" href="/buddy-health/support/">'+e(labels.get('supportLabel','Support'))+'</a><a class="button" href="/buddy-health/privacy/">'+e(labels.get('privacyLabel','Privacy'))+'</a><a class="button" href="/buddy-health/terms/">'+e(labels.get('termsLabel','Terms'))+'</a></section></main>'+footer(labels)
    target=DEST/locale;target.mkdir(exist_ok=True);(target/'index.html').write_text(out)
def legal_links(item,key):
    rows=item['links'][key]
    return '<div class="provider-links"><h3>'+e(item['linksHeading'][key])+'</h3><ul>'+''.join('<li><a href="'+e(url)+'">'+e(label)+'</a></li>' for label,url in rows)+'</ul></div>'
for kind,key,label,title_key in [('privacy','sections','Privacy policy','title'),('support','help','Support','support'),('terms','termsSections','Terms of Use','terms')]:
    out=head('Buddy Health — '+label,'Buddy Health '+label+' · TrailFusion AI. Features, subscriptions, data use and contact information.',kind+'/')+header()
    out+='<main class="legal"><h1>Buddy Health<br>'+label+'</h1><p class="muted">'+e(data['date'])+' · '+e(data['version'])+'</p><nav class="legal-nav links">'
    out+=''.join('<a href="#'+e(k)+'">'+e(locales[k]['languageName'])+'</a>' for k in data['locales'])+'</nav>'
    for locale,item in data['locales'].items():
        out+='<article class="policy-block" id="'+e(locale)+'" lang="'+e(locale)+'"><h2>'+e(item[title_key])+'</h2><p>'+e(item['intro'])+'</p>'
        for title,text in item[key]:out+='<section><h3>'+e(title)+'</h3><p>'+e(text)+'</p></section>'
        out+=legal_links(item,key)+'</article>'
    out+='</main>'+footer()
    target=DEST/kind;target.mkdir(exist_ok=True);(target/'index.html').write_text(out)
urls=[BASE]+[BASE+k+'/' for k in locales]+[BASE+x+'/' for x in ('privacy','support','terms')]
if not args.legal_only:
    out=head('Buddy Health — Choose your language','Buddy Health by TrailFusion AI. Meals, movement and sleep together. Main app interface: Japanese and English.','',alternates={**{k:k+'/' for k in locales},'x-default':''})+header()+'<main class="legal"><p class="eyebrow">TrailFusion AI</p><h1>Buddy Health</h1><p class="lede">Meals, movement & sleep.<br>毎日の食事・運動・睡眠を、ひとつに。</p><p class="notice">Coming soon · 近日公開<br>Main interface: Japanese and English. Mochi: Japanese, English, Chinese and Korean.</p><div class="language-list">'+''.join('<a class="button" href="/buddy-health/'+e(k)+'/">'+e(locales[k].get('languageName',k))+'</a>' for k in locales)+'</div></main>'+footer()
    (DEST/'index.html').write_text(out)
    sitemap=ROOT/'sitemap.xml';text=sitemap.read_text();urls=[BASE]+[BASE+k+'/' for k in locales]+[BASE+x+'/' for x in ('privacy','support','terms')]
    extra=''.join('  <url><loc>'+e(u)+'</loc><lastmod>2026-11-29</lastmod></url>\n' for u in urls if '<loc>'+e(u)+'</loc>' not in text)
    sitemap.write_text(text.replace('</urlset>',extra+'</urlset>'))
    llms=ROOT/'llms.txt';text=llms.read_text()
    if '## Buddy Health' not in text:text+='\n\n## Buddy Health\n- [Buddy Health](https://trailfusionai.com/buddy-health/): Meals, movement and sleep journaling by TrailFusion AI. Preparing for release. Main interface Japanese and English; Mochi conversations Japanese, English, Chinese and Korean. Not a medical device.\n- [Privacy](https://trailfusionai.com/buddy-health/privacy/)\n- [Support](https://trailfusionai.com/buddy-health/support/)\n'
    llms.write_text(text)
    for rel in ['apps.html','support/index.html','en/apps.html']:
        p=ROOT/rel
        if p.exists():
            text=p.read_text()
            if 'data-buddy-health-discovery' not in text:
                block='<section data-buddy-health-discovery style="max-width:1100px;margin:32px auto;padding:28px;background:#edf5f0;border-radius:20px"><h2>Buddy Health</h2><p>食事・運動・睡眠の記録と、あなたが決めた目標をひとつに。現在、公開準備中です。</p><p><a href="/buddy-health/ja/">アプリの紹介</a> · <a href="/buddy-health/support/">サポート</a> · <a href="/buddy-health/privacy/">プライバシー</a></p></section>'
                if rel.startswith('en/'):
                    block='<section data-buddy-health-discovery style="max-width:1100px;margin:32px auto;padding:28px;background:#edf5f0;border-radius:20px"><h2>Buddy Health</h2><p>Meals, movement and sleep together. Coming soon. Main interface: Japanese and English.</p><p><a href="/buddy-health/en-US/">About the app</a> · <a href="/buddy-health/support/#en-US">Support</a> · <a href="/buddy-health/privacy/#en-US">Privacy</a></p></section>'
                if '</main>' not in text: raise ValueError('Missing main: '+rel)
                p.write_text(text.replace('</main>',block+'</main>',1))
if args.legal_only:
    legal_paths=[DEST/k/'index.html' for k in ('privacy','terms','support')]
    for path in legal_paths:
        source=path.read_text()
        if 'visitor-counter.js' not in source:
            path.write_text(source.replace('</body>','<script defer src="/assets/js/visitor-counter.js"></script></body>'))
    social_code="import{readFileSync,writeFileSync}from'node:fs';import{installSocialLinks}from'./scripts/add-social-links.mjs';for(const p of process.argv.slice(1)){writeFileSync(p,installSocialLinks(readFileSync(p,'utf8')));}"
    subprocess.run(['node','--input-type=module','-e',social_code,*map(str,legal_paths)],cwd=ROOT,check=True)
else:
    subprocess.run(['node',str(ROOT/'scripts/add-visitor-counters.mjs'),'--write'],check=True)
    subprocess.run(['node',str(ROOT/'scripts/add-social-links.mjs'),'--write'],check=True)
print(json.dumps({'productLocales':len(locales),'legalLocales':list(data['locales']),'urls':len(urls),'pages':len(list(DEST.rglob('index.html')))},ensure_ascii=False))
