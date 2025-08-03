from django.conf import global_settings


def get_flag_emoji(lang_code):
    """
    Converts a language code like 'en-gb' or 'pt-br' to a flag emoji.
    """
    if '-' in lang_code:
        country_code = lang_code.split('-')[1].upper()
    else:
        # Fallback to default (use language code or default country)
        default_country_map = {
            'en': 'US',
            'fr': 'FR',
            'es': 'ES',
            'bn': 'BD',
            'pt': 'PT',
        }
        country_code = default_country_map.get(lang_code, 'UN')

    # Convert to regional indicator symbols 🇺🇳
    return ''.join(chr(127397 + ord(c)) for c in country_code)

for code, name in global_settings.LANGUAGES:
    flag = get_flag_emoji(code)
    print(f"{flag} {name}")
