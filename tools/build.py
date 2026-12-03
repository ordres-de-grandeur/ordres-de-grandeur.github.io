"""Build the static Ordres de grandeur site from content/*.json into the repo root.

Usage: python3 tools/build.py   (run from the repo root)
"""
import json, glob, os, re, html, urllib.request, datetime, shutil
from bs4 import BeautifulSoup

AUTHORS = {}
LANG = ['fr']          # current language being built ('fr' or 'en')


def t(fr, en):
    """Pick the string for the language being built."""
    return en if LANG[0] == 'en' else fr


def u(path):
    """Site-internal URL for the current language ('/livre/' -> '/en/livre/')."""
    return ('/en' + path) if LANG[0] == 'en' else path


import hashlib
CSS_VERSION = hashlib.md5(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'style.css'), 'rb').read()).hexdigest()[:8]

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, 'content')
CONTENT_EN = os.path.join(ROOT, 'content_en')
IMG_DIR = os.path.join(ROOT, 'assets', 'img')
SITE = 'https://ordres-de-grandeur.com'
# GoatCounter (cookie-free visit statistics); dashboard: https://<code>.goatcounter.com
GOATCOUNTER = 'ordres-de-grandeur'

NAV_FR = [('', 'Accueil'), ('livre', 'Le livre'), ('a-propos', 'À propos'), ('videos', 'Vidéos'), ('collaboration', 'Collaboration'),
          ('articles', 'Articles'), ('sources', 'Sources'), ('on-parle-de-nous', 'On parle de nous')]
NAV_EN = [('', 'Home'), ('livre', 'The book'), ('a-propos', 'About'), ('videos', 'Videos'), ('collaboration', 'Work with us'),
          ('articles', 'Articles'), ('sources', 'Sources'), ('on-parle-de-nous', 'Press')]


def nav_items():
    return NAV_EN if LANG[0] == 'en' else NAV_FR
CATEGORIES = [('biodiversite', 'Biodiversité'), ('climat', 'Climat'), ('economie', 'Économie'), ('energie', 'Énergie'),
              ('environnement', 'Environnement'), ('physique', 'Physique'), ('sante', 'Santé'), ('sociologie', 'Sociologie')]
CAT_BY_LABEL = {re.sub(r'[^A-Z]', '', l.upper().replace('É', 'E')): s for s, l in CATEGORIES}
CAT_EN = {'biodiversite': 'Biodiversity', 'climat': 'Climate', 'economie': 'Economy', 'energie': 'Energy',
          'environnement': 'Environment', 'physique': 'Physics', 'sante': 'Health', 'sociologie': 'Sociology'}


def cat_slug(label):
    return CAT_BY_LABEL[re.sub(r'[^A-Z]', '', label.upper().replace('É', 'E'))]


def cat_label(slug):
    return CAT_EN[slug] if LANG[0] == 'en' else dict(CATEGORIES)[slug]


def categories():
    return [(s_, cat_label(s_)) for s_, _ in CATEGORIES]
SOCIALS = [
    ('Instagram', 'https://www.instagram.com/ordres.de.grandeur/', '<path d="M12 2.2c3.2 0 3.6 0 4.8.1 3.3.1 4.8 1.7 4.9 4.9.1 1.3.1 1.6.1 4.8s0 3.6-.1 4.8c-.1 3.2-1.7 4.8-4.9 4.9-1.3.1-1.6.1-4.8.1s-3.6 0-4.8-.1c-3.3-.1-4.8-1.7-4.9-4.9C2.2 15.6 2.2 15.2 2.2 12s0-3.6.1-4.8C2.4 3.9 3.9 2.4 7.2 2.3 8.4 2.2 8.8 2.2 12 2.2zM12 0C8.7 0 8.3 0 7.1.1 2.7.3.3 2.7.1 7.1 0 8.3 0 8.7 0 12s0 3.7.1 4.9c.2 4.4 2.6 6.8 7 7 1.2.1 1.6.1 4.9.1s3.7 0 4.9-.1c4.4-.2 6.8-2.6 7-7 .1-1.2.1-1.6.1-4.9s0-3.7-.1-4.9c-.2-4.4-2.6-6.8-7-7C15.7 0 15.3 0 12 0zm0 5.8a6.2 6.2 0 1 0 0 12.4 6.2 6.2 0 0 0 0-12.4zM12 16a4 4 0 1 1 0-8 4 4 0 0 1 0 8zm6.4-11.8a1.4 1.4 0 1 0 0 2.9 1.4 1.4 0 0 0 0-2.9z"/>'),
    ('TikTok', 'https://www.tiktok.com/@ordresdegrandeur', '<path d="M12.5 0h4c.2 2.1 1 3.9 2.6 5 1.1.8 2.4 1.2 3.9 1.3v4c-1.9 0-3.7-.5-5.3-1.4-.4-.2-.8-.5-1.2-.8v7.4c0 4.9-3.9 8.5-8.5 8.5S0 20.3 0 15.7c0-4.8 4-8.6 8.9-8.4v4.2c-.5-.2-1-.2-1.5-.2-2.4 0-4.2 2-4 4.4.1 2.1 1.9 3.8 4.1 3.8 2.3 0 4-1.8 4-4.1V0z"/>'),
    ('Facebook', 'https://www.facebook.com/profile.php?id=100092357955162&sk=about', '<path d="M24 12a12 12 0 1 0-13.9 11.9v-8.4H7.1V12h3V9.4c0-3 1.8-4.7 4.5-4.7 1.3 0 2.7.2 2.7.2v3h-1.5c-1.5 0-2 .9-2 1.9V12h3.4l-.5 3.5h-2.9v8.4A12 12 0 0 0 24 12z"/>'),
    ('LinkedIn', 'https://www.linkedin.com/company/ordres-de-grandeur/', '<path d="M20.4 20.5h-3.6v-5.6c0-1.3 0-3-1.8-3s-2.1 1.4-2.1 2.9v5.7H9.4V9h3.4v1.6c.5-.9 1.6-1.8 3.4-1.8 3.6 0 4.3 2.4 4.3 5.5v6.2zM5.3 7.4a2.1 2.1 0 1 1 0-4.2 2.1 2.1 0 0 1 0 4.2zM7.1 20.5H3.6V9h3.5v11.5zM22.2 0H1.8C.8 0 0 .8 0 1.7v20.6c0 .9.8 1.7 1.8 1.7h20.4c1 0 1.8-.8 1.8-1.7V1.7C24 .8 23.2 0 22.2 0z"/>'),
    ('YouTube', 'https://www.youtube.com/channel/UCNPdba03cxe7FPVCi4QdW-A', '<path d="M23.5 6.2a3 3 0 0 0-2.1-2.1C19.5 3.6 12 3.6 12 3.6s-7.5 0-9.4.5A3 3 0 0 0 .5 6.2 31 31 0 0 0 0 12a31 31 0 0 0 .5 5.8 3 3 0 0 0 2.1 2.1c1.9.5 9.4.5 9.4.5s7.5 0 9.4-.5a3 3 0 0 0 2.1-2.1A31 31 0 0 0 24 12a31 31 0 0 0-.5-5.8zM9.6 15.6V8.4l6.3 3.6-6.3 3.6z"/>'),
]
EMAIL = 'ordresdegrandeur@gmail.com'

