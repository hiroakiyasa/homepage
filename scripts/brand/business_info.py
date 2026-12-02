"""Publish verified public business contact details without regenerating product copy.

Run after brand generation. This module only adds contact blocks, matching Organization
contact data and the two business-information pages. Public web address format was
confirmed by the address provider; this is a correspondence location, not a visitor office.
"""
import html
import json
import re
from pathlib import Path
from brandsite import ROOT, BASE, page, bg

UPDATED = '2026-12-02'
EMAIL = 'trailfusionai@gmail.com'
PHONE = '+819013899212'
WEB_ADDRESS_JA = '愛知県名古屋市中区錦3-8-19-402'
WEB_ADDRESS_EN = '3-8-19-402 Nishiki, Naka-ku, Nagoya, Aichi 460-0003, Japan'
FOOTER_RE = re.compile(r'<!-- tf-business-footer:start -->.*?<!-- tf-business-footer:end -->', re.S)
MAIN_RE = re.compile(r'<!-- tf-business-main:start -->.*?<!-- tf-business-main:end -->', re.S)

def contact_block(lang):
    ja = lang == 'ja'
    href = '/business/' if ja else '/en/business/'
    name = '個人事業主：湯浅 浩章' if ja else 'Hiroaki Yuasa · Sole proprietor'
    address = '〒460-0003<br>' + WEB_ADDRESS_JA if ja else WEB_ADDRESS_EN
    label = '事業者情報・お問い合わせ' if ja else 'Business information and contact'
    phone = '090-1389-9212' if ja else '+81 90-1389-9212'
    return (f'<!-- tf-business-footer:start --><div class="br-business-contact" data-tf-business-contact '
            f'lang="{"ja" if ja else "en"}" dir="ltr" translate="no">'
            f'<p><strong>TrailFusion AI</strong><br>{name}</p><address>{address}</address>'
            f'<p><a href="tel:{PHONE}">{phone}</a></p>'
            f'<p><a href="{href}">{label}</a></p></div><!-- tf-business-footer:end -->')

def main_callout(lang):
    ja = lang == 'ja'
    title = '事業者情報・お問い合わせ' if ja else 'Business information and contact'
    desc = ('TrailFusion AI は、湯浅 浩章が運営する個人事業です。所在地と連絡先を公開しています。'
            if ja else 'TrailFusion AI is operated by Hiroaki Yuasa as a sole proprietor. Our business address and contact details are available here.')
    href = '/business/' if ja else '/en/business/'
    return (f'<!-- tf-business-main:start --><aside class="br-business-callout br-wrap" lang="{"ja" if ja else "en"}" dir="ltr" translate="no">'
            f'<h2>{title}</h2><p>{desc}</p>'
            f'<a href="{href}">{title}</a> · <a href="mailto:{EMAIL}">{EMAIL}</a> · '
            f'<a href="tel:{PHONE}">{"090-1389-9212" if ja else "+81 90-1389-9212"}</a>'
            '</aside><!-- tf-business-main:end -->')

