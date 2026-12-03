"""Build the static Ordres de grandeur site from content/*.json into the repo root.

Usage: python3 tools/build.py   (run from the repo root)
"""
import json, glob, os, re, html, urllib.request, datetime, shutil
from bs4 import BeautifulSoup

AUTHORS = {}
import hashlib
CSS_VERSION = hashlib.md5(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'style.css'), 'rb').read()).hexdigest()[:8]

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, 'content')
IMG_DIR = os.path.join(ROOT, 'assets', 'img')
SITE = 'https://ordres-de-grandeur.com'

NAV = [('', 'Accueil'), ('livre', 'Le livre'), ('a-propos', 'À propos'), ('videos', 'Vidéos'), ('collaboration', 'Collaboration'),
       ('articles', 'Articles'), ('sources', 'Sources'), ('on-parle-de-nous', 'On parle de nous')]
CATEGORIES = [('biodiversite', 'Biodiversité'), ('climat', 'Climat'), ('economie', 'Économie'), ('energie', 'Énergie'),
              ('environnement', 'Environnement'), ('physique', 'Physique'), ('sante', 'Santé'), ('sociologie', 'Sociologie')]
CAT_BY_LABEL = {re.sub(r'[^A-Z]', '', l.upper().replace('É', 'E')): s for s, l in CATEGORIES}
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


SCALE = [('10<sup>-6</sup> m', 'une bactérie'), ('10<sup>0</sup> m', 'un humain'), ('10<sup>7</sup> m', 'la Terre'),
         ('10<sup>11</sup> m', 'Terre - Soleil'), ('10<sup>26</sup> m', "l'univers observable")]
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
    h = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', h)
    h = re.sub(r'src="(https://assets\.zyrosite\.com/[^"]+)"', lambda m: 'src="' + local_img(m.group(1)) + '"', h)
    return h


# ---------------------------------------------------------------- layout
def page(slug, title, description, body, image=None, active=None):
    url = SITE + '/' + (slug + '/' if slug else '')
    nav = '\n'.join(
        f'<li><a href="/{s + "/" if s else ""}"{" aria-current=\"page\"" if s == active else ""}>{l}</a></li>' for s, l in NAV)
    socials = '\n'.join(
        f'<a href="{u}" target="_blank" rel="noopener" aria-label="{n}"><svg viewBox="0 0 24 24" aria-hidden="true">{p}</svg></a>' for n, u, p in SOCIALS)
    foot_nav = ''.join(f'<li><a href="/{s_ + "/" if s_ else ""}">{l}</a></li>' for s_, l in NAV)
    og_img = f'<meta property="og:image" content="{SITE}{image}">' if image else ''
    return f'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description or '')}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description or '')}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
{og_img}
<link rel="icon" href="/assets/favicon.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow:ital,wght@0,400;0,500;0,700;1,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css?v={CSS_VERSION}">
</head>
<body>
<header class="site-header">
  <div class="bar">
  <a class="logo" href="/"><img src="/assets/logo.jpeg" alt="Ordres de grandeur" width="112" height="50"></a>
  <button class="burger" aria-label="Menu" aria-expanded="false" onclick="this.setAttribute('aria-expanded', this.getAttribute('aria-expanded')!=='true')"><span></span><span></span><span></span></button>
  <nav><ul>
{nav}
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
      <p>Le monde raconté par les nombres. Vulgarisation scientifique, en vidéos, en articles et en livre.</p>
    </div>
    <nav aria-label="Pied de page"><ul>{foot_nav}</ul></nav>
    <div>
      <p class="foot-title">Nous suivre</p>
      <div class="socials">
{socials}
      </div>
      <p>Contact : <a href="mailto:{EMAIL}">{EMAIL}</a></p>
    </div>
  </div>
  <p class="copy">© {datetime.date.today().year} Ordres de grandeur</p>
</footer>
<div class="lightbox" hidden><button class="lightbox-close" aria-label="Fermer">&times;</button><img alt=""></div>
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
    d = os.path.join(ROOT, slug) if slug else ROOT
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
    with open(os.path.join(CONTENT, name + '.json'), encoding='utf-8') as f:
        return json.load(f)