# --- Le livre : à compléter (les valeurs None affichent un texte provisoire) ---
BOOK = {
    'title': 'De la fourmi à la galaxie',
    'subtitle': "100 questions pour comprendre la vie, la Terre, l'infini et au-delà",
    'publisher': 'Vuibert',
    'date': 'Paru en octobre 2026',
    'pitch': ("En 100 histoires courtes et sourcées, on part à la découverte des ordres de grandeur "
              "qui structurent notre monde : santé, faune et flore, climat, pollution, énergie, "
              "technologies, espace. Chaque chapitre répond à une question simple en apparence, "
              "pour mesurer, comparer et s'étonner."),
    'cover': '/assets/livre-couverture.jpg',
    'buy_url': 'https://www.vuibert.fr/livre/9782311152050-de-la-fourmi-a-la-galaxie',
    'extract_url': 'https://fr.calameo.com/read/0000158560953869a03c3',
    'details': '272 pages · broché · 21,90 € · ebook 15,99 € · ISBN 978-2-311-15205-0',
    'chapters': [('Des atomes aux cellules', 12), ('Les mystères du corps humain', 15),
                 ('Le grand inventaire du vivant', 12), ('La planète Terre', 16), ("L'anthropocène", 17),
                 ('Énergie et ressources', 10), ("Du système solaire à l'Univers", 11),
                 ("La science de l'imaginaire", 7)],
}
BOOK_EN = dict(BOOK,
    subtitle="100 questions to understand life, the Earth, infinity and beyond",
    date='Published in October 2026 (in French)',
    pitch=("In 100 short, well-sourced stories, we explore the orders of magnitude that shape our world: "
           "health, wildlife and plants, climate, pollution, energy, technology, space. Each chapter answers "
           "a question that looks simple, to measure, compare and be amazed. The book is written in French."),
    details='272 pages · paperback · €21.90 · ebook €15.99 · ISBN 978-2-311-15205-0',
    chapters=[('From atoms to cells', 12), ('The mysteries of the human body', 15),
              ('The great inventory of life', 12), ('Planet Earth', 16), ('The Anthropocene', 17),
              ('Energy and resources', 10), ('From the solar system to the Universe', 11),
              ('The science of imagination', 7)])


def book():
    return BOOK_EN if LANG[0] == 'en' else BOOK


# --- Flux Instagram : coller ici le code d'intégration fourni par le widget (Behold, LightWidget...) ---
INSTAGRAM_EMBED = """<behold-widget feed-id="sE7i8T8kX2m4leKUIHVF"></behold-widget>
<script>
  (() => {
    if(window.__bhldScript)return;window.__bhldScript=true;
    const d=document,s=d.createElement("script");s.type="module";
    s.src="https://w.behold.so/widget.js";setTimeout(()=>{d.head.append(s);},0);
  })();
</script>"""


def insta_feed():
    if INSTAGRAM_EMBED:
        return f'<div class="insta-feed">{INSTAGRAM_EMBED}</div>'
    return ''


SCALE = [('10<sup>-6</sup> m', 'une bactérie', 'a bacterium'), ('10<sup>0</sup> m', 'un humain', 'a human'),
         ('10<sup>7</sup> m', 'la Terre', 'the Earth'), ('10<sup>11</sup> m', 'Terre - Soleil', 'Earth - Sun'),
         ('10<sup>26</sup> m', "l'univers observable", 'the observable universe')]
PRESS = ['La Recherche', 'Le Point', 'Bayard Jeunesse', 'Phosphore', 'Notre Temps', 'Allociné']
LOGO_SRC = 'https://assets.zyrosite.com/meP3a61oBWIyQl9p/whatsapp-image-2023-01-31-at-10.35.51-YleL0pw0q9SBkorN.jpeg'
SOURCES_DOC = 'https://docs.google.com/document/d/e/2PACX-1vQot8qYcPAcYWUf3gUIaQooRFd7RmAEP6KBMfOSjPEj6OJC6y1B7Q5NKpHoOvOLBLPQKV4SYFPJ-J-7/pub?embedded=true'
TIPEEE = 'https://fr.tipeee.com/ordres-de-grandeur'
INSTAGRAM = SOCIALS[0][1]


