#!/usr/bin/env python3
"""Woolwich Arsenal and surrounding south-east London area pages.

Clones personal-trainer-woolwich.html (the template, same copy, prices and FAQs) for each new area,
re-indexes Woolwich and Plumstead, and adds every page to the areas hub, sitemap.xml, llms.txt and llms-full.txt.
Only facts Dean has confirmed are used: Dean travels to the client, trains in parks or home gardens, sessions
from GBP 50, and coverage outside his usual area is confirmed by postcode. No trainer is named and no trainer
is said to be based in these areas. Safe to re-run.
"""
import html, math, re, json

BASE = (51.5416, -0.0033)  # Stratford centre (same as apply_area_links.py)
TODAY = '2026-12-06'

# slug, name, postcode, borough, (lat, lon), parks, transport sentence (or '')
AREAS = [
    ('woolwich-arsenal', 'Woolwich Arsenal', 'SE18', 'Greenwich, London', (51.4900, 0.0693),
     ['Royal Arsenal Gardens', 'Woolwich Common', 'Thames Path'],
     'Woolwich Arsenal has DLR and Southeastern rail services, with Elizabeth line services nearby at Woolwich station.'),
    ('abbey-wood', 'Abbey Wood', 'SE2', 'Greenwich, London', (51.4915, 0.1203),
     ['Lesnes Abbey Woods', 'Bostall Woods'],
     'Abbey Wood has Elizabeth line and Southeastern rail services.'),
    ('thamesmead', 'Thamesmead', 'SE28', 'Greenwich, London', (51.5035, 0.1160),
     ['Southmere Lake', 'Birchmere Park', 'Thames Path'], ''),
    ('eltham', 'Eltham', 'SE9', 'Greenwich, London', (51.4500, 0.0530),
     ['Eltham Park South', 'Avery Hill Park', 'Oxleas Wood'],
     'Eltham has Southeastern rail services.'),
    ('shooters-hill', 'Shooters Hill', 'SE18', 'Greenwich, London', (51.4670, 0.0640),
     ['Oxleas Wood', 'Shrewsbury Park', 'Woolwich Common'], ''),
    ('kidbrooke', 'Kidbrooke', 'SE3', 'Greenwich, London', (51.4620, 0.0330),
     ['Sutcliffe Park', 'Cator Park'],
     'Kidbrooke has Southeastern rail services.'),
    ('welling', 'Welling', 'DA16', 'Bexley, London', (51.4640, 0.1050),
     ['Danson Park', 'Falconwood Field'],
     'Welling has Southeastern rail services.'),
]
REINDEX = ['woolwich', 'plumstead']  # existing pages that were noindex and are now wanted in Google
NEW = [a[0] for a in AREAS]
NEIGHBOURS = {  # who to link to in the 'Personal Training Near X' block (slug lists, existing pages first)
    'woolwich-arsenal': ['woolwich', 'plumstead', 'charlton', 'north-woolwich', 'greenwich'],
    'abbey-wood': ['thamesmead', 'plumstead', 'woolwich-arsenal', 'welling', 'woolwich'],
    'thamesmead': ['abbey-wood', 'woolwich-arsenal', 'plumstead', 'north-woolwich', 'woolwich'],
    'eltham': ['shooters-hill', 'kidbrooke', 'plumstead', 'woolwich-arsenal', 'charlton'],
    'shooters-hill': ['eltham', 'plumstead', 'woolwich-arsenal', 'kidbrooke', 'charlton'],
    'kidbrooke': ['eltham', 'shooters-hill', 'charlton', 'blackheath', 'greenwich'],
    'welling': ['abbey-wood', 'plumstead', 'eltham', 'woolwich-arsenal', 'thamesmead'],
    'woolwich': ['woolwich-arsenal', 'plumstead', 'charlton', 'north-woolwich', 'shooters-hill', 'abbey-wood'],
    'plumstead': ['woolwich-arsenal', 'woolwich', 'abbey-wood', 'shooters-hill', 'charlton'],
}

def hav(a, b, c, d):
    R = 3958.8; p = math.pi / 180
    x = math.sin((c - a) * p / 2) ** 2 + math.cos(a * p) * math.cos(c * p) * math.sin((d - b) * p / 2) ** 2
    return 2 * R * math.asin(math.sqrt(x))

def read(p): return open(p, encoding='utf-8').read()
def write(p, s): open(p, 'w', encoding='utf-8').write(s)

def join(items):
    return items[0] if len(items) == 1 else ', '.join(items[:-1]) + ' and ' + items[-1]

