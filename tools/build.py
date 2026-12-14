import os, json, re, hashlib, urllib.request, html as _html
# Gradnja strani: python3 tools/build.py  (iz korena repozitorija ali od kjerkoli)
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Verzija CSS/JS = vsebina datotek (spremeni se samo, ko se spremenijo datoteke)
ASSET_V = hashlib.sha1(b''.join(open(os.path.join(OUT, f), 'rb').read() for f in
    ['assets/css/style.css', 'assets/js/site.js', 'assets/js/consent.js', 'assets/js/config.js'])).hexdigest()[:10]
CHECK = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#01798C" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
SHIELD = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#01798C" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l7 3v5.5c0 4.2-2.9 7.9-7 9.5-4.1-1.6-7-5.3-7-9.5V6z"/><path d="M8.8 12.2l2.2 2.2 4.2-4.4"/></svg>'
CART = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#01798C" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 4h2l2.4 11h11l2-8H6.3"/><circle cx="9.5" cy="19.5" r="1.4"/><circle cx="17" cy="19.5" r="1.4"/></svg>'
STAR = '<svg width="16" height="16" viewBox="0 0 24 24" fill="#E39B0B" aria-hidden="true"><path d="M12 2.8l2.8 5.9 6.4.9-4.7 4.5 1.2 6.4L12 17.4 6.3 20.5l1.2-6.4L2.8 9.6l6.4-.9z"/></svg>'
_SP = 'M12 2.8l2.8 5.9 6.4.9-4.7 4.5 1.2 6.4L12 17.4 6.3 20.5l1.2-6.4L2.8 9.6l6.4-.9z'
_sid = [0]
def stars_html(rating):
    out = ''
    for i in range(1, 6):
        if rating >= i:
            out += f'<svg width="16" height="16" viewBox="0 0 24 24" fill="#E39B0B" aria-hidden="true"><path d="{_SP}"/></svg>'
        elif rating >= i - 0.5:
            _sid[0] += 1; g = f'hs{_sid[0]}'
            out += (f'<svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><defs><linearGradient id="{g}"><stop offset="50%" stop-color="#E39B0B"/>'
                    f'<stop offset="50%" stop-color="#C9D3D5"/></linearGradient></defs><path d="{_SP}" fill="url(#{g})"/></svg>')
        else:
            out += f'<svg width="16" height="16" viewBox="0 0 24 24" fill="#C9D3D5" aria-hidden="true"><path d="{_SP}"/></svg>'
    label = ('%g' % rating)
    return f'<span class="stars" role="img" aria-label="{label} out of 5 stars">{out}</span>'
STARS = '<span class="stars" role="img" aria-label="5 out of 5 stars">' + STAR*5 + '</span>'
PLAY = '<span class="play" aria-hidden="true"><svg width="28" height="28" viewBox="0 0 24 24" fill="#01798C"><path d="M8 5.5v13l11-6.5z"/></svg></span>'
def icon(d): return f'<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#01798C" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
I_USERS = icon('<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.8-3.6 3.4-5.5 6.5-5.5s5.7 1.9 6.5 5.5"/><path d="M16 4.8a3.5 3.5 0 010 6.4M18.5 14.8c1.6.8 2.6 2.5 3 5.2"/>')
I_VIDEO = icon('<rect x="2.5" y="6" width="13" height="12" rx="2"/><path d="M15.5 10.5l6-3.5v10l-6-3.5z"/>')
I_TREND = icon('<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>')
I_LOCK = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#01798C" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4.5" y="10.5" width="15" height="10" rx="2"/><path d="M8 10.5V7.5a4 4 0 018 0v3"/></svg>'

BADGE_T = '<img class="badge-img" src="/assets/img/badge-verified-tester.png" alt="Authentic Verified Tester" width="260" height="77">'
BADGE_P = '<img class="badge-img" src="/assets/img/badge-verified-purchase.png" alt="Authentic Verified Purchase" width="260" height="77">'
def badge_for(label): return BADGE_T if 'Tester' in label else BADGE_P

UP = 'https://aboutbuzz.com/wp-content/uploads/'
PLAYBTN = '<svg width="28" height="28" viewBox="0 0 24 24" fill="#01798C" aria-hidden="true"><path d="M8 5.5v13l11-6.5z"/></svg>'
def video_player(cls, poster, video, badge_html, label, stars=True, tone='', rating=5, lang=''):
    st = stars_html(rating) if stars else ''
    lc = f'<span class="lang-chip">{lang}</span>' if lang else ''
    bg = f' style="background:{tone}"' if tone else ''
    return (f'<div class="player {cls}" data-video="{UP}{video}"{bg}>'
            f'<img class="poster" src="{UP}{poster}" alt="" width="576" height="1024" loading="lazy">'
            f'<button type="button" class="play" aria-label="Play video review: {label}">{PLAYBTN}</button>{st}{lc}{badge_html}</div>')

NAV = [('/pricing/','Pricing'),('/howitworks/','How it works'),('/about/','About us'),('/video-reviews/','Video reviews')]

def header(cur):
    links = '\n'.join(f'<a href="{h}"{" aria-current=\"page\"" if h==cur else ""}>{t}</a>' for h,t in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
<div class="wrap">
<a class="logo" href="/"><img src="/assets/img/logo.png" alt="aboutbuzz" width="173" height="32"></a>
<button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="Open menu"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
<nav class="nav" id="site-nav" aria-label="Main">
{links}
<a class="nav-cta" href="https://upload.aboutbuzz.com" data-link="becomeTester">Become our tester</a>
</nav>
</div>
</header>'''

FUND = '''<div class="funding">
<a class="funding-eu" href="https://evropskasredstva.si/"><img src="/assets/img/eu-cofunded.png" alt="Co-funded by the European Union" width="562" height="120"></a>
<img src="/assets/img/ifeel-slovenia.png" alt="I feel Slovenia" width="240" height="120">
<img src="/assets/img/logo-sps.png" alt="Slovene Enterprise Fund" width="262" height="107">
<img src="/assets/img/logo-mgts.png" alt="Republic of Slovenia, Ministry of the Economy, Labour and Sport" width="533" height="106">
</div>'''

FUND_FOOT = FUND

FOOTER = '''<footer class="site-footer">
<div class="wrap">
<div class="foot-cols">
<div class="foot-col">
<div class="logo"><img src="/assets/img/logo-white.png" alt="aboutbuzz" width="152" height="28"></div>
<div>Cluekit d.o.o.<br>Podbreznik 13<br>8000 Novo mesto, Slovenia</div>
<div>info@aboutbuzz.com</div>
</div>
<div class="foot-col">
<div class="foot-label">Legal</div>
<a href="https://aboutbuzz.com/wp-content/uploads/2026/04/Creator-Terms-of-Service.pdf">Creator Terms of Service</a>
<a href="https://aboutbuzz.com/wp-content/uploads/2026/04/Aboutbuzz-Trust-Verification-Policy.pdf">Aboutbuzz Trust &amp; Verification Policy</a>
<a href="https://aboutbuzz.com/wp-content/uploads/2026/04/Data-Processing-Notice.pdf">Data Processing Notice</a>
<button type="button" class="linklike" data-cookie-settings>Cookie settings</button>
</div>
<div class="foot-col">
<div class="foot-label">Follow</div>
<a href="https://www.facebook.com/aboutbuzz">Facebook</a>
<a href="https://www.instagram.com/aboutbuzz_reviews">Instagram</a>
<a href="https://www.tiktok.com/@aboutbuzz_reviews">TikTok</a>
</div>
</div>
<div class="foot-legal">
<div>Aboutbuzz is listed on the Register of Innovative Start-up Companies.</div>
<div>The development of the aboutbuzz.com platform is co-funded by the European Union from the European Regional Development Fund and by the Republic of Slovenia, through the Slovene Enterprise Fund (P2 programme). <a href="https://www.startup.si/en-us/startup-map/startups-scaleups/buzztik" style="color:var(--foot-link)">About the project</a></div>
{FUND_FOOT}
<div>2026 © Cluekit d.o.o. All Rights Reserved</div>
</div>
</div>
</footer>
<script src="/assets/js/config.js?v=__ASSET_V__"></script>
<script src="/assets/js/site.js?v=__ASSET_V__"></script>
<script src="/assets/js/consent.js?v=__ASSET_V__"></script>
</body>
</html>
'''.replace('{FUND_FOOT}', FUND_FOOT)

def page(fn, title, desc, cur, body):
    html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="claude:viewport-fit-sides" content="cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="msvalidate.01" content="980AA6609DC546D6D42ADEC855EAA6E1">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:url" content="https://aboutbuzz.com{fn}">
<meta property="og:image" content="https://aboutbuzz.com/assets/img/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="https://aboutbuzz.com{fn}">
<link rel="icon" type="image/png" href="/assets/img/favicon.png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@500;600;700&display=swap">
<link rel="stylesheet" href="/assets/css/style.css?v={ASSET_V}">
</head>
<body>
{header(cur)}
<main id="main">
{body}
</main>
{FOOTER}'''
    d = os.path.join(OUT, fn.strip('/'))
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w').write(html.replace('__ASSET_V__', ASSET_V))

def faq(items):
    return '<div class="faq">' + ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in items) + '</div>'

