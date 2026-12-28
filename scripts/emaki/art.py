#!/usr/bin/env python3
"""画像生成で描いた原画を、サイト用の大きさに書き出す。 python3.13 scripts/emaki/art.py <原画の置き場>
原画は <名前>-<日時>/image-0N.png。指示書は scripts/emaki/prompts/。"""
import sys
from pathlib import Path
from PIL import Image, ImageFilter
SRC, OUT = Path(sys.argv[1]), Path(__file__).resolve().parents[2] / 'assets/media/jikuu-japan'
src = lambda job, n=1: Image.open(sorted(SRC.glob(f'{job}-2*'))[-1] / f'image-0{n}.png').convert('RGB')
def save(im, name, w, q=80):
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS) if im.width > w else im
    im.save(OUT / f'{name}.webp', quality=q, method=6); print(name, im.size, (OUT / f'{name}.webp').stat().st_size // 1024, 'KB')
hero = src('hero'); save(hero, 'hero', 1672, 84); save(src('hero-m'), 'hero-m', 941, 80)
hero.crop((0, 31, 1672, 909)).resize((1200, 630), Image.LANCZOS).save(OUT / 'og.jpg', quality=86)
for k, (job, n) in dict(asuka=('era-a', 1), heian=('era-a', 2), sengoku=('era-a', 3), edo=('era-b', 1), meiji=('era-b', 2)).items():
    im = src(job, n); save(im, f'era-{k}', 1672, 78); w, h = im.size; save(im.crop((round(w * .42), 0, w, h)), f'era-{k}-m', 900, 74)
for n, k in ((4, 'people'), (2, 'treasure'), (3, 'walk')): save(src('feat', n), f'feat-{k}', 1254, 80)
# 飾り：緑の地を抜く
im = src('cast').convert('RGBA'); px = im.load()
for y in range(im.height):
    for x in range(im.width):
        r, g, b, _ = px[x, y]; k = g - max(r, b)
        if k > 24: a = max(0, min(255, round(255 * (1 - (k - 24) / 150)))); px[x, y] = (r, min(g, max(r, b) + 8), b, a)
im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox()); s = max(im.size); sq = Image.new('RGBA', (s, s)); sq.paste(im, ((s - im.width) // 2, s - im.height))
sq.resize((520, 520), Image.LANCZOS).save(OUT / 'cast.webp', quality=88, method=6); print('cast')
