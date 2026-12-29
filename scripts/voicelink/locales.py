"""The 35 page languages of the VoiceLink page: folder, text direction, store country, app screenshot language."""
# code: (folder, store country or '' when no single country fits, screenshot language in the app, og:locale)
LOCALES = {
    'ja': ('', 'jp', 'ja', 'ja_JP'), 'en': ('en', '', 'en', 'en_US'), 'ar': ('ar', '', 'ar', 'ar_SA'), 'ca': ('ca', '', 'ca', 'ca_ES'),
    'hr': ('hr', 'hr', 'hr', 'hr_HR'), 'cs': ('cs', 'cz', 'cs', 'cs_CZ'), 'da': ('da', 'dk', 'da', 'da_DK'), 'nl': ('nl', 'nl', 'nl', 'nl_NL'),
    'fi': ('fi', 'fi', 'fi', 'fi_FI'), 'fr': ('fr', 'fr', 'fr', 'fr_FR'), 'de': ('de', 'de', 'de', 'de_DE'), 'el': ('el', 'gr', 'el', 'el_GR'),
    'he': ('he', 'il', 'he', 'he_IL'), 'hi': ('hi', 'in', 'hi', 'hi_IN'), 'hu': ('hu', 'hu', 'hu', 'hu_HU'), 'id': ('id', 'id', 'id', 'id_ID'),
    'it': ('it', 'it', 'it', 'it_IT'), 'ko': ('ko', 'kr', 'ko', 'ko_KR'), 'ms': ('ms', 'my', 'ms', 'ms_MY'), 'nb': ('nb', 'no', 'nb', 'nb_NO'),
    'pl': ('pl', 'pl', 'pl', 'pl_PL'), 'pt': ('pt-br', 'br', 'pt-BR', 'pt_BR'), 'ro': ('ro', 'ro', 'ro', 'ro_RO'), 'ru': ('ru', 'ru', 'ru', 'ru_RU'),
    'zh-Hans': ('zh-hans', 'cn', 'zh-Hans', 'zh_CN'), 'sk': ('sk', 'sk', 'sk', 'sk_SK'), 'es': ('es', '', 'es', 'es_ES'), 'sv': ('sv', 'se', 'sv', 'sv_SE'),
    'th': ('th', 'th', 'th', 'th_TH'), 'zh-Hant': ('zh-hant', 'tw', 'zh-Hant', 'zh_TW'), 'tr': ('tr', 'tr', 'tr', 'tr_TR'), 'uk': ('uk', 'ua', 'uk', 'uk_UA'),
    'vi': ('vi', 'vn', 'vi', 'vi_VN'), 'ne': ('ne', 'np', 'en', 'ne_NP'), 'fil': ('fil', 'ph', 'en', 'fil_PH'),
}
RTL = ('ar', 'he')
APP_ID = '6746684736'


def page_path(code):
    folder = LOCALES[code][0]
    return f'/{folder}/voicelink.html' if folder else '/voicelink.html'


def store_url(code, tracked=True):
    country = LOCALES[code][1]
    url = f'https://apps.apple.com/{country + "/" if country else ""}app/id{APP_ID}'
    return url + (f'?ct=web_voicelink_{code.lower()}&mt=8' if tracked else '')