# ---------------------------------------------------------------- assets
def local_img(url):
    """Download a zyrosite asset once and return its site path."""
    if not url:
        return ''
    m = re.search(r'assets\.zyrosite\.com/(?:cdn-cgi/image/[^/]+/)?[^/]+/(.+)$', url)
    if not m:
        return url
    name = re.sub(r'[^A-Za-z0-9._-]', '-', m.group(1)).lower()
    dst = os.path.join(IMG_DIR, name)
    if not os.path.exists(dst):
        os.makedirs(IMG_DIR, exist_ok=True)
        orig = 'https://assets.zyrosite.com/' + url.split('assets.zyrosite.com/')[1].split('cdn-cgi/image/')[-1]
        orig = re.sub(r'^https://assets\.zyrosite\.com/[^/]*=[^/]*/', 'https://assets.zyrosite.com/', orig)
        req = urllib.request.Request(orig, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=60) as r, open(dst, 'wb') as f:
            f.write(r.read())
        print('  downloaded', name)
    return '/assets/img/' + name


def fix_links(h):
    h = re.sub(r'<u>\s*(<a [^>]*>(?:(?!</a>|<u>|</u>).)*</a>)\s*</u>', r'\1', h, flags=re.S)
    h = re.sub(r'href="https?://(?:www\.)?ordres-de-grandeur\.com/?([^"#?]*)', lambda m: 'href="/' + (m.group(1).strip('/') + '/' if m.group(1).strip('/') else ''), h)
    if LANG[0] == 'en':
        h = re.sub(r'href="/(?!assets/|en/)', 'href="/en/', h)
    h = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', h)
    h = re.sub(r'src="(https://assets\.zyrosite\.com/[^"]+)"', lambda m: 'src="' + local_img(m.group(1)) + '"', h)
    return h


# ---------------------------------------------------------------- layout
def page(slug, title, description, body, image=None, active=None):
    rel = (slug + '/' if slug else '')
    url = SITE + u('/' + rel)
    fr_url, en_url = '/' + rel, '/en/' + rel
    nav = '\n'.join(
        f'<li><a href="{u("/" + (s + "/" if s else ""))}"{" aria-current=\"page\"" if s == active else ""}>{l}</a></li>' for s, l in nav_items())
    if slug == '404':
        fr_url, en_url = '/', '/en/'
    switch = (f'<li class="lang"><a href="{fr_url}" lang="fr" hreflang="fr">FR</a><span aria-current="true">EN</span></li>'
              if LANG[0] == 'en' else
              f'<li class="lang"><span aria-current="true">FR</span><a href="{en_url}" lang="en" hreflang="en">EN</a></li>')
    alternates = '' if slug == '404' else (f'<link rel="alternate" hreflang="fr" href="{SITE}{fr_url}">\n'
                                           f'<link rel="alternate" hreflang="en" href="{SITE}{en_url}">\n'
                                           f'<link rel="alternate" hreflang="x-default" href="{SITE}{fr_url}">')
    socials = '\n'.join(
        f'<a href="{u}" target="_blank" rel="noopener" aria-label="{n}"><svg viewBox="0 0 24 24" aria-hidden="true">{p}</svg></a>' for n, u, p in SOCIALS)
    foot_nav = ''.join(f'<li><a href="{u("/" + (s_ + "/" if s_ else ""))}">{l}</a></li>' for s_, l in nav_items())
    og_img = f'<meta property="og:image" content="{SITE}{image}">' if image else ''
    return f'''<!doctype html>
<html lang="{LANG[0]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description or '')}">
<link rel="canonical" href="{url}">
{alternates}
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description or '')}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta property="og:locale" content="{t('fr_FR', 'en_GB')}">
{og_img}
<link rel="icon" href="/assets/favicon.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow:ital,wght@0,400;0,500;0,700;1,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css?v={CSS_VERSION}">
<script data-goatcounter="https://{GOATCOUNTER}.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</head>
<body>
<header class="site-header">
  <div class="bar">
  <a class="logo" href="{u('/')}"><img src="/assets/logo.jpeg" alt="Ordres de grandeur" width="112" height="50"></a>
  <button class="burger" aria-label="Menu" aria-expanded="false" onclick="this.setAttribute('aria-expanded', this.getAttribute('aria-expanded')!=='true')"><span></span><span></span><span></span></button>
  <nav><ul>
{nav}
{switch}
  </ul></nav>
  </div>
</header>
<main>
{body}
</main>
<footer class="site-footer">
  <div class="foot">
    <div>
      <p class="foot-brand">Ordres de grandeur</p>
      <p>{t('Le monde raconté par les nombres. Vulgarisation scientifique, en vidéos, en articles et en livre.', 'The world told through numbers. Science communication in videos, articles and a book.')}</p>
    </div>
    <nav aria-label="{t('Pied de page', 'Footer')}"><ul>{foot_nav}</ul></nav>
    <div>
      <p class="foot-title">{t('Nous suivre', 'Follow us')}</p>
      <div class="socials">
{socials}
      </div>
      <p>Contact : <a href="mailto:{EMAIL}">{EMAIL}</a></p>
    </div>
  </div>
  <p class="copy">© {datetime.date.today().year} Ordres de grandeur</p>
</footer>
<div class="lightbox" hidden><button class="lightbox-close" aria-label="{t('Fermer', 'Close')}">&times;</button><img alt=""></div>
<script>
(() => {{
  const box = document.querySelector('.lightbox'), big = box.querySelector('img');
  const open = img => {{ big.src = img.currentSrc || img.src; big.alt = img.alt; box.hidden = false; document.body.style.overflow = 'hidden'; }};
  const close = () => {{ box.hidden = true; document.body.style.overflow = ''; }};
  document.querySelectorAll('img.zoomable, main figure img').forEach(img => {{
    if (img.closest('a')) return;
    img.tabIndex = 0;
    img.addEventListener('click', () => open(img));
    img.addEventListener('keydown', e => {{ if (e.key === 'Enter' || e.key === ' ') {{ e.preventDefault(); open(img); }} }});
  }});
  box.addEventListener('click', close);
  document.addEventListener('keydown', e => {{ if (e.key === 'Escape') close(); }});
}})();
</script>
</body>
</html>
'''


