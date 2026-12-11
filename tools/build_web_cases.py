#!/usr/bin/env python3
"""Generate the website design case study pages from tools/web_cases.py."""
import re, json, html, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from web_cases import WEB_CASES
e = lambda s: html.escape(s, quote=True)
SITE = "https://boramedianetwork.com"
LABELS = ["Performance", "Accessibility", "Best Practices", "SEO"]

def ring(v, label):
    col = "#19D0C9" if v >= 90 else "#FF8650" if v >= 50 else "#FF278E"
    return (f'<div class="ring"><svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="52" class="trk"/>'
            f'<circle cx="60" cy="60" r="52" class="val" style="stroke:{col};stroke-dasharray:{3.267*v:.1f} 400"/></svg>'
            f'<span class="rv">{v}</span><p>{label}</p></div>')

CSS = """    /* Website case study additions */
    .scores{display:grid;grid-template-columns:1fr 1fr;gap:22px;margin-top:22px}
    .scores .panel h3{text-align:center;margin-bottom:14px}
    .rings{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
    .ring{position:relative;text-align:center}
    .ring svg{width:92px;height:92px;transform:rotate(-90deg)}
    .ring .trk{fill:none;stroke:rgba(6,26,56,.08);stroke-width:10}
    .ring .val{fill:none;stroke-width:10;stroke-linecap:round}
    .ring .rv{position:absolute;left:0;right:0;top:30px;font-size:26px;font-weight:900}
    .ring p{font-size:13px;color:rgba(6,26,56,.75);margin-top:4px}
    .browser{border-radius:14px;overflow:hidden;border:1px solid rgba(6,26,56,.1);box-shadow:0 20px 50px rgba(6,26,56,.14);background:#fff}
    .browser .bar{display:flex;align-items:center;gap:7px;padding:10px 14px;background:#EEF2F7;border-bottom:1px solid rgba(6,26,56,.08)}
    .browser .bar i{width:11px;height:11px;border-radius:50%;background:#FF5F57;display:block}
    .browser .bar i:nth-child(2){background:#FEBC2E}.browser .bar i:nth-child(3){background:#28C840}
    .browser .bar span{margin-left:12px;font-size:13px;color:rgba(6,26,56,.6);background:#fff;border-radius:8px;padding:3px 12px}
    .browser img{display:block;width:100%;height:auto}
    .shots{display:grid;gap:26px;max-width:1040px;margin:22px auto 0}
    .feat{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-top:22px}
    .feat .panel h3{font-size:18px}
    .feat .panel p{color:rgba(6,26,56,.8);font-size:15.5px}
    .bullets li span{flex:1}
    @media (max-width:1024px){ .scores{grid-template-columns:1fr} .feat{grid-template-columns:repeat(2,1fr)} }
    @media (max-width:620px){ .feat{grid-template-columns:1fr} .rings{grid-template-columns:repeat(2,1fr)} }
  </style>"""

DOT = '<svg viewBox="0 0 24 24"><path d="M5 12l5 5L20 7" stroke="currentColor" stroke-width="2" fill="none"/></svg>'

