"""Cut the small pictures used on the home page from pictures the app pages already ship.

  python3.13 scripts/home/prepare-cast.py --mochi ~/swift/MochiPet/ArtSource      needs Pillow

Writes assets/home/cast/ and records source, sha256 and size in docs/brand/home-assets.json.
"""
import argparse, hashlib, json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
FACTS = ROOT / 'docs/brand/home-assets.json'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--mochi', type=Path, required=True)
M, A = parser.parse_args().mochi.expanduser(), ROOT / 'assets'
# name: (source, longest side, trim transparent edges, flatten colour)
CAST = {
    'mochi': (M / 'mochi-idle.png', 640, True), 'mochi-happy': (M / 'mochi-happy.png', 640, True), 'mochi-sleepy': (M / 'mochi-sleepy.png', 360, True),
    'van': (A / 'car/van.webp', 520, True), 'emily': (A / 'buddytalk-motion/f-portrait.webp', 560, True), 'boss': (A / 'word-blaster-motion/boss.webp', 640, True),
    'enemy': (A / 'word-blaster-motion/enemy-2.webp', 420, True), 'ship': (A / 'word-blaster-motion/ship.webp', 300, True),
    'voicelink': (A / 'voicelink-motion/icon.webp', 256, False),
    **{f'photo-{n}': (A / f'reelmake-motion/{n}.webp', 560, False) for n in ('shop', 'dough', 'oven', 'shelf', 'toast')},
}
facts = json.loads(FACTS.read_text())
(A / 'home/cast').mkdir(parents=True, exist_ok=True)
for name, (path, side, trim) in CAST.items():
    im = Image.open(path).convert('RGBA' if trim else 'RGB')
    if trim:
        im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox())
    im.thumbnail((side, side), Image.LANCZOS)
    out = A / f'home/cast/{name}.webp'
    im.save(out, 'WEBP', quality=82, method=6)
    rel = path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else 'MochiPet/ArtSource/' + path.name
    facts['cast/' + name] = {'source': rel, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'w': im.width, 'h': im.height, 'bytes': out.stat().st_size}
FACTS.write_text(json.dumps(dict(sorted(facts.items())), ensure_ascii=False, indent=1) + '\n')
print(len(CAST), 'files', sum(facts['cast/' + n]['bytes'] for n in CAST) // 1024, 'KB')