# Stranke, ki video mnenja aboutbuzz že uporabljajo na svoji strani (»See this in action«)
LIVE_CLIENTS = [  # (znamka na aboutbuzz, opis, stran s pripomočkom, prikazana domena)
    ('SmartNinja', 'Real student stories reduce hesitation and show the true value of learning to code.', 'https://smartninja.si/programiranje-za-zacetnike-python/', 'smartninja.si'),
    ('LaliCup', 'Honest videos about cups and period underwear answer the questions shoppers are shy to ask.', 'https://lalicup.si/', 'lalicup.si'),
    ('Marivelle', 'Customers show their hair results on the product page, right where the buying decision happens.', 'https://marivelle.eu/products/her-hairboost-za-sijoce-in-zdrave-lase', 'marivelle.eu'),
    ('Fiderma Slovenija', 'Verified testers share how dermatological skincare works on real, sensitive skin.', 'https://msl-pharma.si/', 'msl-pharma.si'),
    ('Evolve Garden', 'Videos show microgreens growing at home, proving how simple the kit really is.', 'https://evolvegarden.com/', 'evolvegarden.com'),
    ('Igrače za otroke', 'Demonstration videos show toys in action, giving parents instant confidence in quality.', 'https://igracezaotroke.si/product/lov-na-zaklad/', 'igracezaotroke.si'),
    ('Buzztik', 'Authentic creator content bridges the gap between social media hype and real experience.', 'https://buzztik.com/', 'buzztik.com'),
]
LIVE_BY_BRAND = {b: (u, d) for b, _, u, d in LIVE_CLIENTS}

def live_section(head=True):
    cards = ''.join(
        f'<div class="card live-card"><h3>{E(b)}</h3><p>{E(t)}</p>'
        f'<a href="{E(u)}" target="_blank" rel="noopener">See it live on {E(d)} <span aria-hidden="true">↗</span></a>'
        f'<a class="live-reviews" href="/brands/{slugify(b)}/">Read {E(b)} video reviews</a></div>'
        for b, t, u, d in LIVE_CLIENTS)
    h = ('<div class="section-head"><div class="eyebrow">In live use</div><h2>See this in action</h2>'
         '<p>These brands already show aboutbuzz video reviews on their own websites. Visit them to see how the reviews look and work for real shoppers.</p></div>') if head else ''
    return f'<section class="band"><div class="wrap">{h}<div class="grid grid--3 live-grid">{cards}</div></div></section>'

def cta(h, p, label, href, link=None):
    dl = f' data-link="{link}"' if link else ''
    return f'''<section class="band band--soft cta-band">
<div class="wrap">
<div class="stack"><h2>{h}</h2><p class="lead">{p}</p></div>
<a class="btn btn--primary" href="{href}"{dl}>{label}</a>
</div>
</section>'''

TRUST = f'''<section class="band band--dark">
<div class="wrap">
<div class="section-head"><div class="eyebrow">Verified</div><h2>Two registered trust badges. Zero legal guesswork.</h2><p>The EU Omnibus Directive requires stores to disclose how reviews are verified. Every aboutbuzz video carries its source on the player.</p></div>
<div class="trust">
<div class="card"><img class="trust-badge" src="/assets/img/badge-verified-tester.png" alt="Authentic Verified Tester" width="260" height="77"><p>Sourced through single-use store promo codes and filmed by our vetted tester community.{{T}}</p></div>
<div class="card"><img class="trust-badge" src="/assets/img/badge-verified-purchase.png" alt="Authentic Verified Purchase" width="260" height="77"><p>Uploaded directly by genuine paying buyers through your brand's own post-purchase upload link.</p></div>
</div>
</div>
</section>'''

def review_card(badge, tone, useful, text, brand, poster='', video='', lang='Slovenian'):
    u = f'<span>{useful} useful</span>' if useful else ''
    media = video_player('', poster, video, badge_for(badge), brand, stars=False, tone=tone, lang=lang) if video else f'<div class="player" style="background:{tone}">{PLAY}{badge_for(badge)}</div>'
    return f'''<article class="review">{media}
<div class="review-body"><div class="review-meta">{STARS}{u}</div><p>{text}</p><div class="review-brand">{brand}</div></div></article>'''

# ---------- VIDEO REVIEWS
# Ocene se ob gradnji preberejo iz WordPressa in vpišejo v HTML (besedilo, transkript, schema.org),
# da jih preberejo Google in AI boti brez JavaScripta. Glej CLAUDE.md.
STORIES = 'https://aboutbuzz.com/wp-json/aboutbuzz-public/v1/stories?per_page=100&page={}'
SNAPSHOT = os.path.join(OUT, 'assets/data/reviews.json')
LANG_NAMES = {'Slovenščina': 'Slovenian', 'Angleščina': 'English', 'Nemščina': 'German', 'Ruščina': 'Russian'}
LANG_CODES = {'Slovenian': 'sl', 'English': 'en', 'German': 'de', 'Russian': 'ru', 'Latvian': 'lv', 'Turkish': 'tr', 'Croatian': 'hr', 'Italian': 'it'}

def fetch_reviews():
    out = []
    try:
        for n in range(1, 21):
            req = urllib.request.Request(STORIES.format(n), headers={'User-Agent': 'aboutbuzz-site-build'})
            d = json.load(urllib.request.urlopen(req, timeout=60))
            rs = d.get('reviews', [])
            out += rs
            if len(rs) < 100: break
        if out:
            json.dump(out, open(SNAPSHOT, 'w'), ensure_ascii=False)
            return out
    except Exception as e:
        print('WARN: WordPress ni dosegljiv, uporabljam zadnjo shranjeno kopijo:', e)
    try: return json.load(open(SNAPSHOT))
    except Exception: return []

def brand_language():
    try:
        cfg = open(os.path.join(OUT, 'assets/js/config.js')).read()
        block = re.search(r'brandLanguage:\s*\{([^}]*)\}', cfg).group(1)
        return dict(re.findall(r"'([^']+)'\s*:\s*'([^']+)'", block))
    except Exception: return {}

