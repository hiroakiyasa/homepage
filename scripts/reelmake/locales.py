"""The 35 page languages of the Reel Make page."""
# code: (folder, App Store country or '' for the store's own choice, app screenshot language, og:locale)
# China and Russia: the app is not distributed there, so those pages never point at the cn / ru stores.
LOCALES = {
    'ja': ('', 'jp', 'ja', 'ja_JP'), 'en': ('en', '', 'en', 'en_US'), 'ar': ('ar', '', 'ar', 'ar_SA'), 'ca': ('ca', '', 'en', 'ca_ES'),
    'hr': ('hr', 'hr', 'en', 'hr_HR'), 'cs': ('cs', 'cz', 'en', 'cs_CZ'), 'da': ('da', 'dk', 'en', 'da_DK'), 'nl': ('nl', 'nl', 'en', 'nl_NL'),
    'fi': ('fi', 'fi', 'en', 'fi_FI'), 'fr': ('fr', 'fr', 'fr', 'fr_FR'), 'de': ('de', 'de', 'de', 'de_DE'), 'el': ('el', 'gr', 'en', 'el_GR'),
    'he': ('he', 'il', 'en', 'he_IL'), 'hi': ('hi', 'in', 'hi', 'hi_IN'), 'hu': ('hu', 'hu', 'en', 'hu_HU'), 'id': ('id', 'id', 'en', 'id_ID'),
    'it': ('it', 'it', 'it', 'it_IT'), 'ko': ('ko', 'kr', 'ko', 'ko_KR'), 'ms': ('ms', 'my', 'en', 'ms_MY'), 'nb': ('nb', 'no', 'en', 'nb_NO'),
    'pl': ('pl', 'pl', 'en', 'pl_PL'), 'pt': ('pt-br', 'br', 'pt', 'pt_BR'), 'ro': ('ro', 'ro', 'en', 'ro_RO'), 'ru': ('ru', '', 'ru', 'ru_RU'),
    'zh-Hans': ('zh-hans', '', 'zh', 'zh_CN'), 'sk': ('sk', 'sk', 'en', 'sk_SK'), 'es': ('es', '', 'es', 'es_ES'), 'sv': ('sv', 'se', 'en', 'sv_SE'),
    'th': ('th', 'th', 'th', 'th_TH'), 'zh-Hant': ('zh-hant', 'tw', 'zh', 'zh_TW'), 'tr': ('tr', 'tr', 'tr', 'tr_TR'), 'uk': ('uk', 'ua', 'en', 'uk_UA'),
    'vi': ('vi', 'vn', 'vi', 'vi_VN'), 'ne': ('ne', 'np', 'en', 'ne_NP'), 'fil': ('fil', 'ph', 'en', 'fil_PH'),
}
# The languages the app's screens, scripts and voices support (apps/mobile/src/i18n.ts in the app).
APP_LANGS = ('ja', 'en', 'zh-Hans', 'zh-Hant', 'ko', 'es', 'pt', 'fr', 'de', 'it', 'ru', 'ar', 'hi', 'th', 'vi', 'tr')
RTL = ('ar', 'he')
APP_ID = '6779420680'


def page_path(code):
    folder = LOCALES[code][0]
    return f'/{folder}/reelmake.html' if folder else '/reelmake.html'


def store_url(code):
    country = LOCALES[code][1]
    return f'https://apps.apple.com/{country + "/" if country else ""}app/id{APP_ID}'
