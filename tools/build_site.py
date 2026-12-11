#!/usr/bin/env python3
"""Build tool for boramedianetwork.com (static HTML).

What it does (safe to re-run):
  1. Writes partials/header.html and partials/footer.html from the service catalogue.
  2. Applies that shared header and footer to every site page (bootcamp landing pages excluded).
  3. Generates /services (services.html) and one detail page per service in /services/<slug>.html.
  4. Adds a "services in this category" block to the four category pages.
  5. Adds the new pages to sitemap.xml.

Usage:  python3 tools/build_site.py
Edit service copy in tools/services_data.py, nav/footer markup in this file.
"""
import html, json, os, re, sys, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from services_data import CATEGORIES, CASES, SERVICES, BY_SLUG

SITE = "https://boramedianetwork.com"
CHROME_VER = "20261209"
EXCLUDE = {"bootcamp.html", "learning/spiritual-growth-bootcamp"}
CAT = {k: (label, hub) for k, label, hub in CATEGORIES}
e = lambda s: html.escape(s, quote=True)

# ------------------------------------------------------------------ icons
_I = {
 "monitor": '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/>',
 "gauge": '<path d="M12 14l4-4"/><path d="M3.5 18a9 9 0 1 1 17 0"/>',
 "layout": '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M9 21V9"/>',
 "trend": '<path d="M3 17l6-6 4 4 8-8"/><path d="M14 7h7v7"/>',
 "search": '<circle cx="11" cy="11" r="7"/><path d="M21 21l-4.3-4.3"/>',
 "social": '<circle cx="12" cy="12" r="9"/><path d="M15 8h-2a2 2 0 0 0-2 2v11M9 13h5"/>',
 "briefcase": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2M3 13h18"/>',
 "rank": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
 "chart": '<path d="M3 3v18h18"/><path d="M7 14l3-3 3 3 5-6"/>',
 "bot": '<rect x="4" y="8" width="16" height="12" rx="3"/><path d="M12 8V4M9 14h.01M15 14h.01M2 13v3M22 13v3"/>',
 "spark": '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
 "compass": '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
 "map": '<path d="M9 4L3 6v14l6-2 6 2 6-2V4l-6 2z"/><path d="M9 4v14M15 6v14"/>',
 "route": '<circle cx="6" cy="19" r="2"/><circle cx="18" cy="5" r="2"/><path d="M8 19h8a3 3 0 0 0 0-6H8a3 3 0 0 1 0-6h8"/>',
 "chat": '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/>',
 "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
 "database": '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
 "star": '<path d="M12 3l2.8 5.7 6.2.9-4.5 4.4 1 6.2L12 17.3 6.5 20.2l1-6.2L3 9.6l6.2-.9z"/>',
 "pen": '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
 "play": '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="M10 9l5 3-5 3z"/>',
 "doc": '<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><path d="M14 3v6h6M8 13h8M8 17h5"/>',
 "check": '<path d="M20 6L9 17l-5-5"/>',
 "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
}
def icon(name, size=24, cls=""):
    return (f'<svg class="{cls}" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{_I[name]}</svg>')

CHECK18 = None

def services_in(cat):
    return [s for s in SERVICES if s["cat"] == cat]

def cat_href(k):
    return CAT[k][1] or f"/services#{k}"