def main_html(c):
    m, d = c["psi"]["mobile"], c["psi"]["desktop"]
    brief = "".join(f"<li>{DOT}<span>{e(x)}</span></li>" for x in c["brief"])
    appr = "".join(f"<li>{DOT}<span>{e(x)}</span></li>" for x in c["approach"])
    feats = "".join(f'<article class="panel"><h3>{e(t)}</h3><p>{e(x)}</p></article>' for t, x in c["features"])
    shots = "".join(f'<figure class="browser"><div class="bar"><i></i><i></i><i></i><span>{e(c["domain"])}</span></div>'
                    f'<img src="/images/web-{s}.webp" alt="{e(c["client"])} website screenshot {i+1}" loading="{"eager" if i==0 else "lazy"}"></figure>'
                    for i, s in enumerate(c["shots"]))
    extra = (f'<a class="btn alt" href="/case-study/{c["extra_case"]}">See their ad results</a>' if c.get("extra_case") else "")
    return f'''  <!-- HERO -->
  <section class="hero">
    <div class="blob" aria-hidden="true"></div>
    <div class="blob2" aria-hidden="true"></div>
    <div class="container">
      <h1>{e(c["h1"])} | {e(c["client"])}</h1>
      <p class="lead">{e(c["lead"])}</p>
      <div class="meta">
        <span class="tag">Industry: {e(c["industry"])}</span>
        <span class="tag">Region: {e(c["region"])}</span>
        <span class="tag">Service: Website Design &amp; Development</span>
        <span class="tag">Live site: {e(c["domain"])}</span>
      </div>
      <div class="cta-row">
        <a class="btn" href="{c["url"]}" target="_blank" rel="noopener">Visit the live site</a>
        <a class="btn alt" href="/services/web-design-development">Our web design service</a>
      </div>
    </div>
  </section>

  <!-- SCORES -->
  <section class="section">
    <div class="container">
      <p class="eyebrow">Built to perform</p>
      <h2 class="title">Google PageSpeed Insights scores</h2>
      <p class="center-note">Measured with Google PageSpeed Insights on December 10, 2026. Scores out of 100.</p>
      <div class="scores">
        <article class="panel"><h3>Mobile</h3><div class="rings">{"".join(ring(v,l) for v,l in zip(m,LABELS))}</div></article>
        <article class="panel"><h3>Desktop</h3><div class="rings">{"".join(ring(v,l) for v,l in zip(d,LABELS))}</div></article>
      </div>
    </div>
  </section>

  <!-- BRIEF & APPROACH -->
  <section class="section muted">
    <div class="container grid">
      <article class="panel"><h3>The brief</h3><ul class="bullets">{brief}</ul></article>
      <aside class="panel"><h3>Our approach</h3><ul class="bullets">{appr}</ul></aside>
    </div>
  </section>

  <!-- FEATURES -->
  <section class="section">
    <div class="container">
      <p class="eyebrow">What we built</p>
      <h2 class="title">Key features of the site</h2>
      <div class="feat">{feats}</div>
    </div>
  </section>

  <!-- SCREENSHOTS -->
  <section class="section muted">
    <div class="container">
      <p class="eyebrow">The result</p>
      <h2 class="title">A look at the live site</h2>
      <div class="shots">{shots}</div>
      <div class="cta-row" style="margin-top:22px"><a class="btn" href="{c["url"]}" target="_blank" rel="noopener">Visit {e(c["domain"])}</a>{extra}</div>
    </div>
  </section>

  <!-- Final CTA -->
  <section class="final">
    <div class="container">
      <h2>Want a website that works this hard?</h2>
      <p>We design and build fast, search-ready websites that explain your offer clearly and turn the right visitors into leads.</p>
      <a class="btn" href="/contact">Schedule Your Free Consultation</a>
    </div>
  </section>

'''

def build():
    src = open(os.path.join(ROOT, "case-study/alberta-furniture-retailer.html"), encoding="utf-8").read()
    head0 = src[:src.index("  <!-- HERO -->")]
    footer = src[src.index("<!-- Footer -->"):src.index("  <!-- JSON-LD -->")]
    head0 = head0[:head0.index("    /* Furniture case study additions */")] + CSS + head0[head0.index("  </style>") + len("  </style>"):]
    for c in WEB_CASES:
        url = f"{SITE}/case-study/{c['slug']}"; img = f"{SITE}/images/web-{c['shots'][0]}.webp"
        title = f"Website Case Study: {c['client']}" + (" | Bora Media Network" if len(c['client']) <= 21 else "")
        desc = f"How Bora Media Network designed and built {c['domain']} for {c['client']}. See the PageSpeed scores, key features and live site."
        h = re.sub(r"<title>.*?</title>", f"<title>{e(title)}</title>", head0)
        for pat, val in [(r'(<meta name="description" content=")[^"]*', desc), (r'(<link rel="canonical" href=")[^"]*', url),
                         (r'((?:og|twitter):title" content=")[^"]*', f"Website Case Study: {c['client']}"),
                         (r'((?:og|twitter):description" content=")[^"]*', c["h1"] + "."),
                         (r'(og:url" content=")[^"]*', url), (r'((?:og|twitter):image" content=")[^"]*', img)]:
            h = re.sub(pat, lambda mm, v=val: mm.group(1) + e(v), h)
        schema = {"@context": "https://schema.org", "@type": "Article", "headline": f"{c['h1']} | {c['client']}", "description": desc,
                  "about": {"@type": "Organization", "name": c["client"], "url": c["url"]},
                  "author": {"@type": "Organization", "name": "Bora Media Network"},
                  "publisher": {"@type": "Organization", "name": "Bora Media Network", "logo": {"@type": "ImageObject", "url": f"{SITE}/images/bora-logo.webp"}},
                  "image": img, "datePublished": "2026-12-10", "url": url}
        bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Case Studies", "item": f"{SITE}/case-studies"},
            {"@type": "ListItem", "position": 3, "name": f"{c['client']} website", "item": url}]}
        tail = (f'  <!-- JSON-LD -->\n  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>\n'
                f'  <script type="application/ld+json">{json.dumps(bc)}</script>\n'
                '  <script src="/assets/site-chrome.js?v=20261209" defer></script>\n</body>\n</html>\n')
        open(os.path.join(ROOT, "case-study", c["slug"] + ".html"), "w", encoding="utf-8").write(h + main_html(c) + footer + tail)
        print("built", c["slug"])

if __name__ == "__main__":
    build()
