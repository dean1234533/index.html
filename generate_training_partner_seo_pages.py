#!/usr/bin/env python3
"""Area pages and keyword pages for Find a Training Partner. Run AFTER generate_find_training_partner.py.

Area pages (one per core area) reuse the real park names and postcodes from each area's existing personal-trainer page.
No claim is made that anyone is waiting in an area, that a trainer is based there, or that a match is guaranteed.
Keyword pages each target one search intent with their own copy. Safe to re-run."""
import html, json, re
from pathlib import Path
import generate_find_training_partner as G

ROOT = G.ROOT
BASE = 'https://dbworkouts.co.uk/'
NOISE = ('home garden', 'outdoor gym', 'Private gym')
AREAS = {  # slug -> (existing page, name override)
 'stratford': 'Stratford', 'ilford': 'Ilford', 'hackney': 'Hackney', 'walthamstow': 'Walthamstow', 'leyton': 'Leyton', 'leytonstone': 'Leytonstone',
 'wanstead': 'Wanstead', 'romford': 'Romford', 'barking': 'Barking', 'dagenham': 'Dagenham', 'goodmayes': 'Goodmayes', 'chingford': 'Chingford',
 'bow': 'Bow', 'mile-end': 'Mile End', 'canary-wharf': 'Canary Wharf', 'canning-town': 'Canning Town', 'east-ham': 'East Ham', 'forest-gate': 'Forest Gate',
 'london-fields': 'London Fields', 'hackney-wick': 'Hackney Wick', 'dalston': 'Dalston', 'bethnal-green': 'Bethnal Green', 'greenwich': 'Greenwich',
 'woolwich': 'Woolwich', 'plumstead': 'Plumstead', 'woolwich-arsenal': 'Woolwich Arsenal', 'islington': 'Islington',
}
GROUPS = [
 ['stratford', 'bow', 'mile-end', 'east-ham', 'forest-gate', 'canning-town', 'hackney-wick', 'london-fields'],
 ['hackney', 'dalston', 'bethnal-green', 'london-fields', 'hackney-wick', 'islington'],
 ['walthamstow', 'leyton', 'leytonstone', 'wanstead', 'chingford'],
 ['ilford', 'goodmayes', 'barking', 'dagenham', 'romford'],
 ['canary-wharf', 'greenwich', 'woolwich', 'plumstead', 'woolwich-arsenal'],
]
SE = {'woolwich', 'plumstead', 'woolwich-arsenal'}

def page_file(slug): return 'outdoor-pt-walthamstow.html' if slug == 'walthamstow' else f'personal-trainer-{slug}.html'
def page_url(slug): return page_file(slug)[:-5]
def e(s): return html.escape(s, quote=True)

def area_facts(slug):
    s = (ROOT / page_file(slug)).read_text()
    pills = [html.unescape(p) for p in re.findall(r'<span class="area-pill[^>]*>(.*?)</span>', s)]
    parks = [re.sub(r'\s*\(.*?\)|, [A-Z]+\d+$', '', p) for p in pills if not any(n in p for n in NOISE)]
    lead = html.unescape(re.search(r'class="seo-lead">(.*?)</p>', s).group(1))
    pcs = re.findall(r'\b([A-Z]{1,2}\d{1,2})\b', lead.replace('&', '&'))
    return parks[:4], list(dict.fromkeys(pcs))[:3]

def join(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]

