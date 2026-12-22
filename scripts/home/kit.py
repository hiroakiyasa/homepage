"""Small HTML helpers shared by the home page and the /quest/ page."""
import hashlib, html, json
from pathlib import Path

from data import DATE_JA, STORE

ROOT = Path(__file__).resolve().parents[2]
ASSETS = json.loads((ROOT / 'docs/brand/home-assets.json').read_text())
CHECK = '<svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="10" fill="currentColor"/><path d="m5.5 10.2 3 3 6-6.4" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
APPLE = '<svg viewBox="0 0 24 28" aria-hidden="true"><path fill="currentColor" d="M18 14c0-3 2-4.5 3-5-1.5-2-4-2.3-5-2.3-2 0-3 1-4 1s-2.5-1-4-1C4 6.8 1 10 1 14c0 6 4 12 6.5 12 1.5 0 2-1 4-1s2.5 1 4 1c2 0 5-4 6-7-2-.8-3.5-2.8-3.5-5ZM16 0c-3 .2-5 2-5 5 3 .3 5-2 5-5Z"/></svg>'
GOOGLE = '<svg viewBox="0 0 25 28" aria-hidden="true"><path fill="#a5d4a0" d="M1 1v26l13-13Z"/><path fill="#f4d675" d="m1 1 17 10-4 3Z"/><path fill="#ec8661" d="m1 27 17-10-4-3Z"/><path fill="#fff" d="m18 11 6 3-6 3-4-3Z"/></svg>'
esc = lambda s: html.escape(s, quote=True)


def version(path):
    return hashlib.sha256((ROOT / path.lstrip('/')).read_bytes()).hexdigest()[:10]


def bg(name, kind='brand', eager=False, pos=''):
    folder = '/assets/brand/bg/' if kind == 'brand' else '/assets/quest/backgrounds/'
    load = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<picture class="mo-bg" aria-hidden="true"><source media="(max-width:720px)" srcset="{folder}{name}-m.webp">'
            f'<img src="{folder}{name}.webp" alt="" {load} decoding="async"{pos}></picture>')


def pic(name, alt='', cls='', eager=False, extra=''):
    a = ASSETS[name]
    return (f'<img src="/assets/home/{name}.webp" alt="{esc(alt)}"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} width="{a["w"]}" height="{a["h"]}" '
            f'loading="{"eager" if eager else "lazy"}" decoding="async"{extra}>')


def rika(sheet, cls='', loop=True, height=None, lazy=False):
    """Sprite strip: the inner layer slides with steps(), so it animates on the compositor only."""
    a = ASSETS['rika/' + sheet]
    if lazy:
        return (f'<span class="rk {cls}" aria-hidden="true" style="--w:{a["fw"]};--h:{a["h"]};--n:{a["frames"]};--d:{a["frames"] / a["fps"]:.2f}s;--body:{a["body"]};--foot:{a["foot"]}">'
                f'<i><img src="/assets/home/rika/{sheet}.webp" width="{a["w"]}" height="{a["h"]}" alt="" loading="lazy" decoding="async"></i></span>')
    return (f'<span class="rk {cls}" aria-hidden="true" style="--w:{a["fw"]};--h:{a["h"]};--n:{a["frames"]};--d:{a["frames"] / a["fps"]:.2f}s'
            f'{f";--rh:{height}px" if height else ""}"><i style="background-image:url(/assets/home/rika/{sheet}.webp)"></i></span>')


def letters(text, start=0):
    """Each character rises on its own; screen readers get the plain h1 through aria-label."""
    return ''.join(f'<span class="ch" style="--i:{start + i}">{c}</span>' for i, c in enumerate(text))


# Runs before the first paint: html.mo = motion allowed (OS setting, or the visitor's own choice on this site).
MOTION_FIRST = ('<script>(function(d){try{var s=localStorage.getItem("tf-motion");if(s?s==="on":!matchMedia("(prefers-reduced-motion: reduce)").matches)d.classList.add("mo");'
                'else d.classList.add("qg-still")}catch(e){d.classList.add("mo")}})(document.documentElement)</script>')


def rating(app):
    if app not in STORE:
        return ''
    score, count, _ = STORE[app]
    return f'<span class="rating" title="App Store（日本）の評価・{DATE_JA}"><b aria-hidden="true">★</b>{score}<small>{count}件の評価</small></span>'