def write(slug, content):
    base = os.path.join(ROOT, 'en') if LANG[0] == 'en' else ROOT
    d = os.path.join(base, slug) if slug else base
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(content)


# ---------------------------------------------------------------- items
def colspan(it):
    try:
        a, b = (int(x) for x in (it.get('col') or '0/0').split('/'))
        return a, b - a
    except ValueError:
        return 0, 0


def render_item(it, cls=''):
    t = it['type']
    if t == 'text':
        return f'<div class="text {cls}">{fix_links(it["html"])}</div>'
    if t == 'image':
        img = f'<img src="{local_img(it["src"])}" alt="{html.escape(it.get("alt") or "")}" loading="lazy">'
        if it.get('href'):
            href = fix_links(f'href="{it["href"]}"')
            img = f'<a {href}>{img}</a>'
        return f'<figure class="{cls}">{img}</figure>'
    if t == 'button':
        href = fix_links(f'href="{it.get("href") or "#"}"')
        return f'<p class="btn-row"><a class="btn" {href}>{html.escape(it["text"])}</a></p>'
    return ''


def is_footer_block(b):
    return any(i['type'] == 'social' for i in b['items'])


def render_block(b):
    items = [i for i in b['items'] if i['type'] in ('text', 'image', 'button')]
    if not items:
        return ''
    # several narrow columns side by side -> card grid (e.g. team on "À propos")
    starts = sorted({colspan(i)[0] for i in items})
    narrow = all(colspan(i)[1] <= 2 for i in items)
    if narrow and len(starts) >= 2:
        cards = []
        for s in starts:
            col = sorted([i for i in items if colspan(i)[0] == s], key=lambda i: int((i.get('row') or '0/0').split('/')[0]))
            cards.append('<div class="card">' + ''.join(render_item(i) for i in col) + '</div>')
        return '<section class="cards">' + ''.join(cards) + '</section>'
    return '<section class="flow">' + '\n'.join(render_item(i) for i in items) + '</section>'


# ---------------------------------------------------------------- articles
def load(name):
    path = os.path.join(CONTENT, name + '.json')
    if LANG[0] == 'en' and os.path.exists(os.path.join(CONTENT_EN, name + '.json')):
        path = os.path.join(CONTENT_EN, name + '.json')
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def parse_article(name, d):
    if d.get('ld', {}).get('@type') != 'Article':
        return None
    head = next(b for b in d['blocks'] if not b['items'] and b.get('raw_text'))
    parts = [p.strip() for p in head['raw_text'].split('|') if p.strip()]
    title = d.get('en_title') if LANG[0] == 'en' and d.get('en_title') else parts[0]
    cats = [p for p in parts[1:] if re.sub(r'[^A-Z]', '', p.upper().replace('É', 'E')) in CAT_BY_LABEL]
    rest = [p for p in parts[1 + len(cats):]]
    author = rest[0] if rest else ''
    read = next((p for p in rest if 'min' in p), '')
    date = datetime.date.fromisoformat(d['ld']['datePublished'][:10])
    body_blocks = [b for b in d['blocks'] if b['items'] and not is_footer_block(b)]
    # author sidebar = narrow column(s) holding an author name (<h6>)
    items = [it for b in body_blocks for it in b['items']]
    side_cols = {colspan(i)[0] for i in items
                 if i['type'] == 'text' and colspan(i)[1] == 1 and i['html'].startswith('<h6>')}
    # a column holding most of the content is the article body, not a sidebar
    side_cols = {c for c in side_cols if sum(colspan(i)[0] == c for i in items) < 0.4 * len(items)}
    side, main = [], []
    for it in items:
        (side if colspan(it)[1] == 1 and colspan(it)[0] in side_cols and it['type'] in ('image', 'text') else main).append(it)
    # drop trailing "Nos derniers articles" heading (we render our own list)
    main = [i for i in main if not (i['type'] == 'text' and re.search(r'derniers articles|latest articles', i['html'], re.I))]
    cover = d.get('og_image') or d['ld'].get('image')
    return dict(slug=name, title=title, cats=cats, author=author, read=read, date=date, side=side, main=main,
                cover=cover, description=d.get('description', ''))


def fr_date(dt):
    if LANG[0] == 'en':
        return dt.strftime('%-d %B %Y')
    mois = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']
    return f'{dt.day} {mois[dt.month - 1]} {dt.year}'


def card_list(arts):
    out = []
    for a in arts:
        cats = ' · '.join(cat_label(cat_slug(c)) for c in a['cats'])
        out.append(f'''<a class="post-card" href="{u("/" + a["slug"] + "/")}">
  <img src="{local_img(a["cover"])}" alt="" loading="lazy">
  <div class="post-card-body">
  <span class="cat">{cats}</span>
  <h3>{html.escape(a["title"])}</h3>
  <span class="author">{html.escape(a["author"])} · {fr_date(a["date"])}</span>
  </div>
</a>''')
    return '<div class="post-grid">' + '\n'.join(out) + '</div>'


