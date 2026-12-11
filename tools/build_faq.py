#!/usr/bin/env python3
"""Generate /faq (faq.html). Edit questions here, then run: python3 tools/build_faq.py && python3 tools/build_site.py"""
import os, sys, json, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import build_site as B
e = lambda s: html.escape(s, quote=True)

FAQ = [
("Pricing and contracts", [
 ("How much does it cost to work with Bora Media Network?",
  "Pricing depends on scope: which channels you need, your ad spend, and whether the work includes a website, creative or automation. Ongoing ad management is billed as a monthly fee, while audits, website builds, tracking setups and strategy work are quoted as fixed-price projects. You always receive a written proposal with the exact price before any work starts, and the first consultation is free."),
 ("How does your performance-based pricing work?",
  "We agree on clear KPIs based on your goals, such as qualified leads, cost per lead or return on ad spend. A portion of our fee is tied to meeting or exceeding those targets, so our incentives are aligned with yours."),
 ("Is ad spend included in your fee?",
  "No. Your ad budget is paid directly to Google, Meta or LinkedIn from your own ad accounts. Our fee covers the strategy, setup, management and reporting. This keeps spending transparent and means every dollar of media goes to the platforms."),
 ("Do you require long-term contracts?",
  "No. We recommend an initial three-month period so campaigns have time to gain traction and learn from real data, then we work month to month. We earn your business with results."),
 ("Can I hire you for a one-time project?",
  "Yes. Many clients start with a single project, such as a Google Ads or SEO audit, a conversion tracking setup, a new website or landing page, or a marketing strategy, and continue with ongoing management only if it makes sense."),
]),
("Getting started", [
 ("How quickly can you start?",
  "We can begin as soon as your proposal is approved and we have access to your accounts. The first step is always an audit of your ads, website and tracking. Tracking fixes and campaign improvements follow from that, and new websites typically take four to eight weeks from kickoff to launch."),
 ("What do you need from me to get started?",
  "Access to your ad accounts, Google Analytics, Google Tag Manager, website and CRM where relevant, plus a conversation about your goals, margins and ideal customers. We send a simple checklist after the kickoff call."),
 ("How long until I see results?",
  "Most clients see measurable improvements within 30 to 60 days. Larger gains usually appear after about 90 days, once campaigns have learned from real conversion data and we have tested and optimized."),
 ("What if I am starting from nothing?",
  "That is a great place to start. Several of our clients, including a St. Albert tree removal company and a Red Deer interior design studio, came to us with no ads, no tracking and no online lead flow. We built everything from scratch, starting with measurement."),
]),
("Working together", [
 ("Who will I work with?",
  "Founder Oluwatayo (Tayo) Alofun leads strategy on every engagement, from the first audit to ongoing optimization, so you work directly with a senior paid media specialist rather than being handed to a junior account manager."),
 ("How do you report on results?",
  "You get a live dashboard, a monthly report with analysis and next steps, and regular strategy calls. We report on the numbers that matter to your business, such as leads, sales, cost per acquisition and revenue, not just clicks and impressions."),
 ("Will I own my ad accounts and data?",
  "Always. Your ad accounts, analytics, tracking and data belong to you. We work inside your accounts with your permission, so nothing is lost if we ever stop working together."),
 ("Which platforms and tools do you work with?",
  "Google Ads (Search, Performance Max, Shopping and YouTube), Meta (Facebook and Instagram), LinkedIn Ads, Google Analytics 4, Google Tag Manager, Looker Studio, and CRMs and email tools such as HubSpot, Zoho, GoHighLevel and Klaviyo."),
]),
("Location and service area", [
 ("Where are you located?",
  "Our office is at 6915 Ranchview Dr NW #151, Calgary, AB T3G 1R8. We are open Monday to Friday, 9am to 5pm Mountain Time, and meet clients in person or by video call."),
 ("Which areas do you serve?",
  "We work with businesses in Calgary, Edmonton, St. Albert, Red Deer and across Alberta, as well as clients elsewhere in Canada and in the United States. Because our work is digital, we can support you wherever you are."),
 ("Which industries do you work with?",
  "We have delivered results for home services, hospitality, retail and eCommerce, construction, professional services, B2B, SaaS and agtech businesses. Our measurement-first approach works for most businesses that want leads or sales they can track."),
]),
]

def build():
    groups = ""
    allq = []
    for title, qs in FAQ:
        items = "".join(f'<details class="svc-faq svc-reveal"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in qs)
        allq += qs
        groups += f'<div class="faq-group"><h2>{e(title)}</h2><div class="svc-faqs">{items}</div></div>'
    body = f'''    <section class="svc-hero svc-hero-hub">
      <div class="svc-wrap">
        <nav class="svc-crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><span aria-current="page">FAQ</span></nav>
        <p class="svc-eyebrow">FAQ</p>
        <h1>Frequently asked questions</h1>
        <p class="svc-lede">Straight answers on pricing, contracts, getting started and where we work. Have a question we have not covered? Ask us on a free consultation call.</p>
        <div class="svc-cta-row"><a class="svc-btn" href="/contact">Book a Free Consultation</a><a class="svc-btn svc-btn-ghost" href="/services">View Our Services</a></div>
      </div>
    </section>
    <section class="svc-section">
      <div class="svc-wrap svc-narrow">{groups}</div>
    </section>
    <section class="svc-band">
      <div class="svc-wrap">
        <h2>Still have questions?</h2>
        <p>Call us at <a href="tel:+15879731859" style="color:#fff">+1 (587) 973-1859</a> or book a free consultation and we will answer them on the call.</p>
        <a class="svc-btn svc-btn-light" href="/contact">Book a Free Consultation</a>
      </div>
    </section>
    <style>.faq-group{{margin-bottom:46px}}.faq-group h2{{font-size:26px;margin:0 0 16px}}</style>'''
    schemas = [
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in allq]},
        B.crumbs([("Home", "/"), ("FAQ", "/faq")]),
    ]
    out = B.page("Agency FAQ: Pricing and Contracts | Bora Media Network",
                 "Answers about Bora Media Network pricing, contracts, how quickly we start, reporting, account ownership and the areas we serve across Alberta and Canada.",
                 "/faq", body, schemas)
    open(os.path.join(ROOT, "faq.html"), "w", encoding="utf-8").write(out)
    print("faq.html built with", len(allq), "questions")

if __name__ == "__main__":
    build()