def build(slug, title, desc, kicker, h1, lead, extra_html, extra_faq, crumb, area_prefill='', hub_after=''):
    """Landing-page copy with a new head, hero, extra section and extra FAQ."""
    s = (ROOT / 'find-a-training-partner.html').read_text()
    s = re.sub(r'<section class="seo-section" id="tp-near">.*?</section>\n', '', s, flags=re.S)
    url = BASE + slug
    s = s.replace(G.URL, url)
    s = re.sub(r'<title>.*?</title>', lambda m: f'<title>{G.esc(title)}</title>', s, 1, re.S)
    for pat in (r'(<meta name="description" content=")[^"]*', r'(<meta property="og:description" content=")[^"]*', r'(<meta name="twitter:description" content=")[^"]*'):
        s = re.sub(pat, lambda m: m.group(1) + G.esc(desc), s, 1)
    for pat in (r'(<meta property="og:title" content=")[^"]*', r'(<meta name="twitter:title" content=")[^"]*'):
        s = re.sub(pat, lambda m: m.group(1) + G.esc(title), s, 1)
    s = re.sub(r'(<meta name="keywords" content=")[^"]*', lambda m: m.group(1) + G.esc(crumb.lower() + ', find a training partner, pair personal training East London'), s, 1)
    faq = G.FAQ + extra_faq
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title, "description": desc, "inLanguage": "en-GB", "isPartOf": {"@id": BASE + "#website"}, "about": {"@id": url + "#service"}, "speakable": {"@type": "SpeakableSpecification", "cssSelector": ["h1", ".seo-lead", ".seo-faq summary"]}},
        {"@type": "Service", "@id": url + "#service", "name": crumb, "serviceType": "Pair Personal Training", "description": desc, "url": url, "provider": {"@type": "LocalBusiness", "@id": BASE + "#business", "name": "DB's Workouts", "url": BASE}, "areaServed": {"@type": "Place", "name": area_prefill or "East London"}},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": BASE}, {"@type": "ListItem", "position": 2, "name": "Find a Training Partner", "item": G.URL}, {"@type": "ListItem", "position": 3, "name": crumb, "item": url}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
    ]}
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>', s, 1, re.S)
    s = s.replace('sport-find-a-training-partner', 'sport-' + slug)
    s = re.sub(r'<p class="seo-kicker">PAIR PERSONAL TRAINING &middot; EAST LONDON</p><h1>.*?</h1>\s*<p class="seo-lead">.*?</p>',
              lambda m: f'<p class="seo-kicker">{kicker}</p><h1>{h1}</h1>\n<p class="seo-lead">{lead}</p>', s, 1, re.S)
    s = s.replace('<section class="seo-section"><h2>Why train with a partner?</h2>', extra_html + '<section class="seo-section"><h2>Why train with a partner?</h2>', 1)
    # extra FAQ entries (visible)
    more = ''.join(f'<details><summary>{e(q)}<span aria-hidden="true">+</span></summary><p>{e(a)}</p></details>' for q, a in extra_faq)
    s = s.replace('<div class="seo-faq"><h2>Your questions answered</h2>', '<div class="seo-faq"><h2>Your questions answered</h2>' + more, 1)
    if area_prefill:
        s = s.replace('<input type="text" name="area" maxlength="120"', f'<input type="text" name="area" value="{e(area_prefill)}" maxlength="120"', 1)
    s = s.replace('<a class="area-pill" href="/pair-personal-training-east-london">Pair Personal Training</a>', '<a class="area-pill" href="/find-a-training-partner">Find a Training Partner</a> <a class="area-pill" href="/pair-personal-training-east-london">Pair Personal Training</a>', 1)
    (ROOT / f'{slug}.html').write_text(s)
    return url

def area_pages():
    out = []
    for slug, name in AREAS.items():
        parks, pcs = area_facts(slug)
        pc = ' and '.join(pcs[:2]) if pcs else ''
        grp = next(g for g in GROUPS if slug in g)
        near = [x for x in grp if x != slug][:5]
        pk = f'Training takes place in local parks such as {join(parks)}.' if parks else 'Training takes place in local parks and open spaces.'
        se = ' We are building coverage around south-east London, so send your postcode and we will confirm what is available before you go any further.' if slug in SE else ''
        pages_slug = f'find-a-training-partner-{slug}'
        extra = f'''<section class="seo-section"><h2>Training partner in {name}{f" ({pc})" if pc else ""}</h2>
<p>Register to find someone to share personal training with near {name}. {pk} Your postcode and how far you will travel decide who we can suggest, so a partner could live in a nearby area as well.{se}</p>
<p>You can read about training in the area on our <a href="/{page_url(slug)}">personal trainer in {name}</a> page, or see <a href="/pair-personal-training-east-london">how pair sessions work</a>.</p>
<p>Also see: {" &middot; ".join(f'<a href="/find-a-training-partner-{x}">{AREAS[x]}</a>' for x in near)}.</p></section>
'''
        faq = [(f"Can I find a training partner in {name}?", f"You can register, and we will look for someone near {name} based on your postcode, travel distance, availability, goals and fitness level. We cannot promise a match, and we will contact you if a potential one becomes available."),
               (f"Where would we train near {name}?", (f"Sessions are outdoors, for example at {join(parks)}, and the exact place is agreed with you both." if parks else "Sessions are outdoors in local parks, and the exact place is agreed with you both.") + " Send your postcode to confirm.")]
        url = build(pages_slug, f"Find a Training Partner in {name} | Share the Cost | DB's Workouts",
                    f"Find a training partner in {name}. Register for £37.50 per person, your half of a £75 pair session. Coached outdoors. No match guaranteed.",
                    f"TRAINING PARTNER &middot; {e(name.upper())}", f'Find a Training Partner in <span class="redText">{e(name)}</span>',
                    f"Want to train with someone near {e(name)}? Register for £37.50 (your half of a £75 pair session) and we will look for a partner who fits your location, schedule, goals and fitness level. You each pay your own share of a pair session.",
                    extra, faq, f"Find a Training Partner in {name}", area_prefill=name)
        out.append((pages_slug, name))
    return out