# ------------------------------------------------------------------ header / footer
SOCIAL = [
 ("YouTube", "https://www.youtube.com/@BoraMediaAgency", '<path d="M23 12s0-3-1-4a3 3 0 0 0-2-2C18 5 12 5 12 5s-6 0-8 1a3 3 0 0 0-2 2C1 9 1 12 1 12s0 3 1 4a3 3 0 0 0 2 2c2 1 8 1 8 1s6 0 8-1a3 3 0 0 0 2-2c1-1 1-4 1-4ZM10 8l6 4-6 4V8Z" fill="currentColor"/>'),
 ("LinkedIn", "https://www.linkedin.com/company/bora-media-network/", '<path d="M4 3a2 2 0 1 0 0 4 2 2 0 0 0 0-4ZM3 8h2.9v13H3V8Zm6 0h2.8v1.8h.1c.4-.8 1.5-2 3.4-2 3.6 0 4.3 2.3 4.3 5.2V21H17V14.7c0-1.5 0-3.4-2.1-3.4s-2.4 1.6-2.4 3.3V21H9V8Z" fill="currentColor"/>'),
 ("Instagram", "https://www.instagram.com/boramedianetwork/", '<path d="M16 2H8A6 6 0 0 0 2 8v8a6 6 0 0 0 6 6h8a6 6 0 0 0 6-6V8a6 6 0 0 0-6-6Zm4 14a4 4 0 0 1-4 4H8a4 4 0 0 1-4-4V8a4 4 0 0 1 4-4h8a4 4 0 0 1 4 4Zm-8 1.5A4.5 4.5 0 1 0 7.5 13 4.51 4.51 0 0 0 12 17.5Zm5-9.9a1.1 1.1 0 1 0-1.1-1.1 1.1 1.1 0 0 0 1.1 1.1Z" fill="currentColor"/>'),
 ("Facebook", "https://www.facebook.com/boramedianetwork/", '<path d="M14 9h3V6h-3c-1.7 0-3 1.3-3 3v2H9v3h2v6h3v-6h2.2l.8-3H14V9Z" fill="currentColor"/>'),
]
NAV = [("Home", "/"), ("SERVICES", "/services"), ("Case Studies", "/case-studies"), ("Resources", "/resources"), ("Blog", "/blog"), ("Contact", "/contact")]

def header_html():
    cols = []
    for k, label, _ in CATEGORIES:
        links = "".join(f'<li><a href="/services/{s["slug"]}">{e(s["name"])}</a></li>' for s in services_in(k))
        cols.append(f'<div><h3><a href="{cat_href(k)}">{e(label)}</a></h3><ul>{links}</ul></div>')
    mobile_groups = "".join(
        f'<h4>{e(label)}</h4>' + "".join(f'<a href="/services/{s["slug"]}">{e(s["name"])}</a>' for s in services_in(k))
        for k, label, _ in CATEGORIES)
    items = []
    for label, href in NAV:
        if label == "SERVICES":
            items.append(
                '<li class="bm-has-mega"><a class="bm-dd-toggle" href="/services" aria-haspopup="true">Services '
                '<svg class="bm-chev" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M6 9l6 6 6-6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></a>'
                f'<div class="bm-mega" aria-label="Services menu"><div class="bm-mega-inner">{"".join(cols)}</div>'
                '<div class="bm-mega-foot"><p>21 services across websites, advertising, AI, strategy, automation and creative.</p>'
                '<a href="/services">View all services &rarr;</a></div></div></li>')
        else:
            items.append(f'<li><a href="{href}">{label}</a></li>')
    mobile = "".join(f'<a href="{h}">{l}</a>' for l, h in NAV if l not in ("SERVICES",))
    mobile = mobile.replace('<a href="/case-studies">',
        f'<details><summary>Services</summary><div class="bm-mobile-group"><a href="/services"><strong>All services</strong></a>{mobile_groups}</div></details><a href="/case-studies">', 1)
    return f'''<header id="bm-header">
    <div class="bm-header-inner">
      <a class="bm-brand" href="/"><img src="/images/bora-logo.webp" alt="Bora Media Network logo" width="34" height="34"><span>Bora Media Network</span></a>
      <nav class="bm-nav" aria-label="Primary navigation"><ul>{"".join(items)}</ul></nav>
      <a class="bm-btn bm-header-cta" href="/contact">Book a Call</a>
      <button class="bm-hamburger" id="hamburger" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="mobilePanel"><span class="bm-bar"></span><span class="bm-bar"></span><span class="bm-bar"></span></button>
    </div>
    <div class="bm-mobile-panel" id="mobilePanel" aria-label="Mobile navigation">{mobile}<a class="bm-btn" href="/contact">Book a Call</a></div>
  </header>'''

