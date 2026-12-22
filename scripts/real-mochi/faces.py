"""The 19 faces of もちのへや, redrawn for a 320x240 screen. Shared by the page (inline JSON) and by the renders (PNG textures).
Order and names follow the app (MochiFace). Each face is SVG markup; class e = eye (blinks), m = mouth (moves while talking)."""
K, B, T = '#3f1d12', '#ff9d92', '#e8604f'
L, R, EY, MX, MY = 98, 222, 100, 160, 124


def cheeks(o=.55, y=138, r=30, dx=0):
    return ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * .66:.0f}" fill="url(#rmc)" opacity="{o}"/>' for x in (60 - dx, 260 + dx))


def eye(x, y=EY, r=23, look=(0, 0), star=False):
    lx, ly = look
    s = f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * 1.08:.1f}" fill="{K}"/><circle cx="{x + 7 + lx}" cy="{y - 9 + ly}" r="7.5" fill="#fff"/><circle cx="{x - 8 + lx}" cy="{y + 9 + ly}" r="3.4" fill="#fff" opacity=".9"/>'
    if star: s += f'<path d="M{x - 5} {y - 9}q2 9 11 11q-9 2-11 11q-2-9-11-11q9-2 11-11z" fill="#ffe7a8"/>'
    return f'<g class="e" style="transform-origin:{x}px {y}px">{s}</g>'


def side(x, dx, dy, r=23):  # white showing on one side: looking away
    return f'<g class="e" style="transform-origin:{x}px {EY}px"><circle cx="{x}" cy="{EY}" r="{r}" fill="#fff"/><circle cx="{x + dx}" cy="{EY + dy}" r="{r - 4}" fill="{K}"/><circle cx="{x + dx + 5}" cy="{EY + dy - 7}" r="6" fill="#fff"/></g>'


def line(d, w=6, cls=''):
    return f'<path{f" class={cls}" if cls else ""} d="{d}" fill="none" stroke="{K}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def arc(x, y=EY, w=22, h=15):  # h > 0: smiling eye, h < 0: sleeping eye
    return line(f'M{x - w} {y + h / 2}Q{x} {y - h * 1.5} {x + w} {y + h / 2}', 7)


def smile(w=14, h=11, y=MY):
    return line(f'M{MX - w} {y}Q{MX} {y + h * 2} {MX + w} {y}', 6, 'm')


def openm(w=22, h=30, y=MY - 4):
    return (f'<g class="m" style="transform-origin:{MX}px {y}px"><path d="M{MX - w} {y}Q{MX} {y + 7} {MX + w} {y}Q{MX + w - 1} {y + h} {MX} {y + h}Q{MX - w + 1} {y + h} {MX - w} {y}Z" fill="#7c2417" stroke="{K}" stroke-width="5" stroke-linejoin="round"/>'
            f'<ellipse cx="{MX}" cy="{y + h - 7}" rx="{w * .55:.0f}" ry="{h * .22:.0f}" fill="#ff8d80"/></g>')


def frown(w=13, h=9, y=MY + 8):
    return line(f'M{MX - w} {y}Q{MX} {y - h * 2} {MX + w} {y}', 6, 'm')


def wavy(y=MY + 4):
    return line(f'M{MX - 18} {y + 4}q6 -10 12 -4t12 0t12 4', 5.5, 'm')


def brows(tilt, y=66):  # tilt > 0: worried, < 0: cross
    return line(f'M{L - 18} {y + tilt}L{L + 14} {y - tilt}', 6) + line(f'M{R + 18} {y + tilt}L{R - 14} {y - tilt}', 6)


def drop(x, y, s=1):
    return f'<path class="fx" d="M{x} {y - 15 * s}Q{x + 11 * s} {y + 2 * s} {x + 8 * s} {y + 7 * s}A{9 * s} {9 * s} 0 0 1 {x - 8 * s} {y + 7 * s}Q{x - 11 * s} {y + 2 * s} {x} {y - 15 * s}Z" fill="#8fd0f5"/>'


