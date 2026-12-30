#!/usr/bin/env python3
"""Build the three language pages from src/master.html.

    python3 scripts/build.py

master.html holds the EN, ES and EL blocks in one file. This script writes
  index.html      (English, https://jkadeveloper.com/)
  es/index.html   (Spanish,  https://jkadeveloper.com/es/)
  el/index.html   (Greek,    https://jkadeveloper.com/el/)
plus sitemap.xml. robots.txt and llms.txt are edited by hand.
Edit src/master.html (never the generated pages), then run this and commit all.
"""
import json, os, re, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://jkadeveloper.com"
TODAY = datetime.date.today().isoformat()

PAGES = {
    "en": dict(path="/", out="index.html", locale="en_US",
        title="Jorge Karmis · Mobile app developer in Athens",
        desc="Freelance developer in Athens: Android and iOS apps with Flutter and React Native, plus the backends, data tools and automation behind them.",
        job="Freelance mobile app and backend developer",
        ogalt="Jorge Karmis, freelance mobile app developer in Athens"),
    "es": dict(path="/es/", out="es/index.html", locale="es_ES",
        title="Jorge Karmis · Desarrollador de apps móviles en Atenas",
        desc="Desarrollador freelance en Atenas: apps Android e iOS con Flutter y React Native, y los backends, herramientas de datos y automatización que las acompañan.",
        job="Desarrollador freelance de apps móviles y backend",
        ogalt="Jorge Karmis, desarrollador freelance de apps móviles en Atenas"),
    "el": dict(path="/el/", out="el/index.html", locale="el_GR",
        title="Jorge Karmis · Developer mobile εφαρμογών στην Αθήνα",
        desc="Freelance developer στην Αθήνα: εφαρμογές Android και iOS με Flutter και React Native, μαζί με τα backends, τα εργαλεία δεδομένων και την αυτοματοποίηση.",
        job="Freelance developer εφαρμογών mobile και backend",
        ogalt="Jorge Karmis, freelance developer mobile εφαρμογών στην Αθήνα"),
}
LINKEDIN = "https://www.linkedin.com/in/georgios-nikolaos-karmis-a455b422/"
UPWORK = "https://www.upwork.com/freelancers/~0101aa20fcf1b1630d"
PLAY_CYCLES = "https://play.google.com/store/apps/details?id=app.cycles.tracker"
PLAY_PROTOCOLFLOW = "https://play.google.com/store/apps/details?id=app.protocolflow.calc"
PLAY_COMPPOSE = "https://play.google.com/store/apps/details?id=com.comppose.app"


def blocks(html):
    out = {}
    for m in re.finditer(r'<div data-lang-block="(\w+)" lang="\w+"[^>]*>', html):
        depth, i = 1, m.end()
        for t in re.finditer(r'<div\b|</div>', html[i:]):
            depth += 1 if t.group(0) != '</div>' else -1
            if depth == 0:
                out[m.group(1)] = html[m.start(): i + t.end()]
                break
    return out


def jsonld(lang, p):
    person = SITE + "/#person"
    graph = [
        {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "Jorge Karmis",
         "inLanguage": ["en", "es", "el"], "publisher": {"@id": person}},
        {"@type": "WebPage", "@id": SITE + p["path"] + "#webpage", "url": SITE + p["path"], "name": p["title"],
         "description": p["desc"], "inLanguage": lang, "isPartOf": {"@id": SITE + "/#website"},
         "about": {"@id": person}, "primaryImageOfPage": {"@type": "ImageObject", "url": SITE + "/og-image.png", "width": 1200, "height": 630}},
        {"@type": "Person", "@id": person, "name": "Jorge Karmis", "alternateName": "Georgios Nikolaos Karmis",
         "jobTitle": p["job"], "url": SITE + "/",
         "address": {"@type": "PostalAddress", "addressLocality": "Athens", "addressCountry": "GR"},
         "knowsLanguage": ["en", "es", "el"],
         "knowsAbout": ["Mobile app development", "Flutter", "React Native", "Android", "iOS", "Python", "Backend development",
                        "REST APIs", "SQL", "Report automation", "Reporting and dashboards", "Dashboards and monitoring", "Data reconciliation", "Web scraping", "Algorithmic trading research"],
         "sameAs": [LINKEDIN, UPWORK]},
        {"@type": "ProfessionalService", "@id": SITE + "/#service", "name": "Jorge Karmis, freelance software development",
         "url": SITE + "/", "image": SITE + "/og-image.png", "description": p["desc"],
         "provider": {"@id": person}, "founder": {"@id": person},
         "address": {"@type": "PostalAddress", "addressLocality": "Athens", "addressCountry": "GR"},
         "areaServed": "Worldwide", "priceRange": "$35-150 per hour", "availableLanguage": ["English", "Spanish", "Greek"],
         "knowsAbout": ["Mobile apps for Android and iOS", "Backends, databases and websites", "Report automation",
                        "Data matching and checks", "Trading research", "Scraping and lead tools"],
         "sameAs": [LINKEDIN, UPWORK]},
        {"@type": "SoftwareApplication", "@id": SITE + "/#cycles", "name": "Cycles", "applicationCategory": "HealthApplication",
         "operatingSystem": "Android", "url": PLAY_CYCLES, "author": {"@id": person}},
        {"@type": "SoftwareApplication", "@id": SITE + "/#protocolflow", "name": "Protocol Flow", "applicationCategory": "HealthApplication",
         "operatingSystem": "Android", "url": PLAY_PROTOCOLFLOW, "author": {"@id": person}},
        {"@type": "SoftwareApplication", "@id": SITE + "/#comppose", "name": "Comp-pose", "applicationCategory": "PhotographyApplication",
         "operatingSystem": "Android", "url": PLAY_COMPPOSE, "sameAs": SITE + "/comp-pose/", "author": {"@id": person}},
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))


