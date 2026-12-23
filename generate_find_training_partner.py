#!/usr/bin/env python3
"""Builds /find-a-training-partner (landing page + registration form) from the pair-training page,
adds it to the sitemap, llms.txt and llms-full.txt, and links to it from the homepage and the pair page.
Safe to run more than once. The form posts to the coach app: POST /api/public/training-partners.
No prices are typed here except the ones already on the site: pair pay-as-you-go £75 total, so £37.50 each."""
import json, re
from pathlib import Path

ROOT = Path(__file__).parent
URL = 'https://dbworkouts.co.uk/find-a-training-partner'
TITLE = "Find a Training Partner in East London | Share the Cost | DB's Workouts"
DESC = "Find a training partner in East London. Register for £37.50 per person, your half of a £75 pair session. Coached outdoors. No match guaranteed."
TODAY = '2026-12-23'

FAQ = [
 ("How much does registration cost?", "Registration is £37.50 per person, covering your half of a £75 pair session. It is not an extra fee on top of your half of that session. We cannot guarantee a match, but we will contact you when a potential one becomes available."),
 ("How much do I pay?", "Pair sessions are £75 per session for two people at pay as you go, so each person's share is £37.50. A one-to-one pay-as-you-go session is £50. Each person pays their own share separately, and the price is shown to you before you agree to anything."),
 ("Does DB's Workouts offer free trial sessions?", "No. DB's Workouts does not offer free trial sessions. You can have a free consultation call, which is a conversation about your goals rather than a training session."),
 ("Who sees my details?", "Only DB's Workouts. Your name, phone number, email and location are never shared with a possible partner unless you say yes. When we suggest a match we describe it without your details, and you choose whether to go ahead."),
 ("Will you match me automatically?", "No. The matching tool only suggests possible pairs. Dean reviews every suggestion and nothing is confirmed until you and your partner have both accepted the match and the price."),
 ("What happens if my partner cancels or stops?", "If your partner stops training altogether, you go back to the front of the waiting list and the pair price you agreed stays the same for your next partner. If they cannot make one session, see the answer below."),
 ("What if my partner cannot make a session?", "Your session is not cancelled automatically. We tell you straight away, and Dean confirms whether it goes ahead as a one-to-one, moves to another time or is cancelled. If it runs one-to-one, you are told the one-to-one price before the session. Nothing is charged for a session that is cancelled because your partner could not make it, and we never share who cancelled."),
 ("What if I cannot make a session?", "Give at least 24 hours' notice and there is no charge. With less notice, or if you do not attend, the session may be charged in line with your agreement. Your partner's session is not cancelled automatically, and Dean decides what happens to it."),
 ("How do I pay?", "Each person receives their own invoice for their own share and pays it by bank transfer. You are never asked to pay for your partner."),
 ("How do you decide who I am matched with?", "We look at where you live, the days and times you can train, your goals, your fitness level and how often you want to train. Your travel distance, your preference for a partner's gender and a shared time to train are always respected."),
 ("Can I withdraw and have my details deleted?", "Yes. Every email we send has a link to withdraw, which erases your matching registration and history. Established client, health and financial records are reviewed separately for legal, insurance and accounting retention. Contact Dean about those records. You can also ask us on WhatsApp or email."),
 ("Do I need to be experienced?", "No. Beginners are welcome. We try to pair people with a similar fitness level, and sessions can be adapted to each person."),
 ("Where do sessions take place?", "Outdoors in local East London parks, with the equipment provided. Tell us your postcode and how far you are willing to travel."),
]

HOW = [("Register", "Register for £37.50 (your half of a £75 pair session) with your goals, where you live and when you can train."), ("We look for a match", "We compare location, availability, goals, fitness level and sessions per week."), ("Dean reviews it", "Every suggested match is reviewed by Dean. Nothing is automatic."), ("Get a private link", "You see the possible partner described without names or contact details, plus the price per session."), ("Accept or decline", "Each person answers on their own. Declining does not affect your place on the list."), ("Confirm trainer and time", "If you both accept and agree the price, we confirm a trainer, time and place.")]

