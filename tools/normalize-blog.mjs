import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(import.meta.dirname, '..');
const blogDir = path.join(root, 'blog');

const postImages = {
  '5-common-google-ads-mistakes-that-are-burning-your-budget.html': ['/images/ad.webp', 'Google Ads budget analysis displayed on a marketing dashboard'],
  'building-trust-where-to-place-social-proof-on-your-landing-page.html': ['/images/leads.webp', 'Landing page lead journey supported by customer trust signals'],
  'finding-the-right-digital-marketing-agency-in-calgary-for-your-business-growth.html': ['/images/hero-human.webp', 'Calgary business team planning a measurable digital marketing strategy'],
  'google-ads-vs-meta-ads-which-platform-is-right-for-your-industry.html': ['/images/ad.webp', 'Paid advertising campaign comparison across Google Ads and Meta Ads'],
  'how-to-calculate-a-realistic-roas-target-for-your-business.html': ['/images/roi.webp', 'Return on ad spend calculation and revenue performance metrics'],
  'how-to-use-a-b-testing-to-double-your-conversion-rate.html': ['/images/layout.webp', 'Two landing page layouts compared in an A/B conversion test'],
  'is-your-website-a-brochure-or-a-salesman-how-to-tell-the-difference.html': ['/images/website.webp', 'Business website designed to turn visitor interest into qualified leads'],
  'local-service-ads-the-hidden-gem-for-home-service-businesses.html': ['/images/plumbing-devices-3.webp', 'Local home service advertising campaign shown across customer devices'],
  'mobile-first-design-why-your-desktop-site-doesnt-matter-as-much-as-you-think.html': ['/images/menu.webp', 'Mobile-first website navigation on a smartphone screen'],
  'pop-ups-are-they-driving-leads-or-driving-users-away.html': ['/images/ctas.webp', 'Website call-to-action patterns designed for lead generation'],
  'retargeting-strategies-that-re-engage-without-being-annoying.html': ['/images/facebook.webp', 'Social media retargeting campaign reconnecting with interested visitors'],
  'scaling-from-1k-to-10k-monthly-ad-spend-a-step-by-step-guide.html': ['/images/roi.webp', 'Marketing investment and return metrics used to guide ad spend scaling'],
  'the-essential-website-audit-checklist-for-2026.html': ['/images/website.webp', 'Website performance audit covering usability, conversion, and technical health'],
  'the-future-of-privacy-how-to-track-ad-performance-without-cookies.html': ['/images/gtm-serverside.webp', 'Privacy-conscious server-side marketing measurement architecture'],
  'the-psychology-of-color-in-web-design-how-to-influence-action.html': ['/images/palette.webp', 'Web design color palette arranged to support clarity and conversion'],
  'the-secret-to-writing-ad-copy-that-actually-converts.html': ['/images/ctas.webp', 'Conversion-focused advertising message and call-to-action examples'],
  'why-your-meta-ads-stopped-working-a-troubleshooting-guide.html': ['/images/facebook.webp', 'Meta advertising performance dashboard used for campaign troubleshooting'],
  'youtube-ads-for-beginners-why-video-is-the-new-search.html': ['/images/youtube.webp', 'YouTube video advertising campaign on a digital screen']
};

const cardImages = Object.fromEntries(
  Object.entries(postImages).map(([file, value]) => [file.replace(/\.html$/, ''), value])
);

function addStylesheet(html) {
  if (html.includes('/assets/blog-standard.css')) return html;
  return html.replace('</head>', '  <link rel="stylesheet" href="/assets/blog-standard.css">\n</head>');
}

function replaceRemoteImages(html, localSrc, alt) {
  html = html.replace(/https:\/\/boramedianetwork\.com\/blog\/wp-content\/uploads\/2026\/01\/[^"'\s,}]+/g, localSrc);
  html = html.replace(new RegExp(`${localSrc.replace(/[.*+?^${}()|[\\]\\]/g, '\\$&')}[^"'\\s,}]*`, 'g'), localSrc);
  html = html.replace(/\s+srcset="[^"]*"/g, '');
  html = html.replace(/\s+sizes="\(max-width:[^"]+"/g, '');
  html = html.replace(/<img([^>]*?)src="([^"]+)"([^>]*?)alt="[^"]*"([^>]*?)>/g, (match, before, src, after, tail) => {
    if (src !== localSrc) return match;
    return `<img${before}src="${src}"${after}alt="${alt}"${tail}>`;
  });
  html = html.replace(/<img([^>]*?)alt="[^"]*"([^>]*?)src="([^"]+)"([^>]*?)>/g, (match, before, after, src, tail) => {
    if (src !== localSrc) return match;
    return `<img${before}alt="${alt}"${after}src="${src}"${tail}>`;
  });
  return html;
}

for (const file of fs.readdirSync(blogDir).filter((name) => name.endsWith('.html'))) {
  const filePath = path.join(blogDir, file);
  let html = fs.readFileSync(filePath, 'utf8');
  html = addStylesheet(html);
  html = html.replaceAll('alt="Author avatar"', 'alt="Oluwatayo Alofun, founder of Bora Media Network"');
  if (postImages[file]) html = replaceRemoteImages(html, ...postImages[file]);
  fs.writeFileSync(filePath, html);
}

const indexPath = path.join(root, 'blog.html');
let index = fs.readFileSync(indexPath, 'utf8');
index = addStylesheet(index);
index = index.replace('.card{display:block;', '.card{display:block;');
if (!index.includes('.card[hidden]{display:none}')) {
  index = index.replace('    .card::after{', '    .card[hidden]{display:none}\n    .card::after{');
}
index = index.replace('    const cards = document.querySelectorAll(\'.card\');', '    const cards = document.querySelectorAll(\'#grid .card\');');
if (!index.includes('const terms = q.split')) {
  index = index.replace("      const q = (search.value || '').toLowerCase().trim();", "      const q = (search.value || '').toLowerCase().trim();\n      const terms = q.split(/\\s+/).filter(Boolean);");
}
index = index.replace("        const text = (card.textContent || '').toLowerCase();\n        const matchesSearch = !q || text.includes(q);", "        const text = `${card.textContent || ''} ${card.dataset.search || ''}`.toLowerCase();\n        const matchesSearch = terms.length === 0 || terms.every(term => text.includes(term));");
if (!index.includes("search.addEventListener('input', applyFilters);\n    applyFilters();")) {
  index = index.replace("    search.addEventListener('input', applyFilters);", "    search.addEventListener('input', applyFilters);\n    applyFilters();");
}

index = index.replace(/(<a class="card" href="\/blog\/([^"/]+)"[^>]*>[\s\S]*?<img class="thumb" src=")[^"]+(" alt=")[^"]+("[^>]*>)/g, (match, start, slug, middle, end) => {
  const image = cardImages[slug];
  return image ? `${start}${image[0]}${middle}${image[1]}${end}` : match;
});
fs.writeFileSync(indexPath, index);

console.log(`Normalized ${Object.keys(postImages).length} migrated posts and ${fs.readdirSync(blogDir).filter((name) => name.endsWith('.html')).length} article layouts.`);