def heart(x, y, s):
    return f'<path class="fx" transform="translate({x} {y}) scale({s})" d="M0 8C-20-6-11-20 0-10C11-20 20-6 0 8Z" fill="#ff7f94"/>'


two = lambda f, **k: f(L, **k) + f(R, **k)
FACES = {
    'idle': ('ふつう', cheeks() + two(eye) + smile()),
    'happy': ('うれしい', cheeks(.75) + two(arc) + openm(18, 25)),
    'sleepy': ('ねむい', cheeks() + two(arc, h=-13) + smile(12, 8) + f'<g class="fx" fill="#8d7bc4" font-family="Arial,sans-serif" font-weight="700"><text x="262" y="66" font-size="30">z</text><text x="284" y="42" font-size="22">z</text></g>'),
    'laugh': ('わらう', cheeks(.85, r=33) + two(arc, w=24, h=18) + openm(27, 39, MY - 8)),
    'excited': ('わくわく', cheeks(.8) + two(eye, r=26, star=True) + openm(23, 36, MY - 4)),
    'love': ('だいすき', cheeks(1, r=36) + two(arc) + smile() + heart(286, 58, 1.35) + heart(258, 36, .8)),
    'surprised': ('びっくり', cheeks(.6) + two(eye, r=27) + f'<g class="m" style="transform-origin:160px 138px"><ellipse cx="160" cy="138" rx="11" ry="15" fill="#7c2417" stroke="{K}" stroke-width="5"/></g>'),
    'sad': ('かなしい', cheeks() + two(eye, look=(-2, 3)) + brows(7, 64) + frown()),
    'cry': ('なく', cheeks(.7) + two(eye, look=(0, 2)) + brows(8, 64) + wavy() + drop(82, 146) + drop(240, 150)),
    'worried': ('しんぱい', cheeks() + two(eye, r=21) + brows(8, 64) + wavy() + drop(288, 60, 1.25)),
    'think': ('かんがえる', cheeks() + side(L, 4, -6) + side(R, 4, -6) + line(f'M{MX - 10} {MY + 14}q8 2 10-6t12-5', 6, 'm')),
    'curious': ('きになる', cheeks(dx=0) + eye(L, EY + 4, 24) + eye(R, EY - 6, 27) + openm(14, 18, MY)),
    'shy': ('てれる', cheeks(1.0, r=40) + side(L, -5, 4) + side(R, -5, 4) + smile(11, 9)),
    'proud': ('えっへん', cheeks(.8) + two(arc, h=13) + line(f'M{L - 30} {EY + 2}l8 5M{R + 30} {EY + 2}l-8 5', 5) + smile(19, 13)),
    'wink': ('ウインク', cheeks(.75) + eye(L) + arc(R) + smile(17, 12) + f'<path d="M164 {MY + 13}q14-3 12 9q-6 9-13 1z" fill="{B}"/>'),
    'calm': ('おだやか', cheeks(.6) + two(arc, h=11) + smile(12, 8)),
    'listen': ('きく', cheeks() + eye(L, EY, 25, (2, 0)) + eye(R, EY, 25, (2, 0)) + smile(12, 8)),
    'talk': ('はなす', cheeks() + two(eye) + openm(19, 24)),
    'pout': ('ぷんぷん', cheeks(.9, r=35) + two(eye, r=21) + brows(-7, 70) + frown(11, 8)),
}
DEFS = f'<defs><radialGradient id="rmc"><stop offset="0" stop-color="{B}"/><stop offset=".45" stop-color="{B}" stop-opacity=".75"/><stop offset="1" stop-color="{B}" stop-opacity="0"/></radialGradient></defs>'


def svg(name, bg=True, size=''):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 240" {size}>{DEFS}{"<rect width=320 height=240 fill=#fff7ea />" if bg else ""}<g transform="translate(0 14)">{FACES[name][1]}</g></svg>'