BENEFITS = [
 ("Share the cost", "Pair sessions are £75 for two, so you pay £37.50 each per session instead of £50 on your own."),
 ("Stay motivated", "Training with someone makes it easier to turn up and keep going on the days you would rather not."),
 ("Similar level and goals", "We look at your goals, fitness level and the days you can train before suggesting anyone."),
 ("Qualified coaching", "Every session is coached by a qualified trainer. Dean Burt is REPs Level 3, qualified since 2019."),
 ("Your say, always", "Nothing is confirmed without your yes, and your details are not shared until you agree."),
]

def chips(name, items):
    return '<div class="tp-chips">' + ''.join(f'<label><input type="checkbox" name="{name}" value="{v}"> {t}</label>' for v, t in items) + '</div>'

GOALS = [('lose_weight','Lose weight'),('build_muscle','Build muscle'),('strength','Get stronger'),('general_fitness','General fitness'),('boxing','Boxing'),('mobility','Mobility'),('event','Train for an event'),('confidence','Build confidence')]
DAYS = [('mon','Mon'),('tue','Tue'),('wed','Wed'),('thu','Thu'),('fri','Fri'),('sat','Sat'),('sun','Sun')]
TIMES = [('morning','Morning (before 12)'),('afternoon','Afternoon (12-5)'),('evening','Evening (after 5)')]