def head(base, lang, p):
    h = base
    h = re.sub(r'<title>.*?</title>\n?', '', h, flags=re.S)
    h = re.sub(r'<meta name="description"[^>]*>\n?', '', h)
    h = re.sub(r'<meta property="og:[^>]*>', '', h)
    h = re.sub(r'<meta name="twitter:[^>]*>', '', h)
    h = re.sub(r'<link rel="canonical"[^>]*>', '', h)
    h = re.sub(r'<noscript><style>\[hidden\].*?</noscript>\n?', '', h, flags=re.S)
    h = re.sub(r'<html lang="\w+">', f'<html lang="{lang}">', h)
    url = SITE + p["path"]
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{q["path"]}">' for l, q in PAGES.items())
    alts += f'<link rel="alternate" hreflang="x-default" href="{SITE}/">'
    others = "".join(f'<meta property="og:locale:alternate" content="{q["locale"]}">' for l, q in PAGES.items() if l != lang)
    seo = (
        f'<title>{p["title"]}</title>\n'
        f'<meta name="description" content="{p["desc"]}">\n'
        f'<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">\n'
        f'<meta name="author" content="Jorge Karmis">\n'
        f'<link rel="canonical" href="{url}">\n{alts}\n'
        f'<link rel="alternate" type="text/plain" href="/llms.txt" title="LLMs.txt">\n'
        f'<meta property="og:type" content="website"><meta property="og:site_name" content="Jorge Karmis">'
        f'<meta property="og:title" content="{p["title"]}"><meta property="og:description" content="{p["desc"]}">'
        f'<meta property="og:url" content="{url}"><meta property="og:locale" content="{p["locale"]}">{others}'
        f'<meta property="og:image" content="{SITE}/og-image.png"><meta property="og:image:width" content="1200">'
        f'<meta property="og:image:height" content="630"><meta property="og:image:alt" content="{p["ogalt"]}">\n'
        f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{p["title"]}">'
        f'<meta name="twitter:description" content="{p["desc"]}"><meta name="twitter:image" content="{SITE}/og-image.png">'
        f'<meta name="twitter:image:alt" content="{p["ogalt"]}">\n'
        f'<script type="application/ld+json">{jsonld(lang, p)}</script>\n'
    )
    return h.replace('<meta name="theme-color"', seo + '<meta name="theme-color"', 1)


SCRIPT = """<script>
(function(){
var URLS={"en":"/","es":"/es/","el":"/el/"};
var PAGE=document.documentElement.lang, KEY='portfolio-lang';
function save(c){try{localStorage.setItem(KEY,c)}catch(e){}}
function get(){try{return localStorage.getItem(KEY)}catch(e){return null}}
document.querySelectorAll('.lang').forEach(function(b){b.setAttribute('aria-pressed',b.getAttribute('data-set')===PAGE?'true':'false')});
document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.lang');if(!b)return;var c=b.getAttribute('data-set');save(c);if(c!==PAGE&&URLS[c])location.assign(URLS[c])});
var s=get();if(PAGE==='en'&&s&&s!=='en'&&URLS[s]&&location.pathname==='/'&&!location.hash)location.replace(URLS[s]);
})();
</script>"""


def main():
    src = open(os.path.join(ROOT, "src/master.html"), encoding="utf-8").read()
    base = src[:src.index("</head>")]
    bl = blocks(src)
    assert set(bl) == set(PAGES), bl.keys()
    for lang, p in PAGES.items():
        b = bl[lang].replace(' hidden>', '>', 1) if lang != 'en' else bl[lang]
        b = re.sub(r'(<div data-lang-block="\w+" lang="\w+") hidden', r'\1', b, count=1)
        b = b.replace('"./img/', '"/img/').replace("'./img/", "'/img/")
        page = head(base, lang, p) + "</head>\n<body>\n" + b + "\n" + SCRIPT + "\n</body></html>\n"
        out = os.path.join(ROOT, p["out"])
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, "w", encoding="utf-8").write(page)
        print("wrote", p["out"], len(page))
    # sitemap
    def alt(): return "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{SITE}{q["path"]}"/>' for l, q in PAGES.items()) + f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE}/"/>'
    urls = "".join(f'<url><loc>{SITE}{q["path"]}</loc><lastmod>{TODAY}</lastmod><changefreq>monthly</changefreq><priority>{"1.0" if l=="en" else "0.9"}</priority>{alt()}</url>\n' for l, q in PAGES.items())
    urls += f'<url><loc>{SITE}/comp-pose/</loc><lastmod>{TODAY}</lastmod><priority>0.6</priority></url>\n'
    sm = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
          'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + urls + '</urlset>\n')
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write(sm)
    print("wrote sitemap.xml")


if __name__ == "__main__":
    main()