# Videi, pri katerih je v WordPressu (polje Watermark video) vpisan izvirnik brez vodnega žiga,
# na strežniku pa obstaja različica z žigom. Javno se vedno pokaže različica z žigom (glej CLAUDE.md).
UP_BASE = 'https://aboutbuzz.com/wp-content/uploads/'
WATERMARK_FIX = {7192: '2026/09', 7144: '2026/09', 4015: '2026/09', 6531: '2026/05', 6529: '2026/05',
                 6011: '2026/04', 6005: '2026/04', 5988: '2026/04', 3899: '2026/09', 3895: '2026/09',
                 3887: '2026/09', 3885: '2026/09', 2613: '2026/09', 1764: '2026/05', 1729: '2026/05', 6426: '2026/06'}
_wm_ok = {}
def watermarked(rid, current):
    name = (current or '').split('/')[-1].lower()
    if rid not in WATERMARK_FIX or 'watermark' in name: return current
    url = f'{UP_BASE}{WATERMARK_FIX[rid]}/watermarked-{rid}.mp4'
    if url not in _wm_ok:
        try:
            req = urllib.request.Request(url, method='HEAD', headers={'User-Agent': 'aboutbuzz-site-build'})
            _wm_ok[url] = urllib.request.urlopen(req, timeout=30).status == 200
        except Exception: _wm_ok[url] = False
    return url if _wm_ok[url] else current

BRAND_ALIASES = {'Loconatura': 'Loco Natura', 'Locoshark': 'Loco Shark',
                 'Marivelle, His Hairboost': 'Marivelle', 'igracezaotroke.si': 'Igrače za otroke'}
def slugify(t):
    t = t.lower()
    for a, b in (('č','c'),('š','s'),('ž','z'),('ć','c'),('đ','d'),('&','and')): t = t.replace(a, b)
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')
def brand_link(brand):
    """Ime znamke na kartici vodi na profil znamke /brands/<slug>/."""
    if not brand or brand.isdigit() or not slugify(brand): return f'<div class="review-brand">{E(brand)}</div>'
    return f'<a class="review-brand" href="/brands/{slugify(brand)}/">{E(brand)}</a>'

def norm(r, bl):
    bad = lambda v: not v or v in ('0', 'Array')
    r = dict(r)
    if bad(r.get('category')): r['category'] = ''
    if bad(r.get('brand')): r['brand'] = ''
    r['brand'] = BRAND_ALIASES.get(r['brand'].strip(), r['brand'].strip())
    r['video'] = watermarked(r.get('id'), r.get('video', ''))
    r['lang'] = bl.get(r['brand']) or LANG_NAMES.get(r.get('lang'), r.get('lang') or '')
    return r

E = lambda t: _html.escape(str(t or ''), quote=True)

def review_article(r, i):
    tone = ['#0E2A30', '#01798C', '#015566'][i % 3]
    brand, text, tx, lang = r.get('brand', ''), r.get('text', ''), r.get('transcript', ''), r.get('lang', '')
    label = f'Video review{" of " + brand if brand else ""}'
    poster = f'<img class="poster" src="{E(r["poster"])}" alt="{E(label)}" width="576" height="1024" loading="lazy">' if r.get('poster') else ''
    play = f'<button type="button" class="play" aria-label="Play {E(label)}">{PLAYBTN}</button>' if r.get('video') else ''
    dv = f' data-video="{E(r["video"])}"' if r.get('video') else ''
    chip = f'<span class="lang-chip">{E(lang)}</span>' if lang else ''
    useful = f'<span>{int(r.get("useful") or 0)} useful</span>' if r.get('useful') else ''
    rating = float(r.get('rating') or 5)
    trans = f'<details class="transcript"><summary>Transcript</summary><p>{E(tx)}</p></details>' if tx else ''
    q = ' '.join([text, brand, tx]).lower()
    return (f'<article class="review" data-cat="{E(r.get("category",""))}" data-lang="{E(lang)}" data-q="{E(q)}">'
            f'<div class="player"{dv} style="background:{tone}">{poster}{play}{chip}{badge_for(r.get("badge",""))}</div>'
            f'<div class="review-body"><div class="review-meta">{stars_html(rating if rating % 1 else int(rating))}{useful}</div>'
            f'<p>{E(text)}</p>{trans}{brand_link(brand)}</div></article>')

def video_jsonld(rs):
    items = []
    for i, r in enumerate(rs, 1):
        if not r.get('video') or not r.get('poster'): continue
        brand = r.get('brand') or 'a product'
        v = {'@type': 'VideoObject',
             'name': f'{r.get("badge","Verified")} video review: {brand}',
             'description': r.get('text') or f'Video review of {brand}',
             'thumbnailUrl': r['poster'], 'contentUrl': r['video'],
             'uploadDate': r.get('date') or '2026-01-01T00:00:00+01:00',
             'publisher': {'@type': 'Organization', 'name': 'aboutbuzz', 'url': 'https://aboutbuzz.com/',
                           'logo': {'@type': 'ImageObject', 'url': 'https://aboutbuzz.com/assets/img/logo.png'}}}
        if r.get('lang') in LANG_CODES: v['inLanguage'] = LANG_CODES[r['lang']]
        if r.get('transcript'): v['transcript'] = r['transcript']
        if r.get('brand'): v['about'] = {'@type': 'Brand', 'name': r['brand']}
        items.append({'@type': 'ListItem', 'position': len(items) + 1, 'item': v})
    data = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Verified video reviews collected by aboutbuzz', 'itemListElement': items}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + '</script>'

_bl = brand_language()
REVIEWS = [norm(r, _bl) for r in fetch_reviews()]
N_BRANDS = len({r.get('brand') for r in REVIEWS if r.get('brand') and not str(r.get('brand')).isdigit()})
print('video reviews:', len(REVIEWS), '| with transcript:', sum(1 for r in REVIEWS if r.get('transcript')))

# ---------- HOME
# Razdelek "Reviews in your customers' language": trije jeziki (ID-ji ocen iz WordPressa)
HOME_PICKS = [6572, 4015, 7395]   # Podim (English), PetsyLab (German), LaliCup (Slovenian)
_by_id = {r.get('id'): r for r in REVIEWS}
HOME_REVIEWS = '\n'.join(review_article(_by_id[i], n) for n, i in enumerate(HOME_PICKS) if i in _by_id)