def footer_html():
    social = "".join(f'<a href="{h}" target="_blank" rel="noopener noreferrer" aria-label="{n}"><svg viewBox="0 0 24 24" fill="none" aria-hidden="true">{p}</svg></a>' for n, h, p in SOCIAL)
    svc = "".join(f'<li><a href="{cat_href(k)}">{e(l)}</a></li>' for k, l, _ in CATEGORIES)
    return f'''<footer id="bm-footer">
    <div class="bm-container">
      <div class="bm-f-cols">
        <div class="bm-f-col">
          <a class="bm-footer-logo" href="/"><img src="/images/bora-logo.webp" alt="Bora Media Network logo" width="34" height="34"><span>Bora Media Network</span></a>
          <p>Data-driven marketing that delivers measurable growth.</p>
          <p class="bm-nap">6915 Ranchview Dr NW #151, Calgary, AB T3G 1R8<br><a href="tel:+15879731859">+1 (587) 973-1859</a> · <a href="mailto:hello@boramedianetwork.com">hello@boramedianetwork.com</a></p>
          <div class="bm-social" aria-label="Social media">{social}</div>
        </div>
        <div class="bm-f-col"><h4>Services</h4><ul class="bm-f-links">{svc}<li><a href="/services">All Services</a></li></ul></div>
        <div class="bm-f-col"><h4>Company</h4><ul class="bm-f-links"><li><a href="/about">About Us</a></li><li><a href="/case-studies">Case Studies</a></li><li><a href="/careers">Careers</a></li><li><a href="/contact">Contact</a></li></ul></div>
        <div class="bm-f-col"><h4>Resources</h4><ul class="bm-f-links"><li><a href="/blog">Blog</a></li><li><a href="/resources">Resource Library</a></li><li><a href="/training/digital-marketing-bootcamp">Marketing Bootcamp</a></li><li><a href="/resource/marketing-budget-calculator">Budget Calculator</a></li><li><a href="/resource/marketing-glossary">Marketing Glossary</a></li><li><a href="/faq">FAQ</a></li></ul></div>
      </div>
      <div class="bm-f-bottom">
        <p>&copy; <span id="year" class="current-year">{datetime.date.today().year}</span> Bora Media Network. All rights reserved.</p>
        <ul class="bm-mini"><li><a href="/privacy-policy">Privacy Policy</a></li><li><a href="/terms-of-service">Terms of Service</a></li></ul>
      </div>
    </div>
  </footer>'''

CSS_LINK = f'<link rel="stylesheet" href="/assets/site-chrome.css?v={CHROME_VER}">'
JS_TAG = f'<script src="/assets/site-chrome.js?v={CHROME_VER}" defer></script>'

def apply_chrome(path, hdr, ftr):
    s = open(path, encoding="utf-8").read()
    orig = s
    # header: first <header ...>...</header>
    m = re.search(r"<header\b[^>]*>.*?</header>", s, re.S)
    if not m: return False
    s = s[:m.start()] + hdr + s[m.end():]
    # footer: the LAST <footer>...</footer> (some pages use <footer> inside blockquotes)
    starts = [x.start() for x in re.finditer(r"<footer\b", s)]
    if starts:
        st = starts[-1]; en = s.find("</footer>", st) + len("</footer>")
        s = s[:st] + ftr + s[en:]
    s = re.sub(r'\s*<link rel="stylesheet" href="/assets/site-chrome\.css[^"]*">', "", s)
    s = re.sub(r'\s*<script src="/assets/site-chrome\.js[^"]*" defer></script>', "", s)
    s = s.replace("</head>", f"  {CSS_LINK}\n</head>", 1)
    i = s.rfind("</body>")
    s = s[:i] + f"  {JS_TAG}\n" + s[i:]
    if s != orig:
        open(path, "w", encoding="utf-8").write(s)
    return True

# ------------------------------------------------------------------ page shell
GTM_HEAD = """<script>
    (function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':
    new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],
    j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
    'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
    })(window,document,'script','dataLayer','GTM-KS8JBDTG');
  </script>"""
GTM_BODY = '<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-KS8JBDTG" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>'

