import re

SLUG_RE = re.compile(r'^(?!.*--)[a-z0-9][a-z0-9-]{1,28}[a-z0-9]$')
RESERVED_SLUGS = {'admin', 'api', 'app', 'b', 'blog', 'dashboard', 'docs', 'help', 'login','logout', 'register', 'settings', 'static', 'status', 'support', 'www','assets', 'about', 'pricing', 'vitrina', 'new', 'null', 'undefined',}
SLUG_FORMAT_MESSAGE = 'Адрес: 3–30 символов, строчные латинские буквы, цифры и дефис, без дефиса в начале, в конце и без двойного дефиса'

def check_slug(slug:str)->str | None:
    if not SLUG_RE.fullmatch(slug):
        return SLUG_FORMAT_MESSAGE
    if slug in RESERVED_SLUGS:
        return 'Этот адрес зарезервирован'
    return None