FORM = f'''<div id="tp-form-wrap">
<h2 id="register">Find My <span class="redText">Training Partner</span></h2>
<p>Registration costs £37.50 per person, covering your half of a £75 pair session. Tell us about you and when you can train, and we will look for a suitable training partner.</p>
<form id="tp-form" novalidate>
 <fieldset><legend>About you</legend>
  <div class="tp-row"><label class="tp-f">Full name *<input type="text" name="name" required autocomplete="name" maxlength="100"></label>
  <label class="tp-f">Email *<input type="email" name="email" required autocomplete="email"></label></div>
  <div class="tp-row" style="margin-top:12px"><label class="tp-f">Phone *<input type="tel" name="phone" required autocomplete="tel"></label>
  <label class="tp-f">Age * (18 or over)<input type="number" name="age" required min="18" max="100" inputmode="numeric"></label></div>
  <div class="tp-row" style="margin-top:12px"><label class="tp-f">I am<select name="gender"><option value="prefer_not">Prefer not to say</option><option value="female">Female</option><option value="male">Male</option><option value="other">Other</option></select></label>
  <label class="tp-f">I would like a partner who is<select name="genderPref"><option value="any">No preference</option><option value="female">Female</option><option value="male">Male</option></select></label></div>
 </fieldset>
 <fieldset><legend>Where</legend>
  <div class="tp-row"><label class="tp-f">Postcode *<input type="text" name="postcode" required autocomplete="postal-code" maxlength="10" placeholder="e.g. E15 1AB"></label>
  <label class="tp-f">Preferred training area<input type="text" name="area" maxlength="120" placeholder="e.g. Stratford, Victoria Park"></label></div>
  <label class="tp-f" style="margin-top:12px">Furthest you would travel<select name="maxMiles"><option value="1">1 mile</option><option value="2">2 miles</option><option value="3">3 miles</option><option value="5" selected>5 miles</option><option value="8">8 miles</option><option value="10">10 miles</option><option value="15">15 miles</option></select></label>
 </fieldset>
 <fieldset><legend>Your goals * <small>(choose any)</small></legend>{chips('goals', GOALS)}
  <label class="tp-f" style="margin-top:12px">Anything else about your goals?<textarea name="goalsNote" maxlength="600"></textarea></label></fieldset>
 <fieldset><legend>Training</legend>
  <div class="tp-row"><label class="tp-f">Fitness level<select name="level"><option value="beginner">Beginner</option><option value="intermediate">Intermediate</option><option value="advanced">Advanced</option></select></label>
  <label class="tp-f">Sessions per week<select name="sessionsPerWeek"><option value="1">1</option><option value="2" selected>2</option><option value="3">3</option><option value="4">4 or more</option></select></label></div>
 </fieldset>
 <fieldset><legend>Days you could train * <small>(choose any)</small></legend>{chips('days', DAYS)}</fieldset>
 <fieldset><legend>Times you could train * <small>(choose any)</small></legend>{chips('times', TIMES)}</fieldset>
 <label class="tp-f">Anything we should know? (optional)<textarea name="notes" maxlength="1000" placeholder="Injuries, preferences, a friend you hope to train with…"></textarea></label>
 <div class="tp-hp" aria-hidden="true"><label>Leave this field empty<input type="text" name="hp_check" tabindex="-1" autocomplete="off"></label></div>
 <label class="tp-check"><input type="checkbox" name="consent" required><span>I agree to DB's Workouts using my details to look for a training partner and contact me, as explained in the <a href="/privacy-policy" target="_blank" rel="noopener">privacy policy</a>. My details will not be shared with a partner unless I say yes. I am 18 or over.</span></label>
 <button type="submit">Find My Training Partner</button>
 <small>£37.50 registration. We cannot guarantee a match. DB's Workouts does not offer free trial sessions.</small>
</form>
<p id="tp-msg" role="status" aria-live="polite"></p>
<script>
(function(){{
  var f=document.getElementById('tp-form'),m=document.getElementById('tp-msg'); if(!f)return;
  var API='https://coach.dbworkouts.co.uk/api/public/training-partners',t0=Date.now(),sid=t0.toString(36)+Math.random().toString(36).slice(2,10);
  function vals(n){{return Array.prototype.map.call(f.querySelectorAll('input[name='+n+']:checked'),function(x){{return x.value;}});}}
  function show(text,ok){{m.style.display='block';m.style.color=ok?'#25D366':'#ff5a6e';m.textContent=text;m.tabIndex=-1;m.focus();}}
  f.addEventListener('submit',function(e){{
    e.preventDefault();
    if(!f.checkValidity()){{f.reportValidity();return;}}
    var b=f.querySelector('button[type=submit]'),g=function(n){{return (f.elements[n]&&f.elements[n].value||'').trim();}};
    var body={{submissionId:sid,startedAt:t0,hp_check:g('hp_check'),name:g('name'),email:g('email'),phone:g('phone'),age:Number(g('age')),gender:g('gender'),genderPref:g('genderPref'),postcode:g('postcode'),area:g('area'),maxMiles:Number(g('maxMiles')),goals:vals('goals'),goalsNote:g('goalsNote'),level:g('level'),sessionsPerWeek:Number(g('sessionsPerWeek')),days:vals('days'),times:vals('times'),notes:g('notes'),consent:f.elements.consent.checked,source:'website '+location.pathname}};
    if(!body.name||!body.email||!body.phone||!body.postcode){{show('Please fill in your name, email, phone and postcode.',false);return;}}
    if(!(body.age>=18)){{show('You must be 18 or over to register.',false);return;}}
    if(!body.goals.length){{show('Please choose at least one goal.',false);return;}}
    if(!body.days.length||!body.times.length){{show('Please choose the days and times you could train.',false);return;}}
    if(!body.consent){{show('Please tick the box to agree to the privacy notice.',false);return;}}
    b.disabled=true;b.textContent='Sending...';
    fetch(API,{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify(body)}})
      .then(function(r){{return r.json().catch(function(){{return {{}};}}).then(function(j){{return {{ok:r.ok,j:j}};}});}})
      .then(function(x){{
        if(!x.ok)throw new Error(x.j&&x.j.error||'');
        f.style.display='none';show("Thank you for registering! We'll look for a suitable training partner in your area and contact you when a potential match becomes available.",true);
        try{{if(window.gtag)gtag('event','training_partner_registered',{{event_category:'lead'}});}}catch(_){{}}
      }})
      .catch(function(err){{b.disabled=false;b.textContent='Find My Training Partner';show((err&&err.message)||'Something went wrong. Please WhatsApp or call Dean on 07752 300937.',false);}});
  }});
}})();
</script>
</div>'''