def page(title, desc, path, body, schemas):
    url = SITE + path
    ld = "\n".join(f'  <script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in schemas)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}" />
  <meta name="robots" content="index,follow" />
  <link rel="canonical" href="{url}" />
  <meta name="theme-color" content="#061A38" />
  <meta property="og:site_name" content="Bora Media Network" />
  <meta property="og:type" content="website" />
  <meta property="og:url" content="{url}" />
  <meta property="og:title" content="{e(title)}" />
  <meta property="og:description" content="{e(desc)}" />
  <meta property="og:image" content="{SITE}/images/bora-logo.webp" />
  <meta property="og:locale" content="en_CA" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{e(title)}" />
  <meta name="twitter:description" content="{e(desc)}" />
  <link rel="icon" href="/images/favicon.webp" sizes="32x32">
  <link rel="apple-touch-icon" href="/images/bora-logo.webp">
  <link rel="preconnect" href="https://www.googletagmanager.com" crossorigin>
  {GTM_HEAD}
  <link rel="stylesheet" href="/assets/services.css?v={CHROME_VER}">
{ld}
</head>
<body>
  {GTM_BODY}
  <a class="skip" href="#main">Skip to main content</a>
  <header></header>
  <main id="main">
{body}
  </main>
  <footer></footer>
  <script>
    document.querySelectorAll('.svc-reveal').forEach(function(el){{el.classList.add('svc-ready')}});
    if('IntersectionObserver' in window){{var io=new IntersectionObserver(function(es){{es.forEach(function(x){{if(x.isIntersecting){{x.target.classList.add('svc-in');io.unobserve(x.target)}}}})}},{{threshold:.08}});document.querySelectorAll('.svc-reveal').forEach(function(el){{io.observe(el)}});}}else{{document.querySelectorAll('.svc-reveal').forEach(function(el){{el.classList.add('svc-in')}})}}
  </script>
</body>
</html>
'''

ORG = {"@type": "Organization", "name": "Bora Media Network", "url": SITE + "/", "logo": SITE + "/images/bora-logo.webp"}

def crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items)]}

def card(s):
    return (f'<a class="svc-card svc-reveal" href="/services/{s["slug"]}" data-cat="{s["cat"]}" data-name="{e(s["name"])}">'
            f'<span class="svc-ic">{icon(s["icon"])}</span>'
            f'<span class="svc-tag">{e(CAT[s["cat"]][0])}</span>'
            f'<h3>{e(s["name"])}</h3><p>{e(s["short"])}</p>'
            f'<span class="svc-more">Service details {icon("arrow", 16)}</span></a>')

# ------------------------------------------------------------------ /services hub
def build_hub():
    chips = '<button class="svc-chip is-on" data-filter="all" type="button">All services <span>21</span></button>' + "".join(
        f'<button class="svc-chip" data-filter="{k}" type="button">{e(l)} <span>{len(services_in(k))}</span></button>' for k, l, _ in CATEGORIES)
    groups = ""
    for k, label, hub in CATEGORIES:
        more = f'<a class="svc-group-link" href="{hub}">Category overview {icon("arrow", 16)}</a>' if hub else ""
        groups += (f'<section class="svc-group" id="{k}" data-group="{k}"><div class="svc-group-head"><h2>{e(label)}</h2>{more}</div>'
                   f'<div class="svc-grid">{"".join(card(s) for s in services_in(k))}</div></section>')
    body = f'''    <section class="svc-hero svc-hero-hub">
      <div class="svc-wrap">
        <nav class="svc-crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><span aria-current="page">Services</span></nav>
        <p class="svc-eyebrow">Our services</p>
        <h1>Choose the marketing solutions your business needs most</h1>
        <p class="svc-lede">From high-performing websites and paid media to AI, automation and creative, every Bora Media service is built around one goal: measurable growth you can see in your numbers.</p>
        <div class="svc-cta-row"><a class="svc-btn" href="/contact">Book a Free Consultation</a><a class="svc-btn svc-btn-ghost" href="/case-studies">See Our Results</a></div>
      </div>
    </section>
    <section class="svc-section">
      <div class="svc-wrap">
        <div class="svc-toolbar">
          <div class="svc-chips" role="toolbar" aria-label="Filter services by category">{chips}</div>
          <label class="svc-sort">Sort <select id="svcSort"><option value="popular">Most popular</option><option value="az">A to Z</option></select></label>
        </div>
        <div id="svcGroups">{groups}</div>
        <div id="svcFlat" class="svc-grid" hidden></div>
      </div>
    </section>
    <section class="svc-section svc-muted">
      <div class="svc-wrap svc-two">
        <div>
          <p class="svc-eyebrow">How we work</p>
          <h2>One partner, joined-up growth</h2>
          <p>Most agencies sell services in silos. We connect them. Your ads, website, tracking, automation and creative share the same data and the same targets, so every part of your marketing pushes in the same direction.</p>
          <p>Start with one service or combine several. Either way, you get senior attention, transparent reporting and no long-term lock-in.</p>
        </div>
        <ul class="svc-points">
          <li>{icon("check", 20)}<span><strong>Tracking first.</strong> We measure leads and revenue, not vanity metrics.</span></li>
          <li>{icon("check", 20)}<span><strong>Plain-language reporting.</strong> Clear dashboards and monthly insights.</span></li>
          <li>{icon("check", 20)}<span><strong>Senior expertise.</strong> More than 15 years of hands-on paid media and digital experience.</span></li>
          <li>{icon("check", 20)}<span><strong>No lock-in.</strong> We earn your business month by month.</span></li>
        </ul>
      </div>
    </section>
    <section class="svc-band">
      <div class="svc-wrap">
        <h2>Not sure where to start?</h2>
        <p>Tell us about your goals and we will recommend the services that will move the needle first.</p>
        <a class="svc-btn svc-btn-light" href="/contact">Book a Free Consultation</a>
      </div>
    </section>
    <script>
    (function(){{
      var chips=[].slice.call(document.querySelectorAll('.svc-chip')),sort=document.getElementById('svcSort'),
          groups=document.getElementById('svcGroups'),flat=document.getElementById('svcFlat'),
          cards=[].slice.call(groups.querySelectorAll('.svc-card')),filter='all';
      function render(){{
        if(sort.value==='az'){{
          groups.hidden=true;flat.hidden=false;
          var list=cards.filter(function(c){{return filter==='all'||c.dataset.cat===filter}}).map(function(c){{return c.cloneNode(true)}})
            .sort(function(a,b){{return a.dataset.name.localeCompare(b.dataset.name)}});
          flat.innerHTML='';list.forEach(function(c){{c.classList.add('svc-in');flat.appendChild(c)}});
        }}else{{
          groups.hidden=false;flat.hidden=true;
          [].forEach.call(groups.querySelectorAll('.svc-group'),function(g){{g.hidden=!(filter==='all'||g.dataset.group===filter)}});
        }}
      }}
      chips.forEach(function(b){{b.addEventListener('click',function(){{
        chips.forEach(function(x){{x.classList.toggle('is-on',x===b);x.setAttribute('aria-pressed',x===b)}});
        filter=b.dataset.filter;render();
      }})}});
      sort.addEventListener('change',render);
      var h=location.hash.slice(1);var c=chips.filter(function(x){{return x.dataset.filter===h}})[0];if(c)c.click();
    }})();
    </script>'''
    schemas = [
        {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Digital Marketing Services | Bora Media Network",
         "url": SITE + "/services", "publisher": ORG,
         "mainEntity": {"@type": "ItemList", "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "name": s["name"], "url": f"{SITE}/services/{s['slug']}"} for i, s in enumerate(SERVICES)]}},
        crumbs([("Home", "/"), ("Services", "/services")]),
    ]
    return page("Digital Marketing Services | Bora Media Network",
                "Explore 21 Bora Media services across websites, Google, Meta and LinkedIn ads, SEO, analytics, AI agents, automation, CRM, branding and creative.",
                "/services", body, schemas)

# ------------------------------------------------------------------ service detail
def build_service(s):
    global CHECK18
    CHECK18 = icon("check", 18)
    cat_label, cat_hub = CAT[s["cat"]]
    crumb_cat = cat_hub or f"/services#{s['cat']}"
    phases = "".join(
        f'<article class="svc-phase svc-reveal"><span class="svc-phase-n">Phase {i+1}</span><h3>{e(t)}</h3><p>{e(d)}</p>'
        f'<ul>{"".join(f"<li>{CHECK18}<span>{e(b)}</span></li>" for b in bl)}</ul></article>'
        for i, (t, d, bl) in enumerate(s["phases"]))
    steps = "".join(f'<li class="svc-step svc-reveal"><span class="svc-step-n">{i+1:02d}</span><h3>{e(t)}</h3><p>{e(d)}</p></li>' for i, (t, d) in enumerate(s["steps"]))
    cases = "".join(
        f'<a class="svc-case svc-reveal" href="/case-study/{c}"><span class="svc-tag">Case study</span><h3>{e(CASES[c][0])}</h3><p>{e(CASES[c][1])}</p>'
        f'<span class="svc-more">Read the case study {icon("arrow", 16)}</span></a>' for c in s["cases"])
    faqs = "".join(f'<details class="svc-faq svc-reveal"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in s["faqs"])
    related = "".join(card(BY_SLUG[r]) for r in s["related"])
    glance = "".join(f'<li>{icon("check", 18)}<span>{e(t)}</span></li>' for t, _, _ in s["phases"])
    ct, cd = s["callout"]; cta_h, cta_p = s["cta"]
    body = f'''    <section class="svc-hero">
      <div class="svc-wrap">
        <nav class="svc-crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><a href="/services">Services</a><span>/</span><a href="{crumb_cat}">{e(cat_label)}</a><span>/</span><span aria-current="page">{e(s["name"])}</span></nav>
        <div class="svc-hero-grid">
          <div>
            <p class="svc-eyebrow">{e(cat_label)}</p>
            <h1>{e(s["name"])}</h1>
            <p class="svc-lede">{e(s["lede"])}</p>
            <div class="svc-cta-row"><a class="svc-btn" href="/contact">Book a Free Consultation</a><a class="svc-btn svc-btn-ghost" href="/services">View All Services</a></div>
          </div>
          <div class="svc-hero-ic" aria-hidden="true">{icon(s["icon"], 96)}</div>
        </div>
      </div>
    </section>

    <section class="svc-section">
      <div class="svc-wrap svc-two">
        <div class="svc-reveal">
          <p class="svc-eyebrow">Overview</p>
          <h2>{e(s["ov_h"])}</h2>
          {"".join(f"<p>{e(p)}</p>" for p in s["ov"])}
        </div>
        <aside class="svc-glance svc-reveal">
          <span class="svc-ic">{icon(s["icon"])}</span>
          <h3>What is included</h3>
          <ul>{glance}</ul>
          <a class="svc-btn" href="/contact">Get a Free Quote</a>
        </aside>
      </div>
    </section>

    <section class="svc-section svc-muted">
      <div class="svc-wrap">
        <div class="svc-head svc-reveal">
          <p class="svc-eyebrow">Our approach</p>
          <h2>How we deliver {e(s["name"])}</h2>
          <p>A proven four-phase method that moves from insight to measurable results, with clear milestones at every stage.</p>
        </div>
        <div class="svc-phases">{phases}</div>
        <div class="svc-callout svc-reveal"><span class="svc-ic">{icon("trend")}</span><div><h4>{e(ct)}</h4><p>{e(cd)}</p></div></div>
      </div>
    </section>

    <section class="svc-section">
      <div class="svc-wrap">
        <div class="svc-head svc-reveal">
          <p class="svc-eyebrow">How it works</p>
          <h2>From first call to ongoing results</h2>
          <p>Here is exactly what to expect when you work with us.</p>
        </div>
        <ol class="svc-steps">{steps}</ol>
        <div class="svc-cta-row svc-center"><a class="svc-btn" href="/contact">Book a Consultation</a><a class="svc-btn svc-btn-outline" href="/about">Discover Our Approach</a></div>
      </div>
    </section>

    <section class="svc-section svc-muted">
      <div class="svc-wrap">
        <div class="svc-head svc-reveal">
          <p class="svc-eyebrow">Our work</p>
          <h2>Results from related projects</h2>
          <p>Real outcomes for real clients. See how this kind of work plays out in practice.</p>
        </div>
        <div class="svc-grid svc-grid-cases">{cases}</div>
      </div>
    </section>

    <section class="svc-band">
      <div class="svc-wrap">
        <h2>{e(cta_h)}</h2>
        <p>{e(cta_p)}</p>
        <a class="svc-btn svc-btn-light" href="/contact">Book a Free Consultation</a>
      </div>
    </section>

    <section class="svc-section">
      <div class="svc-wrap svc-narrow">
        <div class="svc-head svc-reveal">
          <p class="svc-eyebrow">FAQs</p>
          <h2>{e(s["name"])} questions, answered</h2>
        </div>
        <div class="svc-faqs">{faqs}</div>
      </div>
    </section>

    <section class="svc-section svc-muted">
      <div class="svc-wrap">
        <div class="svc-head svc-reveal">
          <p class="svc-eyebrow">Related services</p>
          <h2>Services that pair well with {e(s["name"])}</h2>
        </div>
        <div class="svc-grid">{related}</div>
        <div class="svc-cta-row svc-center"><a class="svc-btn svc-btn-outline" href="/services">Browse all 21 services</a></div>
      </div>
    </section>'''
    url = f"{SITE}/services/{s['slug']}"
    schemas = [
        {"@context": "https://schema.org", "@type": "Service", "name": s["name"], "serviceType": s["name"], "description": s["meta"],
         "url": url, "provider": ORG, "areaServed": [{"@type": "Country", "name": "Canada"}, {"@type": "Country", "name": "United States"}],
         "category": cat_label},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in s["faqs"]]},
        crumbs([("Home", "/"), ("Services", "/services"), (cat_label, crumb_cat.split("#")[0]), (s["name"], f"/services/{s['slug']}")]),
    ]
    return page(f"{s['name']} Services | Bora Media Network", s["meta"], f"/services/{s['slug']}", body, schemas)

# ------------------------------------------------------------------ category page block
BLOCK_START, BLOCK_END = "<!-- bm:category-services:start -->", "<!-- bm:category-services:end -->"
CAT_PAGES = {"websites": "services/websites-landing-pages.html", "advertising": "services/digital-advertising.html",
             "automation": "services/marketing-automation.html", "creative": "services/branding-design.html"}

def inject_category_block(cat, path):
    s = open(path, encoding="utf-8").read()
    label = CAT[cat][0]
    cards = "".join(card(x) for x in services_in(cat))
    block = (f'{BLOCK_START}\n<section class="svc-section svc-muted svc-embed" id="services-in-category"><div class="svc-wrap">'
             f'<div class="svc-head"><p class="svc-eyebrow">{e(label)} services</p><h2>Explore our {e(label.lower())} services</h2>'
             f'<p>Dive into the details of each service, including our process, timelines and FAQs.</p></div>'
             f'<div class="svc-grid">{cards}</div>'
             f'<div class="svc-cta-row svc-center"><a class="svc-btn svc-btn-outline" href="/services">View all 21 services</a></div></div></section>\n{BLOCK_END}')
    if BLOCK_START in s:
        s = re.sub(re.escape(BLOCK_START) + ".*?" + re.escape(BLOCK_END), lambda m: block, s, flags=re.S)
    else:
        i = s.find('<footer id="bm-footer"')
        s = s[:i] + block + "\n  " + s[i:]
    css = f'<link rel="stylesheet" href="/assets/services.css?v={CHROME_VER}">'
    if "/assets/services.css" not in s:
        s = s.replace("</head>", f"  {css}\n</head>", 1)
    open(path, "w", encoding="utf-8").write(s)

# ------------------------------------------------------------------ sitemap
def update_sitemap(paths):
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    today = datetime.date.today().isoformat()
    add = ""
    for path in paths:
        loc = SITE + path
        if f"<loc>{loc}</loc>" in s: continue
        add += f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{today}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>{'0.9' if path == '/services' else '0.8'}</priority>\n  </url>\n"
    if add:
        s = s.replace("</urlset>", add + "</urlset>")
        open(p, "w", encoding="utf-8").write(s)

# ------------------------------------------------------------------ main
def site_pages():
    out = []
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in (".git", "tools", "partials", "assets", "images")]
        for f in fn:
            rel = os.path.relpath(os.path.join(dp, f), ROOT)
            if rel in EXCLUDE: continue
            if f.endswith(".html") or rel == "career-social-media-manager":
                out.append(rel)
    return sorted(out)

def main():
    hdr, ftr = header_html(), footer_html()
    os.makedirs(os.path.join(ROOT, "partials"), exist_ok=True)
    open(os.path.join(ROOT, "partials/header.html"), "w").write(hdr + "\n")
    open(os.path.join(ROOT, "partials/footer.html"), "w").write(ftr + "\n")

    open(os.path.join(ROOT, "services.html"), "w", encoding="utf-8").write(build_hub())
    for s in SERVICES:
        open(os.path.join(ROOT, "services", s["slug"] + ".html"), "w", encoding="utf-8").write(build_service(s))

    done, skipped = 0, []
    for rel in site_pages():
        if apply_chrome(os.path.join(ROOT, rel), hdr, ftr): done += 1
        else: skipped.append(rel)
    for cat, path in CAT_PAGES.items():
        inject_category_block(cat, os.path.join(ROOT, path))
    update_sitemap(["/services"] + [f"/services/{s['slug']}" for s in SERVICES])
    print(f"chrome applied to {done} pages; skipped (no header): {skipped}")

if __name__ == "__main__":
    main()