home = f'''<section class="hero">
<div class="wrap">
<div class="hero-copy">
<div class="eyebrow">Video reviews for online stores</div>
<h1>Authentic video reviews for your website</h1>
<p class="lead">We find people to try your products, collect their honest video reviews, and help you show them on your website. We handle the work; you get the trust.</p>
<div class="btn-row"><a class="btn btn--primary" href="https://upload.aboutbuzz.com" data-link="freeSignup">Get 4 free video reviews</a><a class="btn btn--ghost" href="/howitworks/">See how it works</a></div>
<ul class="checks">
<li>{CHECK}No credit card needed to start</li>
<li>{CHECK}Shopify, WooCommerce &amp; any website</li>
<li>{CHECK}Testers in your target market &amp; language</li>
</ul>
</div>
<div class="hero-visual">
{video_player('player--a','2026/09/screenshot-6533-576x1024.jpg','2026/09/watermarked-6533.mp4',BADGE_P,'Podim conference, in English',rating=5,lang='English')}
{video_player('player--b','2026/09/screenshot-4015-576x1024.jpg','2026/09/watermarked-4015.mp4',BADGE_P,'PetsyLab supplement, in German',rating=4,lang='German')}
</div>
</div>
</section>

<section class="band band--dark stat-band">
<div class="wrap">
<div class="big-number">+46%</div>
<div class="stack">
<div class="eyebrow">Real A/B test on SmartNinja's website</div>
<h2>higher conversion rate for visitors who saw aboutbuzz video reviews</h2>
<p>5.2% of visitors who saw the video reviews converted, compared with 3.6% of visitors who didn't. Shoppers who see the product in real use hesitate less and act sooner.</p>
<div><a class="btn btn--light" href="https://upload.aboutbuzz.com" data-link="freeSignup">Get 4 free video reviews</a></div>
</div>
</div>
</section>

<section class="band band--white">
<div class="wrap">
<div class="grid grid--3">
<div class="card"><div class="icon-tile">{I_USERS}</div><div class="eyebrow">Get</div><h3>Verified testers, not actors</h3><p>We match your brand with real people who test your product in the real world.</p></div>
<div class="card"><div class="icon-tile">{I_VIDEO}</div><div class="eyebrow">Showcase</div><h3>Video proof on autopilot</h3><p>Our verified testers record and submit high-quality proof, delivered to your dashboard in record time.</p></div>
<div class="card"><div class="icon-tile">{I_TREND}</div><div class="eyebrow">Convert</div><h3>Turn visitors into buyers</h3><p>90% of customers trust video reviews more than text. Show them real people testing your products to simplify their buying decision.</p></div>
</div>
</div>
</section>

<section class="band" id="reviews">
<div class="wrap">
<div class="section-head"><h2>Reviews in your customers' language</h2><p>We recruit verified testers in your specific target country and local language, so reviews look and sound completely natural to your local buyers.</p></div>
<div class="grid grid--3">
{HOME_REVIEWS}
</div>
<p style="margin-top:32px"><a class="btn btn--primary" href="/video-reviews/">Explore 300+ authentic reviews we've collected</a></p>
</div>
</section>

<section class="band band--white" id="how">
<div class="wrap">
<div class="section-head"><div class="eyebrow">How it works</div><h2>From promo code to on-site video in 3 steps</h2><p>We handle tester sourcing, verification, hosting and compliance badges.</p></div>
<div class="grid grid--3">
<div class="card"><div class="step-num">1</div><h3>We collect video reviews for you</h3><p>Share a 100% off promo code for your product. Our vetted tester community orders it and records authentic video reviews.</p></div>
<div class="card"><div class="step-num">2</div><h3>Real people film honest reviews</h3><p>Testers order through your store and submit honest video feedback. Every video passes identity &amp; quality verification.</p></div>
<div class="card"><div class="step-num">3</div><h3>Approve &amp; embed</h3><p>Integrate video reviews on your website in minutes to increase trust and conversions. Works with Shopify and WordPress.</p></div>
</div>
</div>
</section>

{TRUST.replace('{T}','')}

<section class="band">
<div class="wrap">
<div class="section-head"><h2>The numbers behind authentic customer video reviews</h2><p>Real figures from our clients and our tester community.</p></div>
<div class="numbers">
<div><div class="n">300+</div><div class="l">Video reviews collected</div></div>
<div><div class="n">{N_BRANDS}</div><div class="l">Brands with verified video reviews</div></div>
<div><div class="n">+46%</div><div class="l">Conversion rate in SmartNinja's A/B test</div></div>
</div>
</div>
</section>

{live_section()}

<section class="band band--white" id="faq">
<div class="wrap">
<div class="section-head"><h2>Questions</h2><p>Everything you need to know about collecting and using video reviews.</p></div>
{faq([
('How many videos do I get at the beginning?','Begin with a free trial and up to four verified video reviews. Discover how authentic customer experiences strengthen trust and drive measurable results.'),
('How fast can I start using the videos?','Very fast, from 14 days to 1 month, depending on the time reviewers need for the product test. Once reviews are collected and approved, you can use them immediately on your website and in marketing.'),
('Can I use the videos in ads?','Video reviews can be used on your website, social media, and in paid ads (Meta, TikTok, Google) for videos where reviewers have granted advertising permission. All videos include a required aboutbuzz watermark. Videos approved for ads can be used for one year.'),
('Is aboutbuzz compliant with the EU Omnibus Directive?','Yes. The directive requires online merchants to verify that reviews come from real consumers who actually used or bought the product, and to clearly disclose how reviews are verified. Every review receives a clear badge showing shoppers and regulators exactly how it was sourced.')])}
</div>
</section>

{cta('Scale your authentic social proof on autopilot.','Start collecting verified video reviews and see the difference trust makes.','Start for free','https://upload.aboutbuzz.com','freeSignup')}'''
page('/','aboutbuzz — Authentic video reviews','Verified video reviews from real testers and buyers, with EU trust badges, for Shopify, WooCommerce and any website.','/',home)

# ---------- PRICING
def plan(tag, name, price, per, items, label, link, featured=False, href='https://upload.aboutbuzz.com', check=False):
    lis = ''.join(f'<li>{CHECK}<span>{i}</span></li>' for i in items)
    pr = f'{price}<small>{per}</small>' if per else price
    dl = f' data-link="{link}"' if link else ''
    cls = 'btn--primary' if featured else 'btn--ghost'
    return f'''<div class="plan{' plan--featured' if featured else ''}"><div class="plan-tag">{tag}</div><h2 style="font-size:26px">{name}</h2><div class="price">{pr}</div><ul>{lis}</ul><a class="btn {cls}" href="{href}"{dl}>{label}</a>{'<a class="plan-check" href="#brand-check">Not sure? Check your brand first</a>' if check else ''}</div>'''

