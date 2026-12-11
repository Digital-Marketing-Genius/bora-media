#!/usr/bin/env python3
"""Make every page self-canonicalise to its exact live URL on the bare domain, and remove www/old URLs."""
import re, os, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
SITE = "https://boramedianetwork.com"
SPECIAL = {"index.html": "/", "career-social-media-manager": "/careers"}

def clean_url(rel):
    if rel in SPECIAL: return SITE + SPECIAL[rel]
    p = rel[:-5] if rel.endswith(".html") else rel
    if p.endswith("/index"): p = p[:-6]
    return f"{SITE}/{p}"

pages = [p for p in glob.glob("**/*.html", recursive=True) if not p.startswith(("partials/", "tools/"))] + ["career-social-media-manager", "learning/spiritual-growth-bootcamp"]
# old URL -> new URL map, built from current canonicals
remap = {}
for rel in pages:
    s = open(rel, encoding="utf-8").read()
    m = re.search(r'<link rel="canonical" href="([^"]+)"', s)
    if m:
        old = m.group(1).replace("://www.", "://")
        new = clean_url(rel)
        if old != new and rel not in SPECIAL: remap[old] = new
# a few legacy URLs seen in schema and links
remap.update({f"{SITE}/resources/linkedin-remarketing-checklist": f"{SITE}/resource/Linkedin-remarketing-campaign-launch-checklist"})
changed = 0
for rel in pages:
    s = open(rel, encoding="utf-8").read(); o = s
    s = s.replace("https://www.boramedianetwork.com", SITE).replace("http://www.boramedianetwork.com", SITE).replace("//www.boramedianetwork.com", "//boramedianetwork.com")
    for old in sorted(remap, key=len, reverse=True):
        new = remap[old]
        # only replace whole URLs (followed by quote, slash+quote, or #)
        s = re.sub(re.escape(old) + r'/?(?=["#<\s])', new, s)
    url = clean_url(rel)
    if re.search(r'<link rel="canonical"', s):
        s = re.sub(r'<link rel="canonical" href="[^"]*"\s*/?>', f'<link rel="canonical" href="{url}" />', s, count=1)
    else:
        s = re.sub(r'(<meta name="viewport"[^>]*>)', r'\1\n  <link rel="canonical" href="' + url + '" />', s, count=1)
    s = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + url, s)
    if s != o:
        open(rel, "w", encoding="utf-8").write(s); changed += 1
for f in ["sitemap.xml", "llms.txt"] + glob.glob("assets/*.js") + glob.glob("*.js"):
    if os.path.exists(f):
        s = open(f, encoding="utf-8").read(); o = s
        s = s.replace("https://www.boramedianetwork.com", SITE)
        if s != o: open(f, "w", encoding="utf-8").write(s)
print("pages changed:", changed, "| remapped URLs:", len(remap))