def title_of(slug):
    try:
        m = re.search(r'<title>Personal Trainer (.+?) \|', read(f'personal-trainer-{slug}.html'))
        return html.unescape(m.group(1)) if m else slug.replace('-', ' ').title()
    except FileNotFoundError:
        return dict((a[0], a[1]) for a in AREAS).get(slug, slug.replace('-', ' ').title())

def nearby_block(slug):
    pills = ' '.join(f'<a class="area-pill" href="/personal-trainer-{o}">{html.escape(title_of(o))}</a>' for o in NEIGHBOURS[slug])
    return pills

def set_nearby(s, slug):
    return re.sub(r'(Personal Training Near [^<]*</h2>.*?<div class="areas-grid">)(.*?)(</div>\s*</div></section>)',
                  lambda m: m.group(1) + nearby_block(slug) + m.group(3), s, count=1, flags=re.S)

def build(template, slug, name, pc, borough, geo, parks, transport):
    d = hav(*BASE, *geo)
    miles = f'{d:.1f}'; km = f'{d * 1.609:.1f}'
    plist = join(parks); p2 = join(parks[:2]) if len(parks) > 1 else parks[0]
    s = template
    # 1. location-specific phrases first, as tokens, so the generic rename below leaves them alone
    s = s.replace('Woolwich Common, Royal Arsenal Gardens and Thames Path', '@@PLIST@@')
    p2c = ', '.join(parks[:2])
    s = s.replace('Woolwich Common and local parks', f'{p2c} and local parks')
    s = s.replace('Woolwich Common and Royal Arsenal Gardens and local parks', f'{p2c} and local parks')
    s = s.replace('Woolwich Common and Royal Arsenal Gardens', '@@P2@@')
    s = s.replace('Woolwich Common personal trainer', f'{parks[0]} personal trainer')
    s = s.replace('Sessions near Woolwich Common, Royal Arsenal Gardens and Thames Path.', f'Sessions near {plist}.')
    s = re.sub(r'(Training Locations in Woolwich</h2>\s*<div class="areas-grid">\s*).*?(\s*<span class="area-pill">Your home garden</span>)',
               lambda m: m.group(1) + ''.join(f'<span class="area-pill">{html.escape(p)}</span>' for p in parks) + m.group(2), s, count=1, flags=re.S)
    note = f'{name} has {plist} nearby for outdoor sessions.' + (f' {transport}' if transport else '')
    s = re.sub(r'<p style="margin-top:16px;">Woolwich has Woolwich Common.*?</p>', f'<p style="margin-top:16px;">{html.escape(note, quote=False)}</p>', s, count=1, flags=re.S)
    # 2. distance wording
    near = d <= 5.0
    if near:
        far_txt = f"sits inside Dean's East London service area."
    else:
        far_txt = f"is further out, so send your postcode and we'll confirm availability. We're building coverage around @@WOOL@@ and south-east London."
    s = s.replace('Woolwich is about 4.6 miles (7.3 km) in a straight line from Stratford, where DB\'s Workouts is based, and sits inside Dean\'s East London service area.',
                  f"Woolwich is about {miles} miles ({km} km) in a straight line from Stratford, where DB's Workouts is based, and {far_txt}")
    s = s.replace("Woolwich is about 4.6 miles from Dean's Stratford base.",
                  f"Woolwich is about {miles} miles from Dean's Stratford base." + ('' if near else ' Send your postcode to confirm availability.'))
    s = s.replace('Woolwich is about 4.6 miles (7.3 km)', f'Woolwich is about {miles} miles ({km} km)')
    # 3. generic rename, slug, postcode, geo
    s = s.replace('North Woolwich', '@@NW@@')
    s = s.replace('personal-trainer-woolwich', f'personal-trainer-{slug}')
    s = s.replace('Woolwich, East London', f'{name}, East London' if borough.startswith('Greenwich') else f'{name}, South East London')
    s = s.replace('WOOLWICH', name.upper())
    s = s.replace('Woolwich', name).replace('SE18', pc)
    s = s.replace('51.4905;0.064', f'{geo[0]};{geo[1]}').replace('51.4905, 0.064', f'{geo[0]}, {geo[1]}')
    s = s.replace('"latitude": 51.4905', f'"latitude": {geo[0]}').replace('"longitude": 0.064', f'"longitude": {geo[1]}')
    s = s.replace('"name": "Greenwich, London"', f'"name": "{borough}"')
    s = s.replace(f'{name} Common', 'Woolwich Common')
    s = s.replace('@@WOOL@@', 'Woolwich').replace('@@PLIST@@', plist).replace('@@P2@@', p2).replace('@@NW@@', 'North Woolwich')
    s = s.replace('%20in%20' + name + '.', '%20in%20' + name.replace(' ', '%20') + '.')
    s = s.replace('<meta name="robots" content="noindex, follow">', '<meta name="robots" content="index, follow">')
    s = set_nearby(s, slug)
    return s