def body(lang):
    ja = lang == 'ja'
    title = '事業者情報・お問い合わせ' if ja else 'Business information and contact'
    lead = ('TrailFusion AI の運営者と、お問い合わせ先をご案内します。'
            if ja else 'Who operates TrailFusion AI and how to contact us.')
    rows = [
        ('屋号' if ja else 'Business name', 'TrailFusion AI'),
        ('事業形態' if ja else 'Business type', '個人事業主' if ja else 'Sole proprietor'),
        ('代表者' if ja else 'Proprietor', '湯浅 浩章（Hiroaki Yuasa）'),
        ('事業内容' if ja else 'Business activities', 'アプリ・Webサービスの企画、開発、運営' if ja else 'Planning, development and operation of apps and web services'),
        ('事業用連絡先所在地' if ja else 'Business correspondence address', ('〒460-0003<br>' + WEB_ADDRESS_JA) if ja else WEB_ADDRESS_EN),
        ('メールアドレス' if ja else 'Email', f'<a href="mailto:{EMAIL}">{EMAIL}</a>'),
        ('電話番号' if ja else 'Telephone', f'<a href="tel:{PHONE}">{"090-1389-9212" if ja else "+81 90-1389-9212"}</a>'),
        ('公式サイト' if ja else 'Official website', f'<a href="{BASE}/">{BASE}/</a>'),
        ('App Storeの販売元表示' if ja else 'Seller name on the App Store', 'hiroaki yuasa'),
    ]
    table = ''.join(f'<div><dt>{label}</dt><dd>{value}</dd></div>' for label, value in rows)
    contact = ('アプリ名、端末・OS、アプリのバージョン、お問い合わせ内容を添えてご連絡ください。'
               if ja else 'Please include the app name, device, operating system, app version and a description of your question.')
    visit = ('上記は事業用の連絡先所在地です。来訪による対応は行っておりません。お問い合わせはメールまたは電話でお願いいたします。'
             if ja else 'This address is for business correspondence. We do not provide in-person service at this location. Please contact us by email or telephone.')
    policies = ('購入・復元・定期購入の管理については、各アプリと購入したストアの案内をご確認ください。アプリごとの利用規約・プライバシーポリシーはサポートページから確認できます。'
                if ja else 'For purchases, restoration and subscription management, follow the instructions in the app and the store where you made the purchase. App-specific terms and privacy policies are linked from our support page.')
    return (f'<section class="page-hero">{bg("mailbox", True)}<div class="br-wrap narrow">'
            f'<span class="tag">TrailFusion AI</span><h1>{title}</h1><p class="lead">{lead}</p></div></section>'
            f'<section class="sec veil">{bg("desk")}<div class="br-wrap narrow"><div class="paper br-business-paper">'
            f'<h2>{"運営者情報" if ja else "Operator details"}</h2><dl class="br-business-details">{table}</dl>'
            f'<p class="note">{visit}</p><h2>{"お問い合わせ" if ja else "Contact us"}</h2><p>{contact}</p>'
            f'<div class="actions"><a class="btn btn-main" href="mailto:{EMAIL}">{"メールで問い合わせる" if ja else "Email us"}</a>'
            f'<a class="btn btn-sub" href="tel:{PHONE}">{"電話で問い合わせる" if ja else "Call us"}</a></div>'
            f'<p>{policies}</p><p><a href="/support/">{"アプリのサポート・規約・プライバシー" if ja else "App support, terms and privacy (Japanese)"}</a></p>'
            f'<p class="note">{"更新日" if ja else "Last updated"}: {UPDATED}</p></div></div></section>')

def enrich_schema(text):
    def update(match):
        original = match.group(2)
        try:
            data = json.loads(original)
        except ValueError:
            return match.group(0)
        changed = False
        def walk(value):
            nonlocal changed
            if isinstance(value, list):
                for item in value:
                    walk(item)
            elif isinstance(value, dict):
                if value.get('@type') == 'Organization' and value.get('name') == 'TrailFusion AI':
                    value.update(email=EMAIL, telephone=PHONE,
                                 address={'@type': 'PostalAddress', 'streetAddress': '3-8-19-402 Nishiki',
                                          'addressLocality': 'Naka-ku, Nagoya', 'addressRegion': 'Aichi',
                                          'postalCode': '460-0003', 'addressCountry': 'JP'},
                                 founder={'@type': 'Person', 'name': '湯浅 浩章'},
                                 contactPoint={'@type': 'ContactPoint', 'contactType': 'customer support',
                                               'email': EMAIL, 'telephone': PHONE,
                                               'url': BASE + '/business/'})
                    changed = True
                for item in value.values():
                    if isinstance(item, (dict, list)):
                        walk(item)
        walk(data)
        if not changed:
            return match.group(0)
        encoded = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
        return match.group(1) + encoded + match.group(3)
    return re.sub(r'(<script\b[^>]*type=["\']application/ld\+json["\'][^>]*>)(.*?)(</script>)', update, text, flags=re.S)