def main_html():
    benefits = ''.join(f'<article><h3>{t}</h3><p>{d}</p></article>' for t, d in BENEFITS)
    faq = ''.join(f'<details><summary>{q}<span aria-hidden="true">+</span></summary><p>{a}</p></details>' for q, a in FAQ)
    steps = ''.join(f'<li>{s}</li>' for s in [
        '<strong>Register</strong> with your goals, where you live and when you can train. Registration is £37.50, covering your half of a £75 pair session.',
        '<strong>We look for a match</strong> using location, availability, goals, fitness level and how often you want to train.',
        '<strong>Dean reviews it.</strong> Nothing happens automatically.',
        '<strong>You get a private link</strong> describing the possible partner without names or contact details, and the price per session.',
        '<strong>You each choose</strong> to accept or decline on your own. Declining has no effect on your place on the list.',
        '<strong>If you both accept</strong> and agree the price, we confirm a trainer, a time and a place.',
    ])
    return f'''<main id="main-content" class="seo-page">
<section class="seo-hero"><div class="seo-wrap seo-hero-grid">
<div><p class="seo-kicker">PAIR PERSONAL TRAINING &middot; EAST LONDON</p><h1>Find a Training Partner. Share the Cost. <span class="redText">Reach Your Goals.</span></h1>
<p class="seo-lead">Want to train with someone but do not have anyone to train with? Register for £37.50 (your half of a £75 pair session) and we will look for a training partner who fits your location, schedule, goals and fitness level. Each of you pays your own share of a pair session.</p>
<div class="seo-actions"><a class="db-btn db-btn-primary" href="#register">Find My Training Partner</a><a class="seo-text-link" href="#how-it-works">How it works</a></div>
<p class="seo-note">£37.50 registration &middot; No match guaranteed &middot; Your details stay private</p></div>
<figure class="seo-hero-photo"><img src="/pics/IMG_7911_SnapseedCopy.jpg" alt="Two clients training together on exercise mats in an East London park" fetchpriority="high" decoding="async" width="585" height="329"><figcaption><span>DB&rsquo;S WORKOUTS &middot; OUTDOORS, TOGETHER</span><strong>Good company. A shared goal.</strong></figcaption></figure>
</div></section>
<div class="seo-trust"><div class="seo-wrap"><a href="/testimonials"><b>5.0 &#9733;&#9733;&#9733;&#9733;&#9733;</b><span>70 Google reviews</span></a><span><b>Since 2019</b>Qualified personal trainer</span><span><b>&pound;37.50 each</b>Per pair session</span><span><b>£37.50 registration</b>Your half of a £75 pair session</span></div></div>
<div class="seo-wrap seo-content">
<section class="seo-section"><h2>Why train with a partner?</h2><div class="tp-benefits">{benefits}</div></section>
<section class="seo-section" id="how-it-works"><h2>How it works</h2><ol class="tp-steps">{steps}</ol></section>
<section class="seo-section"><h2>What it costs</h2>
<p>Pair sessions are for two people and cost &pound;75 per session at pay as you go, so each person pays <strong>&pound;37.50</strong>. A one-to-one pay-as-you-go session is &pound;50. You each pay your own share separately, and you see the price before you agree to anything. If your partner cancels, your price does not go up. DB&rsquo;s Workouts does not offer free trial sessions. See the <a href="/pricing">full prices</a> or read about <a href="/pair-personal-training-east-london">pair personal training</a>.</p></section>
<section class="seo-section"><h2>Your details stay private</h2>
<p>We never put your name, number, email or exact location in front of a possible partner. We describe the match, you decide, and contact details are only shared if you both agree. You can withdraw and erase your matching registration and history at any time. Established client, health and financial records are reviewed separately. Read our <a href="/privacy-policy">privacy policy</a>.</p></section>
<section class="seo-section">{FORM}</section>
<section class="seo-section seo-faq-section"><div class="seo-faq"><h2>Your questions answered</h2>{faq}</div></section>
<section class="seo-section"><div class="info-block"><h2>Explore your training options</h2><div class="areas-grid"><a class="area-pill" href="/pair-personal-training-east-london">Pair Personal Training</a> <a class="area-pill" href="/pricing">Pricing</a> <a class="area-pill" href="/personal-trainer-east-london-areas">Areas we cover</a> <a class="area-pill" href="/personal-training-for-beginners-east-london">Beginner Personal Training</a> <a class="area-pill" href="/boxing-fitness-east-london">Boxing Fitness</a> <a class="area-pill" href="/refer-a-friend">Refer a Friend</a> <a class="area-pill" href="/contact">Contact Dean</a></div></div></section>
<section class="seo-final"><p class="seo-kicker">LET&rsquo;S GET STARTED</p><h2>Better together.</h2><p>Register in two minutes and we will do the looking. Prefer to talk first? Book a free consultation call with Dean.</p><div class="seo-actions"><a class="db-btn db-btn-primary" href="#register">Find My Training Partner</a><a class="seo-text-link" href="https://wa.me/447752300937">Message Dean on WhatsApp</a></div><p class="seo-note">£37.50 registration &middot; Your half of a £75 pair session</p></section>
</div></main>'''

