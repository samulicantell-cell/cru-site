import re, sys, os
sys.path.insert(0, '/tmp/i18n')
from tr import FI, SV, ATTR, HEAD, SV_T

ROOT = sys.argv[1]
src = open(os.path.join(ROOT, 'index.html')).read()

# ---- base fixes (idempotent) ----
s = src
s = s.replace('src="./support.js"', 'src="/support.js"')
s = re.sub(r'(["\'(])assets/', r'\1/assets/', s)
VA = '<script>window.va=window.va||function(){(window.vaq=window.vaq||[]).push(arguments)};</script><script defer src="/_vercel/insights/script.js"></script>'
if '_vercel/insights' not in s:
    s = s.replace('</head>', VA + '\n</head>', 1)
HREF = ('<link rel="alternate" hreflang="en" href="https://cru.design/">'
        '<link rel="alternate" hreflang="fi" href="https://cru.design/fi">'
        '<link rel="alternate" hreflang="sv" href="https://cru.design/sv">'
        '<link rel="alternate" hreflang="x-default" href="https://cru.design/">')
if 'hreflang' not in s:
    s = s.replace('<link rel="canonical"', HREF + '\n<link rel="canonical"', 1)
# language from <html lang>
s = s.replace('grid: false, lang: "en" }', 'grid: false, lang: (document.documentElement.lang || "en").slice(0, 2) }')
if 'NY SÄSONG' not in s:
    s = s.replace('const T = fi ? {', 'const T = st.lang === "sv" ? ' + SV_T + ' : fi ? {', 1)

def switcher(cur):
    out = []
    for code, href in (('en', '/'), ('fi', '/fi'), ('sv', '/sv')):
        on = code == cur
        st = 'font-size:13px;padding:6px 11px;border-radius:999px;color:%s;background:%s' % (('#141413', '#fff') if on else ('#6B6861', 'transparent'))
        out.append('<a href="%s" hreflang="%s" lang="%s" style="%s"%s>%s</a>' % (href, code, code, st, ' aria-current="page"' if on else '', code.upper()))
    return '<span class="lsw" style="display:inline-flex;gap:2px;background:#ECEAE3;border-radius:999px;padding:3px" aria-label="Language">' + ''.join(out) + '</span>'

LSW_RE = re.compile(r'<span class="lsw"[^>]*>(?:<a [^>]*>[A-Z]{2}</a>)+</span>')
def put_switcher(h, cur):
    h = LSW_RE.sub('', h)
    anchor = '<a href="#demo" class="btn hd"'
    assert anchor in h
    return h.replace(anchor, switcher(cur) + anchor, 1)

base = put_switcher(s, 'en')
open(os.path.join(ROOT, 'index.html'), 'w').write(base)

def translate(h, lang, T):
    h = h.replace('<html lang="en">', '<html lang="%s">' % lang, 1)
    hd = HEAD[lang]
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % hd['title'], h, 1)
    h = re.sub(r'(<meta name="description" content=")[^"]*', r'\g<1>' + hd['desc'], h, 1)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\g<1>' + hd['ogt'], h, 1)
    h = re.sub(r'(<meta property="og:description" content=")[^"]*', r'\g<1>' + hd['ogd'], h, 1)
    h = h.replace('<meta property="og:url" content="https://cru.design/">', '<meta property="og:url" content="https://cru.design/%s">' % lang)
    h = h.replace('<link rel="canonical" href="https://cru.design/">', '<link rel="canonical" href="https://cru.design/%s">' % lang)
    h = h.replace('<meta property="og:type" content="website">', '<meta property="og:type" content="website"><meta property="og:locale" content="%s">' % ('fi_FI' if lang == 'fi' else 'sv_FI'))
    # body only for text
    i = h.find('<body>'); j = h.find('<script type="text/x-dc"')
    body = h[i:j]
    missing = []
    for en, loc in sorted(T.items(), key=lambda kv: -len(kv[0])):
        pat = re.compile(r'(>\s*)' + re.escape(en) + r'(\s*<)')
        body, n = pat.subn(lambda m: m.group(1) + loc + m.group(2), body)
        if n == 0:
            missing.append(en)
    for en, loc in ATTR[lang].items():
        body = re.sub(r'((?:aria-label|alt|title)=")' + re.escape(en) + '"', r'\g<1>' + loc + '"', body)
    body = body.replace('href="/privacy"', 'href="/%s/privacy"' % lang)
    h = h[:i] + body + h[j:]
    h = put_switcher(h, lang)
    if missing:
        print(lang, 'MISSING:', missing)
    return h

for lang, T in (('fi', FI), ('sv', SV)):
    os.makedirs(os.path.join(ROOT, lang), exist_ok=True)
    open(os.path.join(ROOT, lang, 'index.html'), 'w').write(translate(base, lang, T))
print('ok')
