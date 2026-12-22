"""Links from the hand-made pages to /car-concierge/parking/ (parking price pages). Every target is checked before it is written."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOP = ('', '全国の駐車場料金相場')
CITIES = [('tokyo', '東京都'), ('tokyo/13104', '新宿区'), ('tokyo/13113', '渋谷区'), ('kanagawa/14103', '横浜市西区'), ('aichi/23106', '名古屋市中区'),
          ('osaka/27127', '大阪市北区'), ('kyoto/26104', '京都市中京区'), ('hyogo/28110', '神戸市中央区'), ('hokkaido/01101', '札幌市中央区'), ('miyagi/04101', '仙台市青葉区'),
          ('hiroshima/34101', '広島市中区'), ('fukuoka/40133', '福岡市中央区'), ('ishikawa/17201', '金沢市')]


def anchors(cls=''):
    out = []
    for slug, name in [TOP] + CITIES:
        path = f'car-concierge/parking/{slug}/'.replace('//', '/')
        assert (ROOT / path / 'index.html').is_file(), path
        out.append(f'<a{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} href="/{path}">{name if not slug else name + "の駐車場料金"}</a>')
    return ''.join(out)