def parse_article(name, d):
    if d.get('ld', {}).get('@type') != 'Article':
        return None
    head = next(b for b in d['blocks'] if not b['items'] and b.get('raw_text'))
    parts = [p.strip() for p in head['raw_text'].split('|') if p.strip()]
    title = parts[0]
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
    main = [i for i in main if not (i['type'] == 'text' and 'derniers articles' in i['html'])]
    cover = d.get('og_image') or d['ld'].get('image')
    return dict(slug=name, title=title, cats=cats, author=author, read=read, date=date, side=side, main=main,
                cover=cover, description=d.get('description', ''))


def fr_date(dt):
    mois = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']
    return f'{dt.day} {mois[dt.month - 1]} {dt.year}'


def card_list(arts):
    out = []
    for a in arts:
        cats = ' · '.join(a['cats'])
        out.append(f'''<a class="post-card" href="/{a["slug"]}/">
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
    aside = '<p class="side-label">Écrit par</p>' + ''.join(cards)
    main = [i for i in a['main'] if not (i['type'] == 'button' and 'Soutenir' in i.get('text', ''))]
    cats = ' · '.join(f'<a href="/{CAT_BY_LABEL[re.sub(r"[^A-Z]", "", c.upper().replace("É", "E"))]}/">{c}</a>' for c in a['cats'])
    body = f'''<article class="post">
<header class="post-head">
  <h1>{html.escape(a["title"])}</h1>
  <p class="cat">{cats}</p>
  <p class="meta">{html.escape(a["author"])}<br>{fr_date(a["date"])} · {a["read"].replace("read", "de lecture")}</p>
</header>
<div class="post-layout">
  <div class="post-body">
{chr(10).join(render_item(i) for i in main)}
  </div>
  <aside class="post-side">{aside}</aside>
</div>
</article>
<section class="latest">
<h3>Nos derniers articles</h3>
{card_list([x for x in latest if x["slug"] != a["slug"]][:4])}
</section>'''
    return page(a['slug'], f'{a["title"]} | Ordres de grandeur', a['description'], body, local_img(a['cover']), 'articles')


# ---------------------------------------------------------------- collaboration
COLLAB_PARTNERS = [
    {'name': 'Lumni (France TV)', 'what': '80 vidéos pour vulgariser la science auprès des plus jeunes.',
     'examples': [('La force de traînée : explication', None),
                  ('Une super Terre découverte par le télescope James Webb', 'https://www.tiktok.com/@lumnifr/video/7382602879338663201'),
                  ('La taille du noyau atomique', None)]},
    {'name': 'CEA', 'what': "Commissariat à l'énergie atomique et aux énergies alternatives.",
     'examples': [('Les panneaux solaires à haut rendement', None)]},
]


def collab_page():
    partners = []
    for p_ in COLLAB_PARTNERS:
        ex = ''.join(
            f'<li><a href="{u}" target="_blank" rel="noopener">{html.escape(t)}</a></li>' if u else f'<li>{html.escape(t)}</li>'
            for t, u in p_['examples'])
        partners.append(f'<article class="partner"><h3>{html.escape(p_["name"])}</h3><p>{html.escape(p_["what"])}</p><ul>{ex}</ul></article>')
    return f'''<section class="collab-hero">
  <p class="eyebrow">Travaillons ensemble</p>
  <h1>Collaboration</h1>
  <p class="lead">Institutions, médias, laboratoires, entreprises : nous créons avec vous des contenus scientifiques rigoureux, chiffrés et accessibles au plus grand nombre.</p>
  <p class="cta"><a class="btn" href="mailto:{EMAIL}">Nous écrire</a><a class="btn btn-ghost" href="{INSTAGRAM}" target="_blank" rel="noopener">Nous contacter sur Instagram</a></p>
</section>
<section class="collab-facts wide">
  <div><b>80</b><span>vidéos réalisées pour Lumni (France TV)</span></div>
  <div><b>100</b><span>questions dans notre livre <a href="/livre/">De la fourmi à la galaxie</a></span></div>
  <div><b>3</b><span>scientifiques pour écrire, tourner et monter</span></div>
</section>
<section class="offers wide">
  <h2>Ce que nous proposons</h2>
  <div class="offer-grid">
    <article class="offer">
      <span class="offer-num">01</span>
      <h3>Création de vidéos</h3>
      <p>Des vidéos de vulgarisation pour mettre en valeur la science, la recherche, l'industrie, ou pour expliquer un concept. Nous prenons en charge toute la production pour les réseaux sociaux : écriture, tournage, montage, sous-titrage et animation si besoin.</p>
    </article>
    <article class="offer">
      <span class="offer-num">02</span>
      <h3>Diffusion sur nos réseaux</h3>
      <p>Selon les projets, nous pouvons publier sur nos comptes (Instagram, TikTok, Facebook, YouTube) ou co-publier avec le partenaire.</p>
    </article>
  </div>
</section>
<section class="partners wide">
  <h2>Ils nous ont fait confiance</h2>
  <div class="partner-grid">{''.join(partners)}</div>
</section>
<section class="collab-cta wide">
  <h2>Un projet en tête ?</h2>
  <p>Écrivez-nous de préférence par e-mail : nous vous répondons rapidement.</p>
  <p class="cta"><a class="btn btn-light" href="mailto:{EMAIL}">{EMAIL}</a></p>
</section>'''


# ---------------------------------------------------------------- press
def press_page():
    with open(os.path.join(CONTENT, 'presse.json'), encoding='utf-8') as f:
        items = json.load(f)

    def card(it):
        quote = f'<blockquote>« {html.escape(it["extrait"])} »</blockquote>' if it.get('extrait') else ''
        link = (f'<a class="press-link" href="{it["lien"]}" target="_blank" rel="noopener">Lire l\'article &rarr;</a>'
                if it.get('lien') else '<span class="press-link press-link--off">Édition papier</span>')
        return f'''<article class="press-card">
  <header><span class="press-media">{html.escape(it["media"])}</span><span class="press-date">{html.escape(it.get("date") or "")}</span></header>
  <h3>{html.escape(it.get("titre") or "")}</h3>
  {quote}
  {link}
</article>'''

    featured = next((it for it in items if it.get('une')), None)
    feat = ''
    if featured:
        feat = f'''<section class="press-featured wide">
  <blockquote>« {html.escape(featured["extrait"])} »</blockquote>
  <p class="press-featured-src"><b>{html.escape(featured["media"])}</b>, {html.escape(featured.get("date") or "")}
  {f'· <a href="{featured["lien"]}" target="_blank" rel="noopener">lire l\'article</a>' if featured.get("lien") else ''}</p>
</section>'''
    years = {}
    for it in items:
        m = re.search(r'(20\d\d)', it.get('date') or '')
        years.setdefault(m.group(1) if m else 'Et aussi', []).append(it)
    order = sorted([y for y in years if y != 'Et aussi'], reverse=True) + (['Et aussi'] if 'Et aussi' in years else [])
    groups = ''.join(
        f'<section class="press-year wide"><h2>{y}</h2><div class="press-grid">{"".join(card(it) for it in years[y])}</div></section>'
        for y in order)
    logos = ''.join(f'<li>{html.escape(it["media"])}</li>' for it in items)
    return f'''<section class="press-hero">
  <p class="eyebrow">Revue de presse</p>
  <h1>On parle de nous</h1>
  <p class="lead">Magazines scientifiques, presse jeunesse, médias d'actualité : ils ont parlé d'Ordres de grandeur. Merci à eux !</p>
</section>
<section class="press wide"><ul>{logos}</ul></section>
{feat}
{groups}
<section class="collab-cta wide">
  <h2>Vous êtes journaliste ?</h2>
  <p>Pour une interview, un portrait ou un exemplaire presse du livre <a href="/livre/">De la fourmi à la galaxie</a>, écrivez-nous.</p>
  <p class="cta"><a class="btn btn-light" href="mailto:{EMAIL}">{EMAIL}</a></p>
</section>'''


# ---------------------------------------------------------------- book
def book_val(key, placeholder):
    v = BOOK.get(key)
    return v if v else f'<span class="todo">{placeholder}</span>'


def book_cover():
    if BOOK.get('cover'):
        return f'<img class="book-cover zoomable" src="{BOOK["cover"]}" alt="Couverture du livre De la fourmi à la galaxie" tabindex="0" role="button" aria-label="Agrandir la couverture">'
    return '<div class="book-cover book-cover--placeholder"><span>De la fourmi<br>à la galaxie</span><small>couverture à venir</small></div>'


def book_buttons():
    buy = BOOK.get('buy_url')
    b = f'<a class="btn btn-light" href="{buy}" target="_blank" rel="noopener">Commander le livre</a>' if buy else '<span class="btn btn-light is-disabled">Commande bientôt disponible</span>'
    return b


def book_feature():
    return f'''<section class="book-feature">
  <div class="book-inner">
    {book_cover()}
    <div>
      <p class="eyebrow">Nouveau · Le livre</p>
      <h2>{book_val('title', 'Titre du livre')}</h2>
      <p class="book-sub">{book_val('subtitle', 'Sous-titre')}</p>
      <p>{book_val('pitch', 'Présentation du livre en deux ou trois phrases : ce qu’on y apprend, pour qui, et pourquoi il prolonge nos vidéos.')}</p>
      <p class="book-meta">{book_val('publisher', 'Éditeur')} · {book_val('date', 'Date de sortie')}</p>
      <p class="cta">{book_buttons()}<a class="btn btn-ghost-light" href="/livre/">En savoir plus</a></p>
    </div>
  </div>
</section>'''


def livre_page():
    body = f'''<section class="book-hero wide">
  {book_cover()}
  <div>
    <p class="eyebrow">Le livre</p>
    <h1>{book_val('title', 'Titre du livre')}</h1>
    <p class="book-sub">{book_val('subtitle', 'Sous-titre')}</p>
    <p class="book-meta">{book_val('publisher', 'Éditeur')} · {book_val('date', 'Date de sortie')}</p>
    <p class="cta">{book_buttons().replace('btn-light', '')}</p>
  </div>
</section>
<section class="flow">
  <h2>Le livre en quelques mots</h2>
  <p>{book_val('pitch', 'Présentation détaillée du livre.')}</p>
  <p class="book-details">{BOOK.get('details', '')}</p>
  <h2>Au sommaire</h2>
  <ol class="chapters">{"".join(f'<li><span>{t}</span><small>{n} questions</small></li>' for t, n in BOOK['chapters'])}</ol>
  <p class="cta"><a class="btn btn-ghost" href="{BOOK['extract_url']}" target="_blank" rel="noopener">Feuilleter un extrait</a></p>
  <h2>Les auteurs</h2>
  <p>Baptiste Arnaud, Niels Dutrievoz et Arthur Gublin, le trio derrière Ordres de grandeur. <a href="/a-propos/">En savoir plus sur nous &rarr;</a></p>
</section>'''
    write('livre', page('livre', 'Le livre | Ordres de grandeur', 'Le livre Ordres de grandeur.', body, None, 'livre'))


# ---------------------------------------------------------------- main
def main():
    names = [os.path.basename(f)[:-5] for f in glob.glob(os.path.join(CONTENT, '*.json'))]
    names = [n for n in names if n != 'presse']
    data = {n: load(n) for n in names}
    arts = sorted(filter(None, (parse_article(n, d) for n, d in data.items())), key=lambda a: a['date'], reverse=True)
    art_slugs = {a['slug'] for a in arts}
    AUTHORS.update(build_authors(arts, data['a-propos']))


    for a in arts:
        write(a['slug'], render_article(a, arts))

    cat_slugs = {s for s, _ in CATEGORIES}
    for n, d in data.items():
        if n in art_slugs or n == 'nous-soutenir':
            continue
        slug = '' if n == 'index' else n
        blocks = [b for b in d['blocks'] if b['items'] and not is_footer_block(b)]
        if n == 'index':
            hero = blocks[0]['items']
            h1 = next(i for i in hero if i['type'] == 'text' and '<h1' in i['html'])
            img = next(i for i in hero if i['type'] == 'image')
            txt = [i for i in hero if i['type'] == 'text' and i is not h1]
            paras = re.findall(r'<p>.*?</p>', ''.join(fix_links(t['html']) for t in txt), re.S)
            scale = ''.join(f'<li><b>{v}</b><span>{l}</span></li>' for v, l in SCALE)
            press = ''.join(f'<li>{p}</li>' for p in PRESS)
            chips = ''.join(f'<a class="chip" href="/{s_}/">{l}</a>' for s_, l in CATEGORIES)
            socials_btns = ''.join(f'<a class="btn btn-ghost" href="{u}" target="_blank" rel="noopener">{nm}</a>' for nm, u, _ in SOCIALS[:3] + SOCIALS[4:])
            body = f'''<section class="hero wide">
  <div class="hero-text">
    <p class="eyebrow">Vulgarisation scientifique</p>
    <h1>Le monde raconté<br>par les <em>nombres</em></h1>
    <div class="lead">{paras[0] if paras else ""}</div>
    <p class="cta"><a class="btn" href="/livre/">Découvrir le livre</a><a class="btn btn-ghost" href="/articles/">Lire nos articles</a></p>
  </div>
  <figure class="hero-img"><img src="{local_img(img["src"])}" alt="Baptiste, Niels et Arthur, l'équipe d'Ordres de grandeur"></figure>
</section>
<section class="scale wide" aria-label="Échelle des ordres de grandeur"><ol>{scale}</ol></section>
{book_feature()}
<section class="mission">
  <h2>Notre démarche</h2>
  {"".join(paras[1:])}
</section>
<section class="home-articles wide">
  <div class="section-head"><h2>Derniers articles</h2><a href="/articles/">Tous les articles &rarr;</a></div>
  <nav class="chips chips-left">{chips}</nav>
  {card_list(arts[:6])}
</section>
<section class="press wide">
  <p class="eyebrow">Ils parlent de nous</p>
  <ul>{press}</ul>
  <p><a href="/on-parle-de-nous/">Voir les articles de presse &rarr;</a></p>
</section>
<section class="videos-cta wide">
  <h2>Nos vidéos</h2>
  <p>Des formats courts pour explorer, en une minute, l'infiniment petit et l'infiniment grand.</p>
  {insta_feed()}
  <p class="cta">{socials_btns}</p>
</section>'''
        elif n == 'videos':
            body = render_block(blocks[0]) + insta_feed() + f'<p class="btn-row"><a class="btn" href="{INSTAGRAM}" target="_blank" rel="noopener">Voir nos vidéos sur Instagram</a></p>'
        elif n == 'articles':
            intro = [i for i in blocks[0]['items'] if i['type'] == 'text']
            chips = ''.join(f'<a class="chip" href="/{s}/">{l}</a>' for s, l in CATEGORIES)
            body = '<section class="flow">' + ''.join(render_item(i) for i in intro) + f'</section><nav class="chips">{chips}</nav>' + card_list(arts)
        elif n in cat_slugs:
            label = dict(CATEGORIES)[n]
            key = re.sub(r'[^A-Z]', '', label.upper().replace('É', 'E'))
            sel = [a for a in arts if any(re.sub(r'[^A-Z]', '', c.upper().replace('É', 'E')) == key for c in a['cats'])]
            chips = ''.join(f'<a class="chip"{" aria-current=\"page\"" if s == n else ""} href="/{s}/">{l}</a>' for s, l in CATEGORIES)
            body = ''.join(render_block(b) for b in blocks) + f'<nav class="chips">{chips}</nav>' + card_list(sel)
        elif n == 'collaboration':
            body = collab_page()
        elif n == 'on-parle-de-nous':
            body = press_page()
        elif n == 'sources':
            body = ''.join(render_block(b) for b in blocks) + f'<div class="doc-embed"><iframe src="{SOURCES_DOC}" title="Nos sources" loading="lazy"></iframe></div>'
        else:
            body = ''.join(render_block(b) for b in blocks)
        title = d['title'] or 'Ordres de grandeur'
        if n == 'on-parle-de-nous':
            title = 'On parle de nous | Ordres de grandeur'
        active = slug if slug in dict(NAV) else ('articles' if n in cat_slugs else None)
        write(slug, page(slug, title, d.get('description', ''), body, None, active))

    livre_page()
    # 404 + sitemap
    write_404()
    urls = ['', 'livre'] + [n for n in names if n not in ('index', 'nous-soutenir')]
    with open(os.path.join(ROOT, 'sitemap.xml'), 'w') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        f.write(''.join(f'<url><loc>{SITE}/{u + "/" if u else ""}</loc></url>\n' for u in sorted(urls)))
        f.write('</urlset>\n')
    print(f'built {len(names)} pages ({len(arts)} articles)')


def write_404():
    body = '<section class="flow"><h1>Page introuvable</h1><p>Cette page n\'existe pas ou a été déplacée.</p><p class="btn-row"><a class="btn" href="/">Retour à l\'accueil</a></p></section>'
    with open(os.path.join(ROOT, '404.html'), 'w', encoding='utf-8') as f:
        f.write(page('404', 'Page introuvable | Ordres de grandeur', '', body))


if __name__ == '__main__':
    main()
