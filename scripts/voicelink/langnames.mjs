// Names of the app's 20 translation languages in each of the 35 page languages (CLDR, via Node's Intl). Writes langnames.json.
//   node scripts/voicelink/langnames.mjs
import { writeFileSync } from 'node:fs';
const APP = ['ja', 'en', 'zh-Hans', 'zh-Hant', 'ko', 'es', 'fr', 'de', 'it', 'pt', 'ru', 'ar', 'hi', 'th', 'tr', 'vi', 'id', 'nl', 'pl', 'uk'];
const PAGES = ['ja', 'en', 'ar', 'ca', 'hr', 'cs', 'da', 'nl', 'fi', 'fr', 'de', 'el', 'he', 'hi', 'hu', 'id', 'it', 'ko', 'ms', 'nb', 'pl', 'pt', 'ro', 'ru', 'zh-Hans', 'sk', 'es', 'sv', 'th', 'zh-Hant', 'tr', 'uk', 'vi', 'ne', 'fil'];
// The Japanese names are the ones already on the published page.
const JA = ['日本語', '英語', '中国語（簡体字）', '中国語（繁体字）', '韓国語', 'スペイン語', 'フランス語', 'ドイツ語', 'イタリア語', 'ポルトガル語', 'ロシア語', 'アラビア語', 'ヒンディー語', 'タイ語', 'トルコ語', 'ベトナム語', 'インドネシア語', 'オランダ語', 'ポーランド語', 'ウクライナ語'];
const out = {};
for (const page of PAGES) {
  const names = new Intl.DisplayNames([page], { type: 'language', languageDisplay: 'standard', fallback: 'none' });
  out[page] = page === 'ja' ? JA : APP.map(code => {
    const name = names.of(code);
    if (!name) throw new Error(`${page}: no name for ${code}`);
    return name.charAt(0).toLocaleUpperCase(page) + name.slice(1);
  });
}
writeFileSync(new URL('./langnames.json', import.meta.url), '{\n' + Object.entries(out).map(([k, v]) => ` ${JSON.stringify(k)}: ${JSON.stringify(v)}`).join(',\n') + '\n}\n');
console.log(Object.keys(out).length, 'languages; en:', out.en.join(', '));