def side_groups(a):
    """Author sidebar of one article -> [{'name', 'role', 'img'}]."""
    side = sorted(a['side'], key=lambda i: int((i.get('row') or '0/0').split('/')[0]))
    groups, cur = [], None
    for it in side:
        if it['type'] == 'image' or cur is None:
            cur = {'name': '', 'role': '', 'img': None}
            groups.append(cur)
        if it['type'] == 'image':
            cur['img'] = local_img(it['src'])
            continue
        txt = BeautifulSoup(it['html'], 'html.parser')
        h6 = txt.find('h6')
        if h6:
            cur['name'] = h6.get_text(strip=True)
        else:
            cur['role'] = (cur['role'] + ' ' + txt.get_text(' ', strip=True)).strip()
    return [g for g in groups if g['name']]


def build_authors(arts, about):
    """name -> {'img', 'role'} from article sidebars and the team page."""
    authors = {}
    for a in arts:
        for g in side_groups(a):
            authors.setdefault(g['name'], g)
    for b in about['blocks']:
        items = b['items']
        for i, it in enumerate(items):
            if it['type'] != 'text' or not it['html'].startswith('<h6>'):
                continue
            t = BeautifulSoup(it['html'], 'html.parser')
            name = t.find('h6').get_text(strip=True)
            role = t.find('strong').get_text(strip=True) if t.find('strong') else ''
            col = colspan(it)[0]
            img = next((x for x in items if x['type'] == 'image' and colspan(x)[0] == col), None)
            authors[name] = {'name': name, 'role': role, 'img': local_img(img['src']) if img else None}
    return authors


def render_article(a, latest):
    names = [n.strip() for n in re.split(r'\s*&\s*', a['author']) if n.strip()]
    cards = []
    for n in names:
        x = AUTHORS.get(n, {'img': None, 'role': ''})
        photo = f'<img src="{x["img"]}" alt="{html.escape(n)}">' if x.get('img') else f'<span class="avatar">{"".join(w[0] for w in n.split()[:2])}</span>'
        role = f'<p>{html.escape(x["role"])}</p>' if x.get('role') else ''
        cards.append(f'<div class="author-card">{photo}<h6>{html.escape(n)}</h6>{role}</div>')
    aside = f'<p class="side-label">{t("Écrit par", "Written by")}</p>' + ''.join(cards)
    main = [i for i in a['main'] if not (i['type'] == 'button' and 'Soutenir' in i.get('text', ''))]
    cats = ' · '.join(f'<a href="{u("/" + cat_slug(c) + "/")}">{cat_label(cat_slug(c))}</a>' for c in a['cats'])
    read = a["read"].replace("read", "de lecture") if LANG[0] == 'fr' else a["read"]
    body = f'''<article class="post">
<header class="post-head">
  <h1>{html.escape(a["title"])}</h1>
  <p class="cat">{cats}</p>
  <p class="meta">{html.escape(a["author"])}<br>{fr_date(a["date"])} · {read}</p>
</header>
<div class="post-layout">
  <div class="post-body">
{chr(10).join(render_item(i) for i in main)}
  </div>
  <aside class="post-side">{aside}</aside>
</div>
</article>
<section class="latest">
<h3>{t("Nos derniers articles", "Latest articles")}</h3>
{card_list([x for x in latest if x["slug"] != a["slug"]][:4])}
</section>'''
    return page(a['slug'], f'{a["title"]} | Ordres de grandeur', a['description'], body, local_img(a['cover']), 'articles')


# ---------------------------------------------------------------- collaboration
COLLAB_PARTNERS = [
    {'name': 'Lumni (France TV)',
     'what': ('80 vidéos pour vulgariser la science auprès des plus jeunes.', '80 videos explaining science to young audiences.'),
     'examples': [(('La force de traînée : explication', 'Drag force explained'), None),
                  (('Une super Terre découverte par le télescope James Webb', 'A super-Earth discovered by the James Webb telescope'),
                   'https://www.tiktok.com/@lumnifr/video/7382602879338663201'),
                  (('La taille du noyau atomique', 'The size of the atomic nucleus'), None)]},
    {'name': 'CEA',
     'what': ("Commissariat à l'énergie atomique et aux énergies alternatives.", 'French Alternative Energies and Atomic Energy Commission.'),
     'examples': [(('Les panneaux solaires à haut rendement', 'High-efficiency solar panels'), None)]},
]