def mochi_contact():
    return ('<!-- tf-business-mochi:start --><section class="card" data-tf-business-contact translate="no" dir="ltr">'
            '<h2><span lang="ja">運営者・お問い合わせ</span> / <span lang="en">Business contact</span></h2>'
            '<p>TrailFusion AI — 湯浅 浩章（Hiroaki Yuasa）</p>'
            f'<p lang="ja">個人事業主 · 〒460-0003 {WEB_ADDRESS_JA}</p>'
            f'<p><a href="mailto:{EMAIL}">{EMAIL}</a> · <a href="tel:{PHONE}">+81 90-1389-9212</a></p>'
            '<p><a href="/business/" lang="ja">事業者情報・お問い合わせ</a> / '
            '<a href="/en/business/" lang="en">Business information and contact</a></p>'
            '</section><!-- tf-business-mochi:end -->')

def build():
    for lang, path, alt in [('ja', 'business/index.html', '/en/business/'), ('en', 'en/business/index.html', '/business/')]:
        title = '事業者情報・お問い合わせ｜TrailFusion AI' if lang == 'ja' else 'Business information and contact | TrailFusion AI'
        desc = ('TrailFusion AIの事業者情報。代表者・湯浅浩章、事業用連絡先所在地、メールアドレス、電話番号とアプリの問い合わせ窓口をご案内します。'
                if lang == 'ja' else 'Business details for TrailFusion AI, operated by sole proprietor Hiroaki Yuasa: correspondence address, email, phone and app support.')
        page(path, lang, title, desc, body(lang), alt)
    changed = []
    footer_count = 0
    for path in sorted(ROOT.rglob('*.html')):
        if any(part in ('.git', 'node_modules', '.venv') for part in path.parts):
            continue
        text = path.read_text(encoding='utf-8')
        if path.relative_to(ROOT).as_posix() == 'mochi-support.html':
            updated = re.sub(r'<!-- tf-business-mochi:start -->.*?<!-- tf-business-mochi:end -->', '', text, flags=re.S)
            updated = updated.replace('<p><a href="mochi-privacy.html">', mochi_contact() + '<p><a href="mochi-privacy.html">', 1)
            if updated != text:
                path.write_text(updated, encoding='utf-8', newline='\n')
                changed.append('mochi-support.html')
            continue
        if '<footer class="br-footer"' not in text or re.search(r'<meta\b[^>]*http-equiv=["\']refresh', text, re.I):
            continue
        lang_match = re.search(r'<html\b[^>]*lang=["\']([^"\']+)', text)
        lang = lang_match.group(1) if lang_match else 'ja'
        lang = 'ja' if lang.startswith('ja') else 'en'
        updated = FOOTER_RE.sub('', text)
        footer_at = updated.find('<footer class="br-footer"')
        end_at = updated.find('</footer>', footer_at)
        updated = updated[:end_at] + contact_block(lang) + updated[end_at:]
        footer_count += 1
        relative = path.relative_to(ROOT).as_posix()
        if relative in {'index.html', 'about/index.html', 'support/index.html', 'en/index.html'}:
            updated = MAIN_RE.sub('', updated)
            updated = updated.replace('</main>', main_callout(lang) + '</main>', 1)
        updated = enrich_schema(updated)
        if updated != text or b'\r\n' in path.read_bytes():
            path.write_text(updated, encoding='utf-8', newline='\n')
            changed.append(relative)
    sitemap = ROOT / 'sitemap.xml'
    text = sitemap.read_text(encoding='utf-8')
    for path in ['business/', 'en/business/']:
        url = BASE + '/' + path
        entry = f'<url><loc>{url}</loc><lastmod>{UPDATED}</lastmod></url>'
        pattern = r'<url><loc>' + re.escape(url) + r'</loc><lastmod>.*?</lastmod></url>'
        if re.search(pattern, text):
            text = re.sub(pattern, lambda _: entry, text)
        else:
            text = text.replace('</urlset>', '  ' + entry + '\n</urlset>')
    sitemap.write_text(text, encoding='utf-8', newline='\n')
    print(json.dumps({'business_pages': ['/business/', '/en/business/'], 'branded_footers': footer_count,
                      'changed_pages': len(changed), 'updated': UPDATED}, ensure_ascii=False))
    return changed

if __name__ == '__main__':
    build()