def reindex(slug):
    f = f'personal-trainer-{slug}.html'
    s = read(f)
    s2 = s.replace('<meta name="robots" content="noindex, follow">', '<meta name="robots" content="index, follow">')
    s2 = set_nearby(s2, slug) if slug in NEIGHBOURS else s2
    if s2 != s: write(f, s2)

def update_sitemap(slugs):
    sm = read('sitemap.xml')
    for slug in slugs:
        loc = f'https://dbworkouts.co.uk/personal-trainer-{slug}'
        if f'<loc>{loc}</loc>' in sm: continue
        entry = f'  <url><loc>{loc}</loc><lastmod>{TODAY}</lastmod><changefreq>monthly</changefreq><priority>0.80</priority></url>\n'
        anchor = '</urlset>'
        sm = sm.replace(anchor, entry + anchor, 1)
    write('sitemap.xml', sm)

def update_hub(new):
    f = 'personal-trainer-east-london-areas.html'
    s = read(f)
    for slug, name in new:
        href = f'/personal-trainer-{slug}'
        if f'href="{href}">' in s: continue
        pill = f' <a class="area-pill" href="{href}">{html.escape(name)}</a>\n'
        # insert alphabetically into the all-areas pill list
        pills = list(re.finditer(r'^ <a class="area-pill" href="/personal-trainer-[^"]+">([^<]+)</a>\n', s, re.M))
        pos = None
        for m in pills:
            if html.unescape(m.group(1)).lower() > name.lower(): pos = m.start(); break
        if pos is None: pos = pills[-1].end()
        s = s[:pos] + pill + s[pos:]
        # ItemList schema: append at the end with the next position
        last = list(re.finditer(r'"position": (\d+),\s*"name": "Personal Trainer [^"]+",\s*"url": "[^"]+"\s*}', s))[-1]
        n = int(last.group(1)) + 1
        item = f',\n        {{\n          "@type": "ListItem",\n          "position": {n},\n          "name": "Personal Trainer {name}",\n          "url": "https://dbworkouts.co.uk{href}"\n        }}'
        s = s[:last.end()] + item + s[last.end():]
    write(f, s)

def update_llms(new):
    for f in ('llms.txt', 'llms-full.txt'):
        try: s = read(f)
        except FileNotFoundError: continue
        names = [n for _, n in new]
        # 1. 'Towns covered' sentence
        m = re.search(r'(Towns covered: )([^\n]*)', s)
        if m:
            have = m.group(2).rstrip()
            tail = '.' if have.endswith('.') else ''
            have = have.rstrip('.')
            add = [n for n in names if n not in have]
            if add: s = s[:m.start(2)] + have + ', ' + ', '.join(add) + tail + s[m.end(2):]
        # 2. one local page line each, after the last 'Personal trainer in' line
        lines = re.findall(r'^- \[Personal trainer in [^\n]*\n', s, re.M)
        if lines:
            last = lines[-1]
            ins = ''.join(f'- [Personal trainer in {n}](https://dbworkouts.co.uk/personal-trainer-{sl})\n' for sl, n in new
                          if f'personal-trainer-{sl})' not in s)
            if ins: s = s.replace(last, last + ins, 1)
        write(f, s)

def main():
    tpl = read('personal-trainer-woolwich.html')
    for a in AREAS:
        write(f'personal-trainer-{a[0]}.html', build(tpl, *a))
    for slug in REINDEX: reindex(slug)
    # second pass: the nearby blocks of new pages link to pages that now exist
    for a in AREAS:
        f = f'personal-trainer-{a[0]}.html'; write(f, set_nearby(read(f), a[0]))
    update_sitemap(REINDEX + NEW)
    update_hub([(a[0], a[1]) for a in AREAS])
    update_llms([('woolwich', 'Woolwich'), ('plumstead', 'Plumstead')] + [(a[0], a[1]) for a in AREAS])
    # keep apply_area_links.py from putting noindex back
    p = 'apply_area_links.py'; s = read(p)
    if "'woolwich-arsenal'" not in s:
        keep = ', '.join(f"'{x}'" for x in REINDEX + NEW)
        s = s.replace("KEEP = {", "KEEP = {" + keep + ", ", 1)
        write(p, s)
    un = json.load(open('area_unindexed.json'))
    un = [u for u in un if u not in REINDEX]
    json.dump(un, open('area_unindexed.json', 'w'), indent=1)
    for a in AREAS: print(f'{a[0]:18} {hav(*BASE, *a[4]):.1f} miles from Stratford')

if __name__ == '__main__':
    main()