def schema():
    return json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "speakable": {"@type": "SpeakableSpecification", "cssSelector": ["h1", ".seo-lead", ".seo-faq summary"]}, "@id": URL + "#webpage", "url": URL, "name": TITLE, "description": DESC, "inLanguage": "en-GB", "isPartOf": {"@id": "https://dbworkouts.co.uk/#website"}, "about": {"@id": URL + "#service"}},
        {"@type": "Service", "@id": URL + "#service", "name": "Find a Training Partner", "serviceType": "Pair Personal Training", "description": DESC, "url": URL,
         "provider": {"@type": "LocalBusiness", "@id": "https://dbworkouts.co.uk/#business", "name": "DB's Workouts", "url": "https://dbworkouts.co.uk/"}, "areaServed": {"@type": "Place", "name": "East London"}},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://dbworkouts.co.uk/"}, {"@type": "ListItem", "position": 2, "name": "Pair Personal Training", "item": "https://dbworkouts.co.uk/pair-personal-training-east-london"}, {"@type": "ListItem", "position": 3, "name": "Find a Training Partner", "item": URL}]},
        {"@type": "HowTo", "name": "How to find a training partner with DB's Workouts", "description": "Register for £37.50 (your half of a £75 pair session), get matched with care, and accept or decline on your own.", "step": [{"@type": "HowToStep", "position": i + 1, "name": n, "text": t2} for i, (n, t2) in enumerate(HOW)]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
    ]}, ensure_ascii=False)

def esc(s): return s.replace('&', '&amp;').replace('"', '&quot;').replace("'", '&#x27;')

def build_page():
    s = (ROOT / 'pair-personal-training-east-london.html').read_text()
    old = 'https://dbworkouts.co.uk/pair-personal-training-east-london'
    s = re.sub(r'<title>.*?</title>', f'<title>{esc(TITLE)}</title>', s, 1, re.S)
    s = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + esc(DESC), s, 1)
    s = re.sub(r'(<meta name="keywords" content=")[^"]*', lambda m: m.group(1) + 'find a training partner, workout partner East London, pair personal training East London, share personal training cost, training buddy London', s, 1)
    s = s.replace(old, URL)
    for prop in ('og:title', 'twitter:title'):
        s = re.sub(rf'(<meta (?:property|name)="{prop}" content=")[^"]*', lambda m: m.group(1) + esc(TITLE), s)
    for prop in ('og:description', 'twitter:description'):
        s = re.sub(rf'(<meta (?:property|name)="{prop}" content=")[^"]*', lambda m: m.group(1) + esc(DESC), s)
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">' + schema() + '</script>', s, 1, re.S)
    s = s.replace('<body class="sport-site sport-pair-personal-training-east-london">', '<body class="sport-site sport-find-a-training-partner">')
    s = re.sub(r'<main id="main-content" class="seo-page">.*?</main>', lambda m: main_html(), s, 1, re.S)
    if 'training-partner.css' not in s:
        s = s.replace('</head>', '<link rel="stylesheet" href="/Styles/training-partner.css?v=1">\n</head>', 1)
    (ROOT / 'find-a-training-partner.html').write_text(s)

def add_after(path, marker_re, line, check):
    p = ROOT / path
    t = p.read_text()
    if check in t: return
    m = re.search(marker_re, t)
    assert m, (path, marker_re)
    t = t[:m.end()] + line + t[m.end():]
    p.write_text(t)