pricing = f'''<section class="hero">
<div class="wrap"><div class="hero-copy">
<div class="eyebrow">Pricing</div>
<h1>Start with 4 free video reviews</h1>
<p class="lead">No credit card needed. Move to a paid plan when you want the reviews on your own store, with EU trust badges on every video.</p>
<a class="btn btn--ghost" href="#brand-check">Check your brand first</a>
</div></div>
</section>

<section class="band" id="brand-check" style="padding-top:0">
<div class="wrap">
<div class="brand-check">
<div class="stack brand-check-intro">
<div class="eyebrow">Step 1 · Free, before you buy</div>
<h2>Check if we can collect reviews for your brand</h2>
<p>We can't collect video reviews for every brand or product. Tell us what you sell and where, and we will confirm within 24 hours whether our verified testers can review it, before you pay anything.</p>
<ul class="checks">
<li>{CHECK}Reply within 24 hours</li>
<li>{CHECK}No payment, no commitment</li>
<li>{CHECK}We suggest the plan that fits</li>
</ul>
</div>
<form class="card brand-check-form" id="brand-check-form" novalidate>
<div class="field"><label for="bc-site">Brand or store website</label><input class="input" id="bc-site" name="brandsite" type="url" inputmode="url" placeholder="https://" required></div>
<div class="field-row">
<div class="field"><label for="bc-category">Product category</label><select class="input" id="bc-category" name="category" required>
<option value="">Choose a category</option>
<option>Beauty &amp; Skin Care</option><option>Health &amp; Wellness</option><option>Food &amp; Restaurants</option>
<option>Home &amp; Appliances</option><option>Children &amp; Baby Products</option><option>Fitness &amp; Sports</option>
<option>Pets</option><option>Events &amp; Experiences</option><option>Online courses &amp; services</option><option>Other</option>
</select></div>
<div class="field"><label for="bc-market">Target country / language</label><input class="input" id="bc-market" name="market" type="text" placeholder="e.g. Slovenia, Slovenian" required></div>
</div>
<div class="field"><label for="bc-notes">Product to review <span class="opt">(optional)</span></label><textarea class="input" id="bc-notes" name="notes" rows="3" placeholder="Which product, price range, anything we should know"></textarea></div>
<div class="field-row">
<div class="field"><label for="bc-name">Your name</label><input class="input" id="bc-name" name="name" type="text" autocomplete="name" required></div>
<div class="field"><label for="bc-email">Work email</label><input class="input" id="bc-email" name="email" type="email" autocomplete="email" required></div>
</div>
<div class="hp" aria-hidden="true"><label for="bc-website">Website</label><input id="bc-website" name="website" type="text" tabindex="-1" autocomplete="off"></div>
<p class="note">We use your details only to answer this request, as described in our <a href="https://aboutbuzz.com/wp-content/uploads/2026/04/Data-Processing-Notice.pdf">Data Processing Notice</a>.</p>
<div class="form-status" role="status" hidden></div>
<div><button class="btn btn--primary" type="submit">Check my brand</button></div>
</form>
</div>
</div>
</section>

<section class="band" id="plans" style="padding-top:0">
<div class="wrap stack" style="gap:28px">
<div class="plans">
{plan('No credit card needed','Free plan','0 €','',['aboutbuzz collects 4 video reviews for you','Preview reviews in your dashboard','Reviews are published on the public aboutbuzz video review page','See the process risk-free'],'Get 4 free reviews','freeSignup')}
{plan('Show reviews on your store','Display &amp; Trust','29 €','/month',['Embed video reviews on your store','EU trust badges on every video','Fast streaming with no page load impact','Track views, clicks, and sales impact','Setup help and customer support'],'Get started','planDisplay',True,check=True)}
{plan('Fresh videos every month','Growth plan','149 €','/month',['Up to 6 fresh verified videos each month','Reviews for several products','Ad usage rights for approved videos','Everything in Display &amp; Trust'],'Start with Growth','planGrowth',check=True)}
{plan('Multiple sites or fully managed','Enterprise','Custom','',['For multiple websites or fully managed service','Custom API integration'],'Contact us',None,href='/about/#contact')}
</div>
<p class="note">Prices exclude VAT where applicable. You can downgrade to Display &amp; Trust at any time, or buy a Video Pack on its own. After signup, you manage everything yourself in your client dashboard. Payments are processed securely on our checkout.</p>
</div>
</section>

<section class="band band--white">
<div class="wrap grid grid--3">
<div class="stack" style="gap:8px"><h3>46% higher conversion rate in a real A/B test</h3><p>On SmartNinja's website, visitors who saw video reviews converted at 5.2% vs 3.6%.</p></div>
<div class="stack" style="gap:8px"><h3>Faster acquisition of new customers</h3><p>Real faces and voices lower the barrier to a first purchase.</p></div>
<div class="stack" style="gap:8px"><h3>Less time spent collecting reviews</h3><p>We find the testers, verify them and deliver the videos.</p></div>
</div>
</section>

<section class="band">
<div class="wrap">
<div class="section-head"><h2>What's included</h2></div>
<div class="included">
<div><h3>Video collection &amp; verification</h3><ul><li>Official EU-registered trust badges (Verified Purchase and Verified Tester)</li><li>Unlimited video collection campaigns</li><li>Identity verification for every reviewer</li><li>Consent management and rights transfer</li></ul></div>
<div><h3>Display &amp; integration</h3><ul><li>Embeds for Shopify and WordPress</li><li>API access for custom implementations</li></ul></div>
<div><h3>Management &amp; curation</h3><ul><li>Moderation dashboard</li><li>Video downloads for social ads</li></ul></div>
<div><h3>Support &amp; success</h3><ul><li>Dedicated onboarding specialist</li><li>Collection strategy consultation</li><li>Priority email and support</li></ul></div>
</div>
<div class="chips" style="margin-top:40px">
<span class="chip-static">{I_LOCK}No videos hosted on your server</span>
<span class="chip-static">{I_LOCK}No customer data accessed</span>
<span class="chip-static">{I_LOCK}Streaming runs on a CDN</span>
</div>
</div>
</section>

{live_section()}

{cta('Not sure which plan fits? Start free.','Four verified video reviews, no credit card, and you keep full control from your dashboard.','Get 4 free reviews','https://upload.aboutbuzz.com','freeSignup')}'''
page('/pricing/','Pricing — aboutbuzz','Start with 4 free verified video reviews. Display & Trust from 29 € per month, Growth from 149 € per month.','/pricing/',pricing)

# ---------- HOW IT WORKS
how = f'''<section class="hero">
<div class="wrap"><div class="hero-copy">
<div class="eyebrow">How it works</div>
<h1>Show real video reviews. Turn more visitors into customers</h1>
<p class="lead">Upgrade from static reviews to dynamic video proof. aboutbuzz makes it effortless to collect and display authentic customer experiences that increase trust. In a real A/B test on SmartNinja's website, video reviews lifted the conversion rate by 46%.</p>
<a class="btn btn--primary" href="https://upload.aboutbuzz.com" data-link="freeSignup">Get 4 free video reviews</a>
</div></div>
</section>

<section class="band band--white">
<div class="wrap">
<div class="section-head"><h2>From promo code to on-site video in 4 steps</h2><p>We handle tester sourcing, verification, hosting and compliance badges.</p></div>
<div class="grid grid--4">
<div class="card"><div class="step-num">1</div><h3>Give testers access</h3><p>Share a 100% discount code with free shipping through your dashboard.</p></div>
<div class="card"><div class="step-num">2</div><h3>Real people film reviews</h3><p>Verified testers order and submit honest video feedback. Each video undergoes identity and quality verification.</p></div>
<div class="card"><div class="step-num">3</div><h3>Approve and embed</h3><p>Add reviews to your website, with Shopify and WordPress integration.</p></div>
<div class="card"><div class="step-num">4</div><h3>Lightweight and safe</h3><p>No videos are hosted on your server, no customer data is accessed, and streaming runs on a CDN.</p></div>
</div>
</div>
</section>

{TRUST.replace('{T}',' The player states that the product was provided for testing.')}

<section class="band">
<div class="wrap">
<div class="section-head"><div class="eyebrow">Proven</div><h2>Real customers, real results</h2><p>No scripts, no actors, no paid influencers.</p></div>
<div class="grid grid--3">
<div class="card"><div class="icon-tile">{I_USERS}</div><h3>Real customers on camera</h3><p>No actors or paid reviews, just customers sharing what it's actually like to use the product.</p></div>
<div class="card"><div class="icon-tile">{I_VIDEO}</div><h3>No coding skills needed</h3><p>Video reviews display instantly on your website.</p></div>
<div class="card"><div class="icon-tile">{I_TREND}</div><h3>Track what actually works</h3><p>See how your video reviews perform on your aboutbuzz dashboard and understand what builds trust.</p></div>
</div>
</div>
</section>

<section class="band band--white compare">
<div class="wrap">
<div class="section-head"><h2>aboutbuzz vs. traditional review tools</h2></div>
<div class="grid grid--3">
<div class="card"><h3>Text-rating platforms</h3><p>Traditional review platforms rely on text ratings, which are now easy to generate with AI.</p></div>
<div class="card"><h3>Software-only video tools</h3><p>Software-only tools make you recruit video reviewers yourself.</p></div>
<div class="card card--us"><h3>aboutbuzz</h3><p>An all-in-one service that handles the entire review-gathering process for you.</p></div>
</div>
</div>
</section>

{live_section()}

<section class="band band--white">
<div class="wrap">
<div class="section-head"><h2>Questions</h2><p>Everything you need to know about collecting and using video reviews.</p></div>
{faq([
('Do video reviews really increase sales?',"In our A/B test on SmartNinja's website, visitors who saw video reviews converted at 5.2%, compared with 3.6% for visitors who didn't: a 46% higher conversion rate. Results differ by store and product, but seeing real people use a product consistently helps shoppers trust it."),
('Why video instead of text reviews?','Video feels more real. People trust real faces and voices more than written reviews.'),
('Who are the video reviews from?','From real customers who actually use and test your product or service. No actors, no scripts, only trustworthy video reviews.'),
('Can I request a specific type of video?','Partially. Reviews are authentic and unscripted, but you can suggest what customers should focus on when testing.'),
('What about high-ticket or bulky items?','You do not need to give them away. For premium products, we arrange on-location testing where verified testers visit your showroom or location to experience the product in person. <a href="/about/#contact">Get in touch</a>.'),
('How do I add video reviews to my website?','With the aboutbuzz plugin for WordPress or Shopify. Setup is quick and simple.'),
('Do I need any technical knowledge?','No. Setup is simple and beginner-friendly.'),
('Is your logo visible on the video reviews?','Yes. All videos are delivered with the aboutbuzz logo included.')])}
</div>
</section>

{cta('Put real customer voices to work.','Start collecting verified video reviews and see the difference trust makes.','Start for free','/pricing/')}'''
page('/howitworks/','How it works — aboutbuzz','From promo code to on-site video review in 4 steps, with EU-registered Verified Tester and Verified Purchase badges.','/howitworks/',how)