KEYWORD = [
 ('find-a-workout-partner-east-london', "Find a Workout Partner in East London | DB's Workouts", 'WORKOUT PARTNER &middot; EAST LONDON', 'Find a Workout Partner in <span class="redText">East London</span>', 'Workout Partner East London',
  "Looking for a workout partner who turns up? Register for £37.50 (your half of a £75 pair session) and we will look for someone near you with similar goals, who can train when you can. Coached outdoor pair sessions, with the cost shared.",
  "Find a workout partner in East London. Register for £37.50 per person, your half of a £75 pair session. Coached outdoors. No match guaranteed.",
  '<section class="seo-section"><h2>A workout partner who is coached</h2><p>A friend who trains with you can be great, but plans fall through. Here you register, we look for someone with a matching schedule, and the sessions are coached by a qualified trainer, so you are not working out alone or guessing what to do. Sessions are outdoors in East London parks.</p></section>\n',
  [("Is this a workout buddy app?", "No. It is a registration with DB's Workouts. We look for a suitable partner ourselves, Dean reviews each suggestion, and you both agree before anything is confirmed.")]),
 ('share-the-cost-of-personal-training-london', "Share the Cost of Personal Training in London | DB's Workouts", 'SHARE THE COST &middot; EAST LONDON', 'Share the Cost of <span class="redText">Personal Training</span>', 'Share the Cost of Personal Training',
  "Personal training is a one-to-one price of £50 a session at pay as you go. Train as a pair and each person pays £37.50. Do not have someone to share with? Register and we will look for a partner.",
  "Share personal training costs in East London. Register for £37.50 per person, your half of a £75 pair session. Coached outdoors. No match guaranteed.",
  '<section class="seo-section"><h2>The numbers</h2><p>A one-to-one pay-as-you-go session is £50. A pair session is £75 for two people, which is £37.50 each. That is £12.50 less per person per session, or £125 over ten pay-as-you-go sessions. Each person pays their own share separately, and the price is confirmed with you before you agree to anything. Session blocks have their own prices on the <a href="/pricing">pricing page</a>. DB&rsquo;s Workouts does not offer free trial sessions.</p></section>\n',
  [("How much do I save by sharing?", "At pay as you go, £12.50 per person per session: £37.50 each for a pair session instead of £50 one-to-one. Block prices are different, so see the pricing page.")]),
 ('training-buddy-east-london', "Find a Training Buddy in East London | DB's Workouts", 'TRAINING BUDDY &middot; EAST LONDON', 'Find a Training Buddy in <span class="redText">East London</span>', 'Training Buddy East London',
  "No one to train with? Register for £37.50 (your half of a £75 pair session) and we will look for a training buddy near you, then a qualified trainer coaches you both outdoors. Nothing is confirmed until you both say yes.",
  "Find a training buddy in East London. Register for £37.50 per person, your half of a £75 pair session. Coached outdoors. No match guaranteed.",
  '<section class="seo-section"><h2>Better than going alone</h2><p>Training with someone makes it easier to turn up on the days you would rather skip. We look at where you are, when you can train and what you are aiming for, then suggest a possible buddy. You see a description, not a name, until you both agree.</p></section>\n',
  [("Will my buddy know who I am straight away?", "No. We describe a possible match without names or contact details, and only introduce you if you both agree to share them.")]),
 ('female-training-partner-east-london', "Find a Female Training Partner in East London | DB's Workouts", 'TRAINING PARTNER &middot; EAST LONDON', 'Find a Female <span class="redText">Training Partner</span>', 'Female Training Partner East London',
  "Prefer to train with another woman? Register for £37.50 (your half of a £75 pair session) and say you would like a female partner. That preference is always respected when we look for a match. No match can be guaranteed.",
  "Find a female training partner in East London. Register for £37.50 per person, your half of a £75 pair session. Coached outdoors. No match guaranteed.",
  '<section class="seo-section"><h2>Your preference is a rule, not a suggestion</h2><p>The registration form asks who you would like to train with. If you choose a female partner, we will only suggest women who are also happy to train with you. Details are never shared without your say-so. See also our <a href="/female-personal-trainer-east-london">female personal trainer</a> page.</p></section>\n',
  [("Can I choose a female partner?", "Yes. Choose it on the form and we will only suggest women. We cannot promise one will be available straight away.")]),
 ('beginner-training-partner-east-london', "Find a Training Partner for Beginners in East London | DB's Workouts", 'BEGINNERS WELCOME &middot; EAST LONDON', 'Find a Training Partner for <span class="redText">Beginners</span>', 'Beginner Training Partner East London',
  "New to training and nervous about starting? Register for £37.50 (your half of a £75 pair session) and tell us your level. We try to suggest someone at a similar stage, and a qualified trainer adapts every session to you both.",
  "Find a beginner training partner in East London. Register for £37.50 per person, your half of a £75 pair session. Coached outdoors. No match guaranteed.",
  '<section class="seo-section"><h2>Starting together</h2><p>Many people put off training because they do not want to be the weakest in the room. Tell us you are a beginner and we will look for a partner at a similar level, so you can start at the same pace. Exercises and intensity are adapted to each of you. See also <a href="/personal-training-for-beginners-east-london">personal training for beginners</a>.</p></section>\n',
  [("Do I need to be fit to register?", "No. Choose beginner on the form. We look for a similar level, and sessions are adapted to each person.")]),
]

