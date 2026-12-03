"""Extract content from the Hostinger Website Builder HTML pages into JSON (reading order)."""
import json, re, sys, glob, os
from bs4 import BeautifulSoup

def var(style, name):
    m = re.search(r'--' + re.escape(name) + r':([^;]+)', style or '')
    return m.group(1).strip() if m else None

def row_key(el):
    st = el.get('style', '')
    r = var(st, 'm-grid-row') or var(st, 'grid-row') or '0/0'
    c = var(st, 'm-grid-column') or var(st, 'grid-column') or '0/0'
    return (int(r.split('/')[0]), int(c.split('/')[0]))

def clean_html(node):
    for t in node.find_all(True):
        keep = {}
        if t.name == 'a' and t.get('href'): keep['href'] = t['href']
        if t.name == 'img' and t.get('src'): keep['src'] = t['src']; keep['alt'] = t.get('alt', '')
        t.attrs = keep
    for t in node.find_all('span'): t.unwrap()
    h = node.decode_contents()
    h = re.sub(r'<p>\s*(<br/?>)?\s*</p>', '', h)
    return h.strip()

def img_src(img):
    u = img.get('src') or ''
    # original asset without resizing
    m = re.search(r'assets\.zyrosite\.com/cdn-cgi/image/[^/]+/(.+)$', u)
    return 'https://assets.zyrosite.com/' + m.group(1) if m else u

def extract(path):
    s = BeautifulSoup(open(path, encoding='utf-8'), 'html.parser')
    out = {'title': s.title.string if s.title else '', 'description': '', 'blocks': []}
    md = s.find('meta', attrs={'name': 'description'})
    if md: out['description'] = md.get('content', '')
    for ld in s.find_all('script', type='application/ld+json'):
        try: out['ld'] = json.loads(ld.string)
        except Exception: pass
    og = s.find('meta', attrs={'property': 'og:image'})
    if og: out['og_image'] = og.get('content')
    page = s.select_one('.page__blocks') or s
    for b in page.find_all(class_='block', recursive=True):
        if b.find_parent(class_='block'): continue
        blk = {'id': b.get('id'), 'cls': b.get('class'), 'items': []}
        bg = b.select_one('.block-background img')
        if bg: blk['background'] = img_src(bg)
        els = [e for e in b.find_all(class_='layout-element') if 'layout-element--layout' in e.get('class', []) and not e.find_parent(class_='layout-element')]
        if els:
            for e in sorted(els, key=row_key):
                it = None
                comp = ' '.join(e.find(class_='layout-element__component').get('class', [])) if e.find(class_='layout-element__component') else ''
                link = e.find('a')
                if 'GridTextBox' in comp:
                    it = {'type': 'text', 'html': clean_html(e.find(class_='text-box'))}
                elif 'GridImage' in comp:
                    img = e.find('img')
                    if img: it = {'type': 'image', 'src': img_src(img), 'alt': img.get('alt', ''), 'href': link.get('href') if link else None}
                elif 'GridButton' in comp:
                    it = {'type': 'button', 'text': e.get_text(' ', strip=True), 'href': link.get('href') if link else None}
                elif 'GridVideo' in comp or 'GridEmbed' in comp:
                    f = e.find('iframe')
                    it = {'type': 'embed', 'src': f.get('src') if f else None, 'raw': str(e)[:500]}
                elif 'GridSocialIcons' in comp:
                    it = {'type': 'social'}
                else:
                    it = {'type': 'other', 'comp': comp, 'text': e.get_text(' ', strip=True)[:300], 'links': [a.get('href') for a in e.find_all('a')], 'imgs': [img_src(i) for i in e.find_all('img')]}
                if it is not None:
                    st = e.get('style', '')
                    it['col'] = var(st, 'grid-column'); it['row'] = var(st, 'grid-row')
                blk['items'].append(it)
        else:
            blk['raw_text'] = b.get_text(' | ', strip=True)[:2000]
            blk['links'] = [(a.get('href'), a.get_text(' ', strip=True)) for a in b.find_all('a')]
            blk['imgs'] = [img_src(i) for i in b.find_all('img')]
        out['blocks'].append(blk)
    return out

if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    os.makedirs(dst, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(src, '*.html'))):
        name = os.path.basename(f)[:-5]
        json.dump(extract(f), open(os.path.join(dst, name + '.json'), 'w'), ensure_ascii=False, indent=1)