# ---------- ABOUT
SKIN = '#F1C7A3'
INK = '#0E2A30'
HAIR = {
 'long': lambda c: (f'<path d="M38 56 C37 31 49 26 60 26 C72 26 84 32 82 57 L85 84 C77 89 70 86 66 81 L54 81 C50 86 42 89 35 84 Z" fill="{c}"/>',
                    f'<path d="M40 51 C42 36 52 31 62 31 C72 31 80 38 80 51 C72 44 62 41 50 45 C46 47 43 49 40 51 Z" fill="{c}"/>'),
 'bun':  lambda c: (f'<circle cx="60" cy="27" r="9" fill="{c}"/>',
                    f'<path d="M40 51 C40 36 50 31 60 31 C70 31 80 36 80 51 C74 43 66 40 60 40 C54 40 46 43 40 51 Z" fill="{c}"/>'),
 'bob':  lambda c: (f'<path d="M37 60 C35 36 48 29 60 29 C72 29 85 36 83 60 C81 68 76 70 74 67 L74 47 C67 42 53 42 46 47 L46 67 C44 70 39 68 37 60 Z" fill="{c}"/>', ''),
 'short':lambda c: ('', f'<path d="M41 47 C41 34 50 29 60 29 C71 29 79 34 79 47 C74 41 66 38 60 38 C53 38 46 41 41 47 Z" fill="{c}"/>'),
}
PROPS = {
 'founder': '<g transform="translate(86 12) rotate(35)"><path d="M0 19 C0 7 6 0 6 0 C6 0 12 7 12 19 Z" fill="#fff" stroke="#0E2A30" stroke-width="1.6"/><circle cx="6" cy="10" r="2.3" fill="#01798C"/><path d="M2 19 L6 26 L10 19 Z" fill="#E39B0B"/></g>',
 'pm': '<g transform="translate(80 79)"><rect width="22" height="28" rx="3" fill="#fff" stroke="#0E2A30" stroke-width="1.6"/><rect x="7" y="-3" width="8" height="5" rx="1.5" fill="#0E2A30"/><path d="M5 10 l2 2 l4 -4 M5 19 l2 2 l4 -4" stroke="#01798C" stroke-width="1.9" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M14 10 h4 M14 19 h4" stroke="#0E2A30" stroke-width="1.6" stroke-linecap="round"/></g>',
 'content': '<g transform="translate(82 76)"><rect width="19" height="31" rx="3.5" fill="#0E2A30"/><rect x="2" y="3" width="15" height="23" rx="1.5" fill="#E4F2F4"/><path d="M7.5 10 v9 l7 -4.5 z" fill="#01798C"/><circle cx="16.5" cy="3.5" r="3.2" fill="#E5484D"/></g>',
 'dev': '<g transform="translate(34 90)"><rect x="4" y="0" width="44" height="26" rx="3" fill="#0E2A30"/><path d="M20 8 l-5 5 l5 5 M32 8 l5 5 l-5 5 M28.5 6 l-5 14" stroke="#7FD3E0" stroke-width="1.9" fill="none" stroke-linecap="round" stroke-linejoin="round"/><rect x="0" y="26" width="52" height="4" rx="2" fill="#B9CDD1"/></g>',
}
def avatar_svg(key, bg, shirt, hair, hair_color, beard=False):
    back, front = HAIR[hair](hair_color)
    beard_svg = f'<path d="M42 55 C43 69 52 75 60 75 C68 75 77 69 78 55 C74 63 68 65 60 65 C52 65 46 63 42 55 Z" fill="{hair_color}"/>' if beard else ''
    mouth = '#fff' if beard else INK
    return (f'<svg viewBox="0 0 120 120" width="104" height="104" aria-hidden="true">'
            f'<defs><clipPath id="av-{key}"><circle cx="60" cy="60" r="60"/></clipPath></defs>'
            f'<g clip-path="url(#av-{key})"><rect width="120" height="120" fill="{bg}"/>{back}'
            f'<path d="M20 122 C22 93 40 83 60 83 C80 83 98 93 100 122 Z" fill="{shirt}"/>'
            f'<rect x="53" y="68" width="14" height="17" rx="6" fill="{SKIN}"/>'
            f'<circle cx="60" cy="52" r="20" fill="{SKIN}"/>{beard_svg}{front}'
            f'<circle cx="52.5" cy="52" r="2.2" fill="{INK}"/><circle cx="67.5" cy="52" r="2.2" fill="{INK}"/>'
            f'<path d="M53 60 Q60 66 67 60" stroke="{mouth}" stroke-width="2.3" fill="none" stroke-linecap="round"/>'
            f'<circle cx="48" cy="58" r="2.6" fill="#E8A08A" opacity=".55"/><circle cx="72" cy="58" r="2.6" fill="#E8A08A" opacity=".55"/>'
            f'{PROPS[key]}</g></svg>')

def member(key, name, role, svg, bio=''):
    b = f'<p style="font-size:16px">{bio}</p>' if bio else ''
    return f'<div class="stack" style="gap:16px"><div class="avatar avatar--art">{svg}</div><div><h3>{name}</h3><div class="role">{role}</div></div>{b}</div>'
def field(id, label, req, typ='text', ta=False, auto=''):
    tag = f'<label for="{id}">{label} ' + ('' if req else '<span class="opt">(optional)</span>') + '</label>'
    r = ' required' if req else ''
    a = f' autocomplete="{auto}"' if auto else ''
    ctl = f'<textarea class="input" id="{id}" name="{id[2:]}" rows="5"{r}></textarea>' if ta else f'<input class="input" id="{id}" name="{id[2:]}" type="{typ}"{r}{a}>'
    return f'<div class="field">{tag}{ctl}</div>'