def collab_page():
    partners = []
    for p_ in COLLAB_PARTNERS:
        ex = ''.join(
            f'<li><a href="{lnk}" target="_blank" rel="noopener">{html.escape(t(*txt))}</a></li>' if lnk else f'<li>{html.escape(t(*txt))}</li>'
            for txt, lnk in p_['examples'])
        partners.append(f'<article class="partner"><h3>{html.escape(p_["name"])}</h3><p>{html.escape(t(*p_["what"]))}</p><ul>{ex}</ul></article>')
    return f'''<section class="collab-hero">
  <p class="eyebrow">{t("Travaillons ensemble", "Let's work together")}</p>
  <h1>{t("Collaboration", "Work with us")}</h1>
  <p class="lead">{t("Institutions, médias, laboratoires, entreprises : nous créons avec vous des contenus scientifiques rigoureux, chiffrés et accessibles au plus grand nombre.",
                     "Institutions, media, research labs, companies: we create rigorous, number-driven science content with you, accessible to everyone.")}</p>
  <p class="cta"><a class="btn" href="mailto:{EMAIL}">{t("Nous écrire", "Email us")}</a></p>
</section>
<section class="collab-facts wide">
  <div><b>80</b><span>{t("vidéos réalisées pour Lumni (France TV)", "videos made for Lumni (France TV)")}</span></div>
  <div><b>100</b><span>{t("questions dans notre livre", "questions in our book")} <a href="{u('/livre/')}">De la fourmi à la galaxie</a></span></div>
  <div><b>3</b><span>{t("scientifiques pour écrire, tourner et monter", "scientists to write, film and edit")}</span></div>
</section>
<section class="offers wide">
  <h2>{t("Ce que nous proposons", "What we offer")}</h2>
  <div class="offer-grid">
    <article class="offer">
      <span class="offer-num">01</span>
      <h3>{t("Création de vidéos", "Video production")}</h3>
      <p>{t("Des vidéos de vulgarisation pour mettre en valeur la science, la recherche, l'industrie, ou pour expliquer un concept. Nous prenons en charge toute la production pour les réseaux sociaux : écriture, tournage, montage, sous-titrage et animation si besoin.",
            "Science videos that showcase research, industry or explain a concept. We handle the whole production for social media: writing, filming, editing, subtitles and animation if needed.")}</p>
    </article>
    <article class="offer">
      <span class="offer-num">02</span>
      <h3>{t("Diffusion sur nos réseaux", "Sharing on our channels")}</h3>
      <p>{t("Selon les projets, nous pouvons publier sur nos comptes (Instagram, TikTok, Facebook, YouTube) ou co-publier avec le partenaire.",
            "Depending on the project, we can publish on our accounts (Instagram, TikTok, Facebook, YouTube) or co-publish with the partner.")}</p>
    </article>
    <article class="offer">
      <span class="offer-num">03</span>
      <h3>{t("Accompagnement de projets de recherche", "Support for research projects")}</h3>
      <p>{t("Vous menez un projet de recherche et souhaitez le faire connaître au grand public ? Nous vous accompagnons dans la création et la structuration de son volet vulgarisation : choix des messages et des formats, écriture, réalisation des contenus et stratégie de diffusion.",
            "Running a research project and want to share it with the general public? We help you build and structure its outreach side: choosing the key messages and formats, writing, producing the content and planning how to share it.")}</p>
    </article>
  </div>
</section>
<section class="partners wide">
  <h2>{t("Ils nous ont fait confiance", "They trusted us")}</h2>
  <div class="partner-grid">{''.join(partners)}</div>
</section>
<section class="collab-cta wide">
  <h2>{t("Un projet en tête ?", "Got a project in mind?")}</h2>
  <p>{t("Écrivez-nous de préférence par e-mail : nous vous répondons rapidement.", "Email is the best way to reach us: we reply quickly.")}</p>
  <p class="cta"><a class="btn btn-light" href="mailto:{EMAIL}">{EMAIL}</a></p>
</section>'''


# ---------------------------------------------------------------- press
def press_page():
    with open(os.path.join(CONTENT_EN if LANG[0] == 'en' and os.path.exists(os.path.join(CONTENT_EN, 'presse.json')) else CONTENT,
                           'presse.json'), encoding='utf-8') as f:
        items = json.load(f)
    oq, cq = t('« ', '"'), t(' »', '"')

    def card(it):
        quote = f'<blockquote>{oq}{html.escape(it["extrait"])}{cq}</blockquote>' if it.get('extrait') else ''
        link = (f'<a class="press-link" href="{it["lien"]}" target="_blank" rel="noopener">{t("Lire l&#39;article", "Read the article")} &rarr;</a>'
                if it.get('lien') else f'<span class="press-link press-link--off">{t("Édition papier", "Print edition")}</span>')
        return f'''<article class="press-card">
  <header><span class="press-media">{html.escape(it["media"])}</span><span class="press-date">{html.escape(it.get("date") or "")}</span></header>
  <h3>{html.escape(it.get("titre") or "")}</h3>
  {quote}
  {link}
</article>'''

    featured = next((it for it in items if it.get('une')), None)
    feat = ''
    if featured:
        more = f'· <a href="{featured["lien"]}" target="_blank" rel="noopener">{t("lire l&#39;article", "read the article")}</a>' if featured.get("lien") else ''
        feat = f'''<section class="press-featured wide">
  <blockquote>{oq}{html.escape(featured["extrait"])}{cq}</blockquote>
  <p class="press-featured-src"><b>{html.escape(featured["media"])}</b>, {html.escape(featured.get("date") or "")} {more}</p>
</section>'''
    other = t('Et aussi', 'And also')
    years = {}
    for it in items:
        m = re.search(r'(20\d\d)', it.get('date') or '')
        years.setdefault(m.group(1) if m else other, []).append(it)
    order = sorted([y for y in years if y != other], reverse=True) + ([other] if other in years else [])
    groups = ''.join(
        f'<section class="press-year wide"><h2>{y}</h2><div class="press-grid">{"".join(card(it) for it in years[y])}</div></section>'
        for y in order)
    logos = ''.join(f'<li>{html.escape(it["media"])}</li>' for it in items)
    note = t('', '<p>These articles were published in French; the extracts below are our translations.</p>')
    return f'''<section class="press-hero">
  <p class="eyebrow">{t("Revue de presse", "Press coverage")}</p>
  <h1>{t("On parle de nous", "In the press")}</h1>
  <p class="lead">{t("Magazines scientifiques, presse jeunesse, médias d'actualité : ils ont parlé d'Ordres de grandeur. Merci à eux !",
                     "Science magazines, youth media, news outlets: they covered Ordres de grandeur. Thank you!")}</p>
  {note}
</section>
<section class="press wide"><ul>{logos}</ul></section>
{feat}
{groups}
<section class="collab-cta wide">
  <h2>{t("Vous êtes journaliste ?", "Are you a journalist?")}</h2>
  <p>{t("Pour une interview, un portrait ou un exemplaire presse du livre", "For an interview, a profile or a press copy of the book")} <a href="{u('/livre/')}">De la fourmi à la galaxie</a>, {t("écrivez-nous.", "get in touch.")}</p>
  <p class="cta"><a class="btn btn-light" href="mailto:{EMAIL}">{EMAIL}</a></p>
</section>'''


