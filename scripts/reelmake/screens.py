"""The three app screens on the intro page, cut to web size (python3.13, needs Pillow).

  python3.13 scripts/reelmake/screens.py <folder with <app language>/{source,story,output}.png>
The captures are only read. Writes assets/reelmake-motion/screens/<language>/{1,2,3}.webp and sizes.json.
Screens of one language share one height, so their captions line up: a shorter capture is extended
downwards with its own bottom row, which is the app's plain background.
"""
import json, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'assets/reelmake-motion/screens'
LANGS = ('ar', 'de', 'en', 'es', 'fr', 'hi', 'it', 'ja', 'ko', 'pt-BR', 'ru', 'th', 'tr', 'vi', 'zh')
NAMES = ('source', 'story', 'output')
WIDTH = 640

source, sizes = Path(sys.argv[1]), {}
for lang in LANGS:
    shots = [Image.open(source / lang / f'{name}.png').convert('RGB') for name in NAMES]
    shots = [im.resize((WIDTH, round(im.height * WIDTH / im.width)), Image.LANCZOS) for im in shots]
    height = max(im.height for im in shots)
    (OUT / lang).mkdir(parents=True, exist_ok=True)
    for i, im in enumerate(shots, 1):
        full = Image.new('RGB', (WIDTH, height))
        full.paste(im, (0, 0))
        if im.height < height:
            full.paste(im.crop((0, im.height - 1, WIDTH, im.height)).resize((WIDTH, height - im.height)), (0, im.height))
        full.save(OUT / lang / f'{i}.webp', quality=80, method=6)
    sizes[lang] = [WIDTH, height]
(OUT / 'sizes.json').write_text(json.dumps(sizes, indent=1) + '\n')
print(len(sizes), 'languages,', sum(f.stat().st_size for f in OUT.rglob('*.webp')) // 1024, 'KB')