about = f'''<section class="hero">
<div class="wrap split">
<div class="stack" style="gap:24px"><div class="eyebrow">About us</div><h1>Trust starts with a real face and a real voice</h1></div>
<div class="stack" style="font-size:18px;line-height:1.65">
<p>After ten years in digital marketing, our founder saw trust fading as online content grew louder. People don't want more ads. They want the truth.</p>
<p>We believe the answer is real human experience: not paid influencers, and not AI-generated scripts. Think of the warmth of a neighbour recommending a good book. That feeling was missing online, and it is why aboutbuzz exists.</p>
<p style="font-family:var(--display);font-weight:600;font-size:clamp(22px,2.4vw,28px);line-height:1.3;color:var(--ink);border-top:3px solid var(--teal);padding-top:20px">Our goal is to make the world a bit friendlier and a more honest place.</p>
</div>
</div>
</section>

<section class="band band--white">
<div class="wrap">
<div class="section-head"><h2>The team</h2></div>
<div class="grid grid--4">
{member('founder','Irena','Founder &amp; CEO',avatar_svg('founder','#01798C','#E39B0B','long','#3B2A20'),'Leads the vision to make the internet more honest.')}
{member('pm','Eva','Project Manager',avatar_svg('pm','#E4F2F4','#01798C','bun','#6B4A2E'))}
{member('content','Eva','Content Manager',avatar_svg('content','#E4F2F4','#0E2A30','bob','#9A4A2A'))}
{member('dev','Nejc','Developer',avatar_svg('dev','#E4F2F4','#015566','short','#2B2B2B',beard=True))}
</div>
</div>
</section>

<section class="band" id="contact">
<div class="wrap split">
<div class="stack">
<h2>Contact us</h2>
<p class="lead">Turn your written reviews into video stories and scale your social proof.</p>
<ul class="checks"><li>{CHECK}We reply within 24 hours</li><li>{CHECK}We guide you through the best option</li></ul>
<p>Or write to us: <strong style="color:var(--ink)">info@aboutbuzz.com</strong></p>
</div>
<form class="card" id="contact-form" novalidate style="gap:20px">
{field('f-name','Name',True,auto='name')}
{field('f-company','Company',False,auto='organization')}
{field('f-email','Email',True,'email',auto='email')}
{field('f-message','Your message',True,ta=True)}
<div class="hp" aria-hidden="true"><label for="f-website">Website</label><input id="f-website" name="website" type="text" tabindex="-1" autocomplete="off"></div>
<p class="note">By sending this form you agree that we process your data to answer your inquiry, as described in our <a href="https://aboutbuzz.com/wp-content/uploads/2026/04/Data-Processing-Notice.pdf">Data Processing Notice</a>.</p>
<div id="form-status" class="form-status" role="status" hidden></div>
<div><button class="btn btn--primary" type="submit">Send message</button></div>
</form>
</div>
</section>

<section class="band band--soft">
<div class="wrap grid grid--3">
<div class="stack" style="gap:6px"><div class="eyebrow" style="color:var(--teal-dark)">Company</div><div style="color:var(--ink)">Cluekit d.o.o.<br>Podbreznik 13<br>8000 Novo mesto, Slovenia</div></div>
<div class="stack" style="gap:6px"><div class="eyebrow" style="color:var(--teal-dark)">Recognition</div><div style="color:var(--ink)">Listed on the Register of Innovative Start-up Companies.</div></div>
<div class="stack" style="gap:6px"><div class="eyebrow" style="color:var(--teal-dark)">Co-financing</div><div style="color:var(--ink)">The development of the aboutbuzz.com platform is co-funded by the European Union from the European Regional Development Fund and by the Republic of Slovenia, through the Slovene Enterprise Fund (P2 programme). <a href="https://www.startup.si/en-us/startup-map/startups-scaleups/buzztik">About the project</a></div></div>
</div>
</section>'''
page('/about/','About us — aboutbuzz','aboutbuzz is built by Cluekit d.o.o. in Novo mesto, Slovenia, to make online reviews honest again.','/about/',about)

# ---------- VIDEO REVIEWS (stran)
cards_html = '\n'.join(review_article(r, i) for i, r in enumerate(REVIEWS))

vr = f"""<section class="hero" style="padding-bottom:32px">
<div class="wrap"><div class="hero-copy">
<div class="eyebrow">Video reviews</div>
<h1>Explore authentic reviews we've collected</h1>
<p class="lead">Real, unscripted videos from real people, with full transcripts. Filter by category or language.</p>
</div></div>
</section>

<section class="band" style="padding-top:0">
<div class="wrap">
<div class="filters filters--row">
<div class="field"><label for="q-search" class="filter-label">Search</label><input class="input" id="q-search" type="search" placeholder="Brand or text"></div>
<div class="field"><label for="cat-select" class="filter-label">Category</label><select class="input" id="cat-select"><option value="All">All categories</option></select></div>
<div class="field"><label for="lang-select" class="filter-label">Language</label><select class="input" id="lang-select"><option value="All">All languages</option></select></div>
</div>
<p class="note" id="reviews-count" aria-live="polite" style="margin-bottom:20px">{len(REVIEWS)} verified video reviews</p>
<div class="empty" id="reviews-empty" hidden><h3>No reviews match these filters</h3><p style="margin-top:8px">Try another category or language, or clear the search.</p></div>
<div class="grid grid--3" id="reviews-grid">
{cards_html}
</div>
<div class="load-more"><button type="button" class="btn btn--ghost" id="load-more" hidden>Load more video reviews</button></div>
</div>
</section>
{video_jsonld(REVIEWS)}

{cta('AI can scale your marketing. Real people make it believable.','Pair your campaigns with verified video reviews that shoppers can trust.','Get 4 free video reviews','https://upload.aboutbuzz.com','freeSignup')}"""
page('/video-reviews/','Video reviews — aboutbuzz','Browse verified video reviews with full transcripts, collected by aboutbuzz from real testers and buyers.','/video-reviews/',vr)

# ---------- STRANI ZNAMK (/brands/<znamka>/) – predogled, na aboutbuzz.com še niso usmerjene
# Javni profil znamke: vsi videi, transkripti, schema.org in povezava na stran znamke.
BRAND_SITES = {   # spletne strani znamk (gumb »Visit … website«, rel="sponsored"); preverjeno 2026-12
    'Podim': 'https://www.podim.org/',
    'LaliCup': 'https://lalicup.si/',
    'Marivelle': 'https://marivelle.eu/',
    'Fiderma Slovenija': 'https://msl-pharma.si/',
    'Fitocanin': 'https://fitocanin.com/',
    'Eucerin': 'https://www.eucerin.si/',
    'Loco Natura': 'https://www.loconatura.com/si/',
    'Belly stop': 'https://www.loconatura.com/si/',
    'Loco natura - Bellystop': 'https://www.loconatura.com/si/',
    'Igrače za otroke': 'https://igracezaotroke.si/',
    'SmartNinja': 'https://smartninja.si/',
    'CSS': 'https://smartninja.si/',
    'Evolve Garden': 'https://evolvegarden.com/',
    'bosonoga-obutev.si': 'https://bosonoga-obutev.si/',
    'Loco Shark': 'https://www.locoshark.com/si/',
    'Yanumi': 'https://www.yanumi.com/',
    'aReal': 'https://areal-parfumi.si/',
    'Tetraktis': 'https://tetraktis.si/',
    'Gorenje': 'https://www.gorenje.si/',
    'Mali Ganeša': 'https://maliganesa.si/',
    '4endurance': 'https://4endurance.si/',
    'Kinergym': 'https://kinergym.si/',
    'Čistila Okay': 'https://okay.si/',
    'VEVAWear': 'https://vevawear.si/',
    'Bubblebite': 'https://www.bubble-bite.com/',
    'Grind Coffee': 'https://grind.co.uk/',
    '1001 cvet': 'https://1001cvet.si/',
    'NUVERA': 'https://nuvera.si/',
    'Buzztik': 'https://buzztik.com/',
    'mačjamati.si': 'https://macjamati.si/',
    'PetsyLab': 'https://petstile.de/',
    'Spletna šola vožnje': 'https://spletnavoznja.si/',
}
try:
    _sd = json.load(open(os.path.join(OUT, 'assets/data/brand-summaries.json'), encoding='utf-8'))