# ---------------------------------------------------------------- book
def book_val(key, placeholder):
    v = book().get(key)
    return v if v else f'<span class="todo">{placeholder}</span>'


def book_cover():
    if book().get('cover'):
        return (f'<img class="book-cover zoomable" src="{book()["cover"]}" alt="{t("Couverture du livre", "Cover of the book")} De la fourmi à la galaxie" '
                f'tabindex="0" role="button" aria-label="{t("Agrandir la couverture", "Enlarge the cover")}">')
    return '<div class="book-cover book-cover--placeholder"><span>De la fourmi<br>à la galaxie</span></div>'


def book_buttons():
    buy = book().get('buy_url')
    return (f'<a class="btn btn-light" href="{buy}" target="_blank" rel="noopener">{t("Commander le livre", "Order the book")}</a>' if buy
            else f'<span class="btn btn-light is-disabled">{t("Commande bientôt disponible", "Available soon")}</span>')


def book_feature():
    return f'''<section class="book-feature">
  <div class="book-inner">
    {book_cover()}
    <div>
      <p class="eyebrow">{t("Nouveau · Le livre", "New · The book")}</p>
      <h2>{book_val('title', '')}</h2>
      <p class="book-sub">{book_val('subtitle', '')}</p>
      <p>{book_val('pitch', '')}</p>
      <p class="book-meta">{book_val('publisher', '')} · {book_val('date', '')}</p>
      <p class="cta">{book_buttons()}<a class="btn btn-ghost-light" href="{u('/livre/')}">{t("En savoir plus", "Learn more")}</a></p>
    </div>
  </div>
</section>'''


def livre_page():
    b = book()
    body = f'''<section class="book-hero wide">
  {book_cover()}
  <div>
    <p class="eyebrow">{t("Le livre", "The book")}</p>
    <h1>{book_val('title', '')}</h1>
    <p class="book-sub">{book_val('subtitle', '')}</p>
    <p class="book-meta">{book_val('publisher', '')} · {book_val('date', '')}</p>
    <p class="cta">{book_buttons().replace('btn-light', '')}</p>
  </div>
</section>
<section class="flow">
  <h2>{t("Le livre en quelques mots", "The book in a nutshell")}</h2>
  <p>{book_val('pitch', '')}</p>
  <p class="book-details">{b.get('details', '')}</p>
  <h2>{t("Au sommaire", "Contents")}</h2>
  <ol class="chapters">{"".join(f'<li><span>{c}</span><small>{n} questions</small></li>' for c, n in b['chapters'])}</ol>
  <p class="cta"><a class="btn btn-ghost" href="{b['extract_url']}" target="_blank" rel="noopener">{t("Feuilleter un extrait", "Browse an extract (in French)")}</a></p>
  <h2>{t("Les auteurs", "The authors")}</h2>
  <p>{t("Baptiste Arnaud, Niels Dutrievoz et Arthur Gublin, le trio derrière Ordres de grandeur.", "Baptiste Arnaud, Niels Dutrievoz and Arthur Gublin, the trio behind Ordres de grandeur.")} <a href="{u('/a-propos/')}">{t("En savoir plus sur nous", "More about us")} &rarr;</a></p>
</section>'''
    write('livre', page('livre', t('Le livre', 'The book') + ' | Ordres de grandeur',
                        t('Le livre De la fourmi à la galaxie, par Ordres de grandeur.', 'The book De la fourmi à la galaxie, by Ordres de grandeur.'),
                        body, b.get('cover'), 'livre'))