def wire():
    add_after('sitemap.xml', r'  <url><loc>https://dbworkouts.co.uk/pair-personal-training-east-london</loc>.*?</url>\n', f'  <url><loc>{URL}</loc><lastmod>{TODAY}</lastmod></url>\n', URL)
    line = f'- [Find a Training Partner]({URL}): Register for £37.50 (your half of a £75 pair session) to find a training partner in East London and share the cost of pair personal training (£37.50 each per session at the £75 pair price). No match is guaranteed and details are never shared without consent.\n'
    for f in ('llms.txt', 'llms-full.txt'):
        add_after(f, r'- \[Pair Personal Training\]\(https://dbworkouts.co.uk/pair-personal-training-east-london\):.*\n', line, URL)
    # homepage: promo band after the training section, and a link in the "more ways" row
    idx = ROOT / 'index.html'
    t = idx.read_text()
    if 'tp-promo' not in t:
        promo = '''<section class="tp-promo" aria-labelledby="tp-heading"><div class="tp-promo-inner"><div><span class="eyebrow">TRAIN TOGETHER</span><h2 id="tp-heading">Find a training partner.<br><span>Share the cost.</span></h2><p>No one to train with? Register for £37.50 (your half of a £75 pair session) and we will look for someone who fits your location, schedule, goals and fitness level. You each pay your own share of a pair session. No match is guaranteed, and your details are never shared without your say-so.</p><a class="tp-btn" href="/find-a-training-partner#register">Find My Training Partner</a></div><ul><li>&pound;37.50 each<small>per pair session, instead of &pound;50 on your own</small></li><li>Matched with care<small>location, times, goals and fitness level</small></li><li>You decide<small>nothing is confirmed until you both say yes</small></li></ul></div></section>
'''
        t = t.replace('<section class="section about-section" data-reveal>', promo + '<section class="section about-section" data-reveal>', 1)
        t = t.replace('<a href="/pair-personal-training-east-london">Pair training</a>', '<a href="/pair-personal-training-east-london">Pair training</a><a href="/find-a-training-partner">Find a training partner</a>', 1)
        t = t.replace('<link rel="stylesheet" href="/Styles/home.min.css?v=20261202">', '<link rel="stylesheet" href="/Styles/home.min.css?v=20261202">\n  <link rel="stylesheet" href="/Styles/training-partner.css?v=1">', 1)
        idx.write_text(t)
    for fn, anchor in (('personal-trainer-east-london-areas.html', '<section class="seo-section"><h2>Choose your <span class="redText">area</span></h2>'), ('refer-a-friend.html', None)):
        p = ROOT / fn; x = p.read_text()
        if '/find-a-training-partner' in x: continue
        if anchor:
            x = x.replace(anchor, anchor + '<p>No one to train with? <a href="/find-a-training-partner">Find a training partner</a> and share the cost of pair sessions.</p>', 1)
        else:
            x = x.replace('</main>', '<section class="seo-section"><p>Prefer to meet someone new? <a href="/find-a-training-partner">Register to find a training partner</a>.</p></section></main>', 1)
        p.write_text(x)
    # pair page: a pointer to the new page
    pp = ROOT / 'pair-personal-training-east-london.html'
    t = pp.read_text()
    if '/find-a-training-partner' not in t:
        t = t.replace('<section class="seo-section"><h2>Different starting points, personal coaching</h2>', '<section class="seo-section"><h2>No one to train with?</h2> <p>Do not have a friend or partner to bring? <a href="/find-a-training-partner">Register to find a training partner</a>. Registration is £37.50 per person, covering your half of a £75 pair session; we look for someone at a similar level near you, and nothing is confirmed until you both agree.</p></section> <section class="seo-section"><h2>Different starting points, personal coaching</h2>', 1)
        pp.write_text(t)
    # pricing page: pointer under the pair block
    pr = ROOT / 'pricing.html'
    t = pr.read_text()
    if '/find-a-training-partner' not in t:
        t = t.replace('<a href="/pair-personal-training-east-london" class="db-btn db-btn-primary" style="margin-top:20px">Explore pair sessions</a>', '<a href="/pair-personal-training-east-london" class="db-btn db-btn-primary" style="margin-top:20px">Explore pair sessions</a> <a href="/find-a-training-partner" class="db-btn db-btn-ghost" style="margin-top:20px">Find a training partner</a>', 1)
        pr.write_text(t)

if __name__ == '__main__':
    build_page(); wire(); print('done')