except FileNotFoundError:
    _sd = {}
BRAND_SUMMARIES, _SUM_UPDATED = _sd.get('brands', {}), _sd.get('updated', '')

def brand_page(brand, rs):
    rs = sorted(rs, key=lambda r: r.get('date',''), reverse=True)
    n = len(rs)
    avg = round(sum(float(r.get('rating') or 5) for r in rs) / n, 1)
    langs = sorted({r['lang'] for r in rs if r.get('lang')})
    tester = sum(1 for r in rs if 'Tester' in r.get('badge',''))
    purchase = n - tester
    with_tx = sum(1 for r in rs if r.get('transcript'))
    cats = sorted({r['category'] for r in rs if r.get('category')})
    site = BRAND_SITES.get(brand)
    slug = slugify(brand)
    url = f'https://aboutbuzz.com/brands/{slug}/'
    site_btn = (f'<a class="btn btn--primary brand-site" href="{E(site)}" target="_blank" rel="sponsored noopener">'
                f'Visit {E(brand)} website <span aria-hidden="true">↗</span></a>' if site else '')
    live = LIVE_BY_BRAND.get(brand)
    if live:
        site_btn += (f'<p class="note live-note">{E(brand)} shows these aboutbuzz video reviews on its own website: '
                     f'<a href="{E(live[0])}" target="_blank" rel="noopener">see them live on {E(live[1])} ↗</a></p>')
    facts = [f'{n} verified video review{"s" if n != 1 else ""}', f'average rating {avg} / 5']
    if langs: facts.append('in ' + ', '.join(langs))
    summary = (f'{E(brand)} has {n} verified video review{"s" if n != 1 else ""} on aboutbuzz, '
               f'recorded by real people: '
               + ' and '.join(x for x in (f'{purchase} by buyers who purchased the product (Verified Purchase)' if purchase else '',
                                           f'{tester} by vetted testers who received it for testing (Verified Tester)' if tester else '') if x)
               + '. '
               f'Average rating: {avg} out of 5.' + (f' Languages: {", ".join(langs)}.' if langs else '')
               + (f' Category: {", ".join(cats)}.' if cats else '') + f' {with_tx} reviews include a full transcript.')
    sm = BRAND_SUMMARIES.get(brand)
    if sm:
        k = sm.get('based_on') or n
        summary_box = (f'<section class="brand-summary" aria-labelledby="sum-h"><div class="eyebrow">Summary of all reviews</div>'
                       f'<h2 id="sum-h">What reviewers say about {E(brand)}</h2><p>{E(sm["summary"])}</p>'
                       f'<p class="note">AI-assisted summary of {k} verified video review{"s" if k != 1 else ""} and their transcripts · updated {E(_SUM_UPDATED)}</p></section>')
    else:
        summary_box = ''
    cards = '\n'.join(review_article(r, k) for k, r in enumerate(rs))
    ld = json.loads(video_jsonld(rs)[len('<script type="application/ld+json">'):-len('</script>')].replace('<\\/', '</'))
    ld['name'] = f'Verified video reviews of {brand}'
    if sm: ld['description'] = sm['summary']
    ld['about'] = {'@type': 'Brand', 'name': brand, **({'url': site} if site else {})}
    crumbs = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Video reviews', 'item': 'https://aboutbuzz.com/video-reviews/'},
        {'@type': 'ListItem', 'position': 2, 'name': brand, 'item': url}]}
    ld_html = ''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace('</', '<\\/') + '</script>' for x in (ld, crumbs))
    body = f"""<section class="hero" style="padding-bottom:24px">
<div class="wrap"><div class="hero-copy">
<nav class="note" aria-label="Breadcrumb"><a href="/video-reviews/">Video reviews</a> › {E(brand)}</nav>
<div class="eyebrow">Verified video reviews</div>
<h1>{E(brand)}: what real customers say</h1>
<ul class="brand-facts">{''.join(f'<li>{E(f)}</li>' for f in facts)}</ul>
{site_btn}
</div></div>
</section>
<section class="band" style="padding-top:8px">
<div class="wrap stack" style="gap:28px">
{summary_box}
<h2 style="font-size:clamp(24px,3vw,32px)">All {n} video reviews of {E(brand)}</h2>
<div class="grid grid--3" id="brand-grid">
{cards}
</div>
<p class="note">Reviews are collected and verified by aboutbuzz. Each video shows how it was sourced: <strong>Verified Purchase</strong> (bought by the reviewer) or <strong>Verified Tester</strong> (product provided for testing).</p>
</div>
</section>
{ld_html}
{cta(f'Want verified video reviews like {E(brand)}?','Start with 4 free video reviews and let real customers speak for your brand.','Get 4 free video reviews','https://upload.aboutbuzz.com','freeSignup')}"""
    page(f'/brands/{slug}/', f'{brand} video reviews — aboutbuzz', f'{n} verified video reviews of {brand} from real buyers and testers, with transcripts. Average rating {avg}/5.', f'/brands/{slug}/', body)
    return slug

import shutil
shutil.rmtree(os.path.join(OUT, 'brands'), ignore_errors=True)  # odstrani stare/preimenovane profile
_brands = {}
for r in REVIEWS:
    b = r.get('brand') or ''
    if not b or b.isdigit(): continue
    _brands.setdefault(b, []).append(r)
BRAND_SLUGS = {b: brand_page(b, rs) for b, rs in _brands.items()}
print('brand pages:', len(BRAND_SLUGS))



# 404: Cloudflare Pages brez 404.html za neznane poti vrne domačo stran s statusom 200 (»soft 404«)
page('/404-tmp/', 'Page not found — aboutbuzz', 'This page does not exist.', '/404-tmp/', '''<section class="hero"><div class="wrap"><div class="hero-copy">
<div class="eyebrow">404</div><h1>Page not found</h1>
<p class="lead">This page does not exist or has moved. Browse verified video reviews or start from the home page.</p>
<div><a class="btn btn--primary" href="/video-reviews/">Browse video reviews</a> <a class="btn btn--ghost" href="/">Home</a></div>
</div></div></section>''')
_t = os.path.join(OUT, '404-tmp')
_h = open(os.path.join(_t, 'index.html')).read()
_h = _h.replace('<meta property="og:url" content="https://aboutbuzz.com/404-tmp/">', '').replace('<link rel="canonical" href="https://aboutbuzz.com/404-tmp/">', '<meta name="robots" content="noindex">')
open(os.path.join(OUT, '404.html'), 'w').write(_h)
shutil.rmtree(_t)

# Sitemap strani tega repozitorija (WordPressov sitemap ne pozna /brands/). Streže se kot /assets/sitemap.xml,
# zato mora biti naveden v robots.txt (vrstica »Sitemap:«) in/ali oddan v Google Search Console / Bing Webmaster Tools.
import datetime
_today = datetime.date.today().isoformat()
_urls = ['/', '/pricing/', '/howitworks/', '/about/', '/video-reviews/'] + sorted(f'/brands/{s}/' for s in BRAND_SLUGS.values())
_sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
_sm += ''.join(f'<url><loc>https://aboutbuzz.com{u}</loc><lastmod>{_today}</lastmod></url>\n' for u in _urls)
_sm += '</urlset>\n'
open(os.path.join(OUT, 'assets', 'sitemap.xml'), 'w').write(_sm)
print('sitemap urls:', len(_urls))

print('ok')