def keyword_pages():
    out = []
    for slug, title, kicker, h1, crumb, lead, desc, extra, faq in KEYWORD:
        build(slug, title, desc, kicker, h1, lead, extra, faq, crumb)
        out.append((slug, crumb))
    return out

def wire(areas, kws):
    sm = (ROOT / 'sitemap.xml').read_text()
    for slug, _ in areas + kws:
        u = BASE + slug
        if f'<loc>{u}</loc>' not in sm:
            sm = sm.replace('</urlset>', f'  <url><loc>{u}</loc><lastmod>{G.TODAY}</lastmod></url>\n</urlset>', 1)
    (ROOT / 'sitemap.xml').write_text(sm)
    block = '\n## Find a Training Partner pages\n' + ''.join(f'- [{n}]({BASE}{s}): Register for £37.50 (your half of a £75 pair session) to find a training partner and share the cost of pair personal training (£37.50 each per session). No match guaranteed.\n' for s, n in [(a, f'Find a Training Partner in {n}') for a, n in areas] + kws)
    for f in ('llms.txt', 'llms-full.txt'):
        t = (ROOT / f).read_text()
        if '## Find a Training Partner pages' not in t:
            (ROOT / f).write_text(t.rstrip('\n') + '\n' + block)
    # the main page links to all of them
    p = ROOT / 'find-a-training-partner.html'
    t = p.read_text()
    if 'tp-near' not in t:
        sec = '<section class="seo-section" id="tp-near"><h2>Find a training partner near you</h2><div class="areas-grid">' + ' '.join(f'<a class="area-pill" href="/{s}">{n}</a>' for s, n in areas) + '</div><h3>Looking for something specific?</h3><div class="areas-grid">' + ' '.join(f'<a class="area-pill" href="/{s}">{n}</a>' for s, n in kws) + '</div></section>\n'
        t = t.replace('<section class="seo-section seo-faq-section">', sec + '<section class="seo-section seo-faq-section">', 1)
        p.write_text(t)

if __name__ == '__main__':
    a = area_pages(); k = keyword_pages()
    # area_pages() names are used as link labels
    a2 = [(s, n) for s, n in a]
    wire(a2, k)
    print(len(a), 'area pages,', len(k), 'keyword pages')
