"""Check translation files against en.json. Standard library only; a translator can run it alone.

  python3 scripts/voicelink/check.py            every file in i18n/
  python3 scripts/voicelink/check.py de fr      only these languages
"""
import json, re, sys
from pathlib import Path
from locales import LOCALES

ROOT = Path(__file__).resolve().parents[2]
I18N = ROOT / 'scripts/voicelink/i18n'
MARK = re.compile(r'\{[^{}]*\}')
KANA = re.compile('[\u3041-\u309f\u30a1-\u30fa\u30fc-\u30ff]')
KEEP = ('VoiceLink', 'App Store', 'Apple Watch', 'Apple Intelligence', 'iPhone', 'iPad', 'iOS', 'Siri', 'Pro', 'Markdown', 'Word', 'PDF', 'Dynamic Island', 'Zoom', 'YouTube', '2.1.0')
NUMBERS = re.compile(r'\d+')


def load(code):
    return json.loads((I18N / f'{code}.json').read_text())


def problems(code):
    if code not in LOCALES:
        return [f'{code}: not one of the page languages ({", ".join(LOCALES)})']
    try:
        source, target, japanese = load('en'), load(code), load('ja')
    except (OSError, ValueError) as e:
        return [f'{code}: cannot read the file: {e}']
    out = [f'{code}: missing key {k}' for k in source if k not in target] + [f'{code}: unknown key {k}' for k in target if k not in source]
    for key, value in target.items():
        if key not in source:
            continue
        original = source[key]
        if not isinstance(value, str) or not value.strip():
            out.append(f'{code}: {key}: empty or not text')
            continue
        # The Japanese rating line carries the number of ratings, which no other language shows.
        if sorted(MARK.findall(value)) != sorted(MARK.findall(original)) and (code, key) != ('ja', 'hero.ratingNote'):
            out.append(f'{code}: {key}: variables must be {MARK.findall(original)}')
        if re.search(r'<[^>]*>|&[a-z#0-9]+;', value):
            out.append(f'{code}: {key}: write plain text, without tags or entities')
        if value.count('\n') > original.count('\n') + 1:
            out.append(f'{code}: {key}: too many line breaks')
        if code != 'ja' and KANA.search(value):
            out.append(f'{code}: {key}: Japanese kana left in the translation')
        for name in KEEP:
            # "Pro" is also the start of ordinary words, so only the whole word counts.
            # Only names that both the English and the Japanese wording use are required.
            word = rf'(?<![A-Za-z]){re.escape(name)}(?![a-z])'
            if code != 'ja' and re.search(word, original) and re.search(word, japanese.get(key, '')) and name not in value:
                out.append(f'{code}: {key}: keep the name "{name}" as it is')
    return out


def main(codes):
    codes = codes or sorted(p.stem for p in I18N.glob('*.json'))
    found = [p for c in codes for p in problems(c)]
    print('\n'.join(found) if found else f'translations OK: {", ".join(codes)} ({len(load("en"))} keys each)')
    return int(bool(found))


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