# ---------------------------------------------------------------- main
def build(lang):
    LANG[0] = lang
    AUTHORS.clear()
    names = [os.path.basename(f)[:-5] for f in glob.glob(os.path.join(CONTENT, '*.json'))]
    names = [n for n in names if n not in ('presse', 'nous-soutenir')]
    data = {n: load(n) for n in names}
    arts = sorted(filter(None, (parse_article(n, d) for n, d in data.items())), key=lambda a: a['date'], reverse=True)
    art_slugs = {a['slug'] for a in arts}
    AUTHORS.update(build_authors(arts, data['a-propos']))

    for a in arts:
        write(a['slug'], render_article(a, arts))

    cat_slugs = {s for s, _ in CATEGORIES}
    for n, d in data.items():
        if n in art_slugs:
            continue
        slug = '' if n == 'index' else n
        blocks = [b for b in d['blocks'] if b['items'] and not is_footer_block(b)]
        if n == 'index':
            hero = blocks[0]['items']
            h1 = next(i for i in hero if i['type'] == 'text' and '<h1' in i['html'])
            img = next(i for i in hero if i['type'] == 'image')
            txt = [i for i in hero if i['type'] == 'text' and i is not h1]
            paras = re.findall(r'<p>.*?</p>', ''.join(fix_links(x['html']) for x in txt), re.S)
            scale = ''.join(f'<li><b>{v}</b><span>{t(lf, le)}</span></li>' for v, lf, le in SCALE)
            press = ''.join(f'<li>{p}</li>' for p in PRESS)
            chips = ''.join(f'<a class="chip" href="{u("/" + s_ + "/")}">{l}</a>' for s_, l in categories())
            socials_btns = ''.join(f'<a class="btn btn-ghost" href="{lnk}" target="_blank" rel="noopener">{nm}</a>' for nm, lnk, _ in SOCIALS[:3] + SOCIALS[4:])
            body = f'''<section class="hero wide">
  <div class="hero-text">
    <p class="eyebrow">{t("Vulgarisation scientifique", "Science communication")}</p>
    <h1>{t("Le monde raconté<br>par les <em>nombres</em>", "The world told<br>through <em>numbers</em>")}</h1>
    <div class="lead">{paras[0] if paras else ""}</div>
    <p class="cta"><a class="btn" href="{u('/livre/')}">{t("Découvrir le livre", "Discover the book")}</a><a class="btn btn-ghost" href="{u('/articles/')}">{t("Lire nos articles", "Read our articles")}</a></p>
  </div>
  <figure class="hero-img"><img src="{local_img(img["src"])}" alt="{t("Baptiste, Niels et Arthur, l'équipe d'Ordres de grandeur", "Baptiste, Niels and Arthur, the Ordres de grandeur team")}"></figure>
</section>
<section class="scale wide" aria-label="{t("Échelle des ordres de grandeur", "Scale of orders of magnitude")}"><ol>{scale}</ol></section>
{book_feature()}
<section class="mission">
  <h2>{t("Notre démarche", "Our approach")}</h2>
  {"".join(paras[1:])}
</section>
<section class="home-articles wide">
  <div class="section-head"><h2>{t("Derniers articles", "Latest articles")}</h2><a href="{u('/articles/')}">{t("Tous les articles", "All articles")} &rarr;</a></div>
  <nav class="chips chips-left">{chips}</nav>
  {card_list(arts[:6])}
</section>
<section class="press wide">
  <p class="eyebrow">{t("Ils parlent de nous", "In the press")}</p>
  <ul>{press}</ul>
  <p><a href="{u('/on-parle-de-nous/')}">{t("Voir les articles de presse", "See press coverage")} &rarr;</a></p>
</section>
<section class="videos-cta wide">
  <h2>{t("Nos vidéos", "Our videos")}</h2>
  <p>{t("Des formats courts pour explorer, en une minute, l'infiniment petit et l'infiniment grand.", "Short videos exploring the infinitely small and the infinitely large, in about a minute (in French).")}</p>
  {insta_feed()}
  <p class="cta">{socials_btns}</p>
</section>'''
        elif n == 'videos':
            body = (render_block(blocks[0]) + insta_feed() +
                    f'<p class="btn-row"><a class="btn" href="{INSTAGRAM}" target="_blank" rel="noopener">{t("Voir nos vidéos sur Instagram", "Watch our videos on Instagram")}</a></p>')
        elif n == 'articles':
            intro = [i for i in blocks[0]['items'] if i['type'] == 'text']
            chips = ''.join(f'<a class="chip" href="{u("/" + s_ + "/")}">{l}</a>' for s_, l in categories())
            body = '<section class="flow">' + ''.join(render_item(i) for i in intro) + f'</section><nav class="chips">{chips}</nav>' + card_list(arts)
        elif n in cat_slugs:
            sel = [a for a in arts if any(cat_slug(c) == n for c in a['cats'])]
            chips = ''.join(f'<a class="chip"{" aria-current=\"page\"" if s_ == n else ""} href="{u("/" + s_ + "/")}">{l}</a>' for s_, l in categories())
            head = f'<section class="flow"><h1>{cat_label(n)}</h1></section>'
            body = head + f'<nav class="chips">{chips}</nav>' + card_list(sel)
        elif n == 'collaboration':
            body = collab_page()
        elif n == 'on-parle-de-nous':
            body = press_page()
        elif n == 'sources':
            note = t('', '<p><em>Our sources document is written in French.</em></p>')
            body = (''.join(render_block(b) for b in blocks) + f'<section class="flow">{note}</section>' +
                    f'<div class="doc-embed"><iframe src="{SOURCES_DOC}" title="{t("Nos sources", "Our sources")}" loading="lazy"></iframe></div>')
        else:
            body = ''.join(render_block(b) for b in blocks)
        title = d['title'] or 'Ordres de grandeur'
        if n == 'on-parle-de-nous':
            title = t('On parle de nous', 'In the press') + ' | Ordres de grandeur'
        elif n == 'collaboration':
            title = t('Collaboration', 'Work with us') + ' | Ordres de grandeur'
        active = slug if slug in dict(nav_items()) else ('articles' if n in cat_slugs else None)
        write(slug, page(slug, title, d.get('description', ''), body, None, active))

    livre_page()
    write_404()
    return names, arts


def main():
    names, arts = build('fr')
    build('en')
    LANG[0] = 'fr'
    urls = ['', 'livre'] + [n for n in names if n != 'index']
    with open(os.path.join(ROOT, 'sitemap.xml'), 'w') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for pre in ('', 'en/'):
            f.write(''.join(f'<url><loc>{SITE}/{pre}{x + "/" if x else ""}</loc></url>\n' for x in sorted(urls)))
        f.write('</urlset>\n')
    print(f'built {len(names)} pages x 2 languages ({len(arts)} articles)')


def write_404():
    body = (f'<section class="flow"><h1>{t("Page introuvable", "Page not found")}</h1>'
            f'<p>{t("Cette page n&#39;existe pas ou a été déplacée.", "This page does not exist or has moved.")}</p>'
            f'<p class="btn-row"><a class="btn" href="{u("/")}">{t("Retour à l&#39;accueil", "Back to home")}</a></p></section>')
    if LANG[0] == 'fr':
        with open(os.path.join(ROOT, '404.html'), 'w', encoding='utf-8') as f:
            f.write(page('404', 'Page introuvable | Ordres de grandeur', '', body))


if __name__ == '__main__':
    main()
