#!/usr/bin/env python3
"""Generate localized static landing pages, 13-language guide pages, robots.txt, and sitemap.xml."""

from __future__ import annotations

import argparse
import html
import json
import re
from datetime import date
from pathlib import Path

BASE_URL = "https://yvanf1.github.io"
GOOGLE_PLAY_URL = "https://play.google.com/store/apps/details?id=com.yvanf.lotoexpert"
MICROSOFT_STORE_URL = "https://apps.microsoft.com/detail/9N9H5VJGSHB5"
SUPPORT_EMAIL = "LotoExpert.contact@gmail.com"
THEME_COLOR = "#10142b"

# Order matches the <select id="language"> dropdown in index.html
LOCALES: list[tuple[str, str, str]] = [
    ("cs-CZ", "cs", "Čeština"),
    ("da-DK", "da", "Dansk"),
    ("de-DE", "de", "Deutsch"),
    ("en-GB", "en", "English"),
    ("es-ES", "es", "Español"),
    ("fr-FR", "fr", "Français"),
    ("hu-HU", "hu", "Magyar"),
    ("is-IS", "is", "Íslenska"),
    ("it-IT", "it", "Italiano"),
    ("no-NO", "no", "Norsk"),
    ("pl-PL", "pl", "Polski"),
    ("pt-PT", "pt", "Português"),
    ("sv-SE", "sv", "Svenska"),
]

ROOT_DIR = Path(__file__).resolve().parent.parent
GUIDES_DIR = ROOT_DIR / "content" / "guides"

ANDROID_W, ANDROID_H = 504, 974
WINDOWS_W, WINDOWS_H = 1280, 720


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def load_store_copy() -> dict[str, dict[str, str]]:
    text = (ROOT_DIR / "store-copy.js").read_text(encoding="utf-8")
    match = re.search(r"const\s+lotoExpertStoreCopy\s*=\s*(\{.*\})\s*;", text, re.DOTALL)
    if not match:
        raise RuntimeError("Could not parse lotoExpertStoreCopy from store-copy.js")
    return json.loads(match.group(1))


def load_interface_copy() -> tuple[list[str], dict[str, dict[str, str]]]:
    text = (ROOT_DIR / "site.js").read_text(encoding="utf-8")
    labels_match = re.search(r"const\s+labels\s*=\s*(\[[^\]]+\])\s*;", text, re.DOTALL)
    if not labels_match:
        raise RuntimeError("Could not parse labels from site.js")
    labels = json.loads(labels_match.group(1).replace("'", '"'))

    block_match = re.search(r"const\s+interfaceCopy\s*=\s*\{(.*?)\n\};", text, re.DOTALL)
    if not block_match:
        raise RuntimeError("Could not parse interfaceCopy from site.js")

    result: dict[str, dict[str, str]] = {}
    for line in block_match.group(1).splitlines():
        line = line.strip()
        if not line:
            continue
        m = re.match(r"'([^']+)':\s*\[(.*)\],?$", line)
        if not m:
            continue
        locale = m.group(1)
        items = re.findall(r"'((?:\\'|[^'])*)'", m.group(2))
        items = [i.replace("\\'", "'") for i in items]
        if len(items) != len(labels):
            raise RuntimeError(f"Label count mismatch for {locale}: {len(items)} != {len(labels)}")
        result[locale] = dict(zip(labels, items))
    return labels, result


def canonical_url(locale: str, lang2: str, subpath: str = "") -> str:
    prefix = f"{BASE_URL}/" if locale == "fr-FR" else f"{BASE_URL}/{lang2}/"
    return f"{prefix}{subpath}"


def render_description(raw: str) -> str:
    """Mirror makeDescription() in site.js to produce semantic HTML."""
    lines_out: list[str] = []
    blocks = re.split(r"\n{2,}", raw.replace("\r\n", "\n").strip())
    for block in blocks:
        lines = block.split("\n")
        in_list = False
        for line in lines:
            if line.startswith("• "):
                if not in_list:
                    lines_out.append("          <ul>")
                    in_list = True
                lines_out.append(f"            <li>{esc(line[2:])}</li>")
                continue
            if in_list:
                lines_out.append("          </ul>")
                in_list = False
            text = line.strip()
            is_heading = len(text) < 120 and text == text.upper() and text != text.lower()
            tag = "h3" if is_heading else "p"
            lines_out.append(f"          <{tag}>{esc(line)}</{tag}>")
        if in_list:
            lines_out.append("          </ul>")
    return "\n".join(lines_out)


def render_language_options(current_locale: str) -> str:
    return "\n".join(
        f'          <option value="{opt_locale}" lang="{opt_lang2}"'
        + (" selected" if opt_locale == current_locale else "")
        + f">{esc(opt_label)}</option>"
        for opt_locale, opt_lang2, opt_label in LOCALES
    )


def render_hreflang_links(subpath: str = "") -> str:
    lines = [
        f'  <link rel="alternate" hreflang="{alt_lang2}" href="{canonical_url(alt_locale, alt_lang2, subpath)}">'
        for alt_locale, alt_lang2, _ in LOCALES
    ]
    lines.append(f'  <link rel="alternate" hreflang="x-default" href="{BASE_URL}/{subpath}">')
    return "\n".join(lines)


def json_ld_tag(payload: dict) -> str:
    text = json.dumps(payload, ensure_ascii=False, indent=2).replace("</", "<\\/")
    return f'  <script type="application/ld+json">\n{text}\n  </script>'


def render_page(
    locale: str,
    lang2: str,
    listing: dict[str, str],
    ui: dict[str, str],
) -> str:
    is_root = locale == "fr-FR"
    root_prefix = "" if is_root else "../"
    page_url = canonical_url(locale, lang2)
    og_image_url = f"{BASE_URL}/assets/og-icon-v2.jpg"
    twitter_image_url = f"{BASE_URL}/assets/{lang2}/og.jpg"
    og_locale = locale.replace("-", "_")
    name = listing["name"]
    short = listing["short"]
    subtitle = re.sub(r"^LotoExpert:\s*", "", name, flags=re.IGNORECASE)

    html_attrs = f'lang="{locale}" data-root="{root_prefix}"'
    if not is_root:
        html_attrs += f' data-page-locale="{locale}"'

    json_ld = {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": name,
        "alternateName": "LotoExpert",
        "description": short,
        "url": page_url,
        "inLanguage": locale,
        "applicationCategory": "UtilitiesApplication",
        "operatingSystem": "Android, Windows",
        "image": og_image_url,
        "screenshot": [
            f"{BASE_URL}/assets/{lang2}/desktop.webp",
            f"{BASE_URL}/assets/{lang2}/home.webp",
        ],
        "offers": {
            "@type": "Offer",
            "price": "0",
            "priceCurrency": "EUR",
        },
        "downloadUrl": [GOOGLE_PLAY_URL, MICROSOFT_STORE_URL],
        "sameAs": [GOOGLE_PLAY_URL, MICROSOFT_STORE_URL],
        "publisher": {
            "@type": "Organization",
            "name": "LotoExpert",
            "url": f"{BASE_URL}/",
            "email": SUPPORT_EMAIL,
        },
    }

    legal_dir = "" if is_root else f"legal/{locale}/"
    privacy_href = f"{root_prefix}{legal_dir}privacy.html"
    terms_href = f"{root_prefix}{legal_dir}terms.html"
    guide_href = "guide/"
    description_html = render_description(listing["description"])

    return f"""<!DOCTYPE html>
<html {html_attrs}>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="google-site-verification" content="S85CvqOMIN91gapfFj6xu2JcIcislV1S8PxoaHjrVSQ">
  <meta name="msvalidate.01" content="8BE2A4577FFF56EA8298F30829A98363">
  <meta name="theme-color" content="{THEME_COLOR}">
  <meta name="description" content="{esc(short)}">
  <title>{esc(name)}</title>
  <link rel="canonical" href="{page_url}">
{render_hreflang_links()}
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="LotoExpert">
  <meta property="og:locale" content="{og_locale}">
  <meta property="og:url" content="{page_url}">
  <meta property="og:title" content="{esc(name)}">
  <meta property="og:description" content="{esc(short)}">
  <meta property="og:image" content="{og_image_url}">
  <meta property="og:image:type" content="image/jpeg">
  <meta property="og:image:width" content="800">
  <meta property="og:image:height" content="800">
  <meta property="og:image:alt" content="{esc(name)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(name)}">
  <meta name="twitter:description" content="{esc(short)}">
  <meta name="twitter:image" content="{twitter_image_url}">
  <meta name="twitter:image:alt" content="{esc(name)}">
{json_ld_tag(json_ld)}
  <link rel="icon" href="{root_prefix}assets/logo.webp" type="image/webp">
  <link rel="stylesheet" href="{root_prefix}styles.css?v=2">
  <script defer src="{root_prefix}store-copy.js"></script>
  <script defer src="{root_prefix}site.js?v=2"></script>
</head>
<body>
  <a class="skip-link" href="#main" data-copy="skip">{esc(ui['skip'])}</a>
  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand" href="#top" aria-label="LotoExpert">
        <img src="{root_prefix}assets/logo.webp" width="36" height="36" alt="">
        <span>LotoExpert</span>
      </a>
      <nav class="site-nav">
        <a href="#screens" data-copy="screens">{esc(ui['screens'])}</a>
        <a href="#about" data-copy="about">{esc(ui['about'])}</a>
        <a href="{guide_href}" data-guide-link data-copy="guide" class="nav-guide-keep">{esc(ui['guide'])}</a>
      </nav>
      <label class="language">
        <span class="globe" aria-hidden="true"></span>
        <span class="visually-hidden" data-copy="language">{esc(ui['language'])}</span>
        <select id="language" disabled>
{render_language_options(locale)}
        </select>
      </label>
    </div>
  </header>
  <main id="main">
    <section class="hero" id="top" aria-labelledby="headline">
      <div class="wrap hero-inner">
        <div class="hero-copy">
          <img class="hero-logo" src="{root_prefix}assets/logo.webp" width="88" height="88" alt="">
          <h1 id="headline">LotoExpert<span id="subtitle">{esc(subtitle)}</span></h1>
          <p id="summary">{esc(short)}</p>
          <div class="store-links">
            <a class="store-link primary" href="{GOOGLE_PLAY_URL}">
              <span class="play-icon" aria-hidden="true"></span><span>Google Play</span>
            </a>
            <a class="store-link secondary" href="{MICROSOFT_STORE_URL}">
              <span class="windows-icon" aria-hidden="true"><span></span><span></span><span></span><span></span></span><span>Microsoft Store</span>
            </a>
          </div>
        </div>
        <div class="device-stage">
          <div class="orbit orbit-one" aria-hidden="true"></div>
          <div class="orbit orbit-two" aria-hidden="true"></div>
          <div class="desktop-preview">
            <div class="window-bar" aria-hidden="true"><i></i><i></i><i></i></div>
            <img id="hero-desktop" src="{root_prefix}assets/{lang2}/desktop.webp" width="{WINDOWS_W}" height="{WINDOWS_H}" alt="LotoExpert — Windows" fetchpriority="high">
          </div>
          <div class="phone-preview">
            <img id="hero-phone" src="{root_prefix}assets/{lang2}/home.webp" width="{ANDROID_W}" height="{ANDROID_H}" alt="LotoExpert — Android" fetchpriority="high">
          </div>
        </div>
      </div>
    </section>

    <section id="screens" class="screens" aria-labelledby="screens-heading">
      <div class="wrap">
        <div class="screens-header">
          <h2 id="screens-heading" data-copy="screensTitle">{esc(ui['screensTitle'])}</h2>
          <div class="platform-switch" role="group" aria-labelledby="screens-heading">
            <button type="button" data-platform="android" aria-pressed="false" aria-controls="screens-grid" disabled>Android</button>
            <button type="button" data-platform="windows" aria-pressed="false" aria-controls="screens-grid" disabled>Windows</button>
          </div>
        </div>
        <div id="screens-grid" class="screens-grid"></div>
      </div>
    </section>

    <section id="about" class="about" aria-labelledby="about-heading">
      <div class="wrap about-inner">
        <div class="about-aside">
          <h2 id="about-heading" data-copy="aboutTitle">{esc(ui['aboutTitle'])}</h2>
          <button type="button" class="poster-trigger" aria-haspopup="dialog">
            <img id="about-poster" src="{root_prefix}assets/{lang2}/poster.webp" width="640" height="960" alt="{esc(name)}" loading="lazy" decoding="async">
            <span class="zoom" aria-hidden="true"></span>
          </button>
        </div>
        <div class="about-body">
          <div id="description" class="description">
{description_html}
          </div>
          <div class="store-links about-cta">
            <a class="store-link primary" href="{GOOGLE_PLAY_URL}">
              <span class="play-icon" aria-hidden="true"></span><span>Google Play</span>
            </a>
            <a class="store-link secondary" href="{MICROSOFT_STORE_URL}">
              <span class="windows-icon" aria-hidden="true"><span></span><span></span><span></span><span></span></span><span>Microsoft Store</span>
            </a>
          </div>
        </div>
      </div>
    </section>
  </main>
  <footer class="site-footer">
    <div class="wrap footer-inner">
      <a class="brand" href="#top" aria-label="LotoExpert"><img src="{root_prefix}assets/logo.webp" width="34" height="34" alt=""><span>LotoExpert</span></a>
      <nav class="footer-links">
        <a href="{guide_href}" data-guide-link data-copy="guide">{esc(ui['guide'])}</a>
        <a href="mailto:{SUPPORT_EMAIL}" data-copy="support">{esc(ui['support'])}</a>
        <a href="{privacy_href}" data-legal="privacy" data-copy="privacy">{esc(ui['privacy'])}</a>
        <a href="{terms_href}" data-legal="terms" data-copy="terms">{esc(ui['terms'])}</a>
      </nav>
    </div>
  </footer>
  <dialog class="lightbox" id="lightbox" closedby="any" aria-labelledby="lightbox-title">
    <div class="lightbox-header">
      <h2 id="lightbox-title"></h2>
      <form method="dialog"><button type="submit" data-copy="close">{esc(ui['close'])}</button></form>
    </div>
    <img id="lightbox-image" alt="">
  </dialog>
</body>
</html>
"""


def render_guide_shell(
    *,
    locale: str,
    lang2: str,
    root_prefix: str,
    guide_slug: str,
    subpath: str,
    title: str,
    description: str,
    ui: dict[str, str],
    guide_ui: dict[str, str],
    hero_html: str,
    body_html: str,
    json_ld_blocks: list[dict],
) -> str:
    is_root = locale == "fr-FR"
    page_url = canonical_url(locale, lang2, subpath)
    home_href = root_prefix if is_root else f"{root_prefix}{lang2}/"
    guide_index_href = f"{root_prefix}guide/" if is_root else f"{root_prefix}{lang2}/guide/"
    legal_dir = "" if is_root else f"legal/{locale}/"
    privacy_href = f"{root_prefix}{legal_dir}privacy.html"
    terms_href = f"{root_prefix}{legal_dir}terms.html"
    og_locale = locale.replace("-", "_")
    og_image_url = f"{BASE_URL}/assets/og-icon-v2.jpg"
    twitter_image_url = f"{BASE_URL}/assets/{lang2}/og.jpg"
    ld_html = "\n".join(json_ld_tag(b) for b in json_ld_blocks)

    return f"""<!DOCTYPE html>
<html lang="{locale}" data-root="{root_prefix}" data-page-locale="{locale}" data-guide-slug="{esc(guide_slug)}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="{THEME_COLOR}">
  <meta name="description" content="{esc(description)}">
  <title>{esc(title)}</title>
  <link rel="canonical" href="{page_url}">
{render_hreflang_links(subpath)}
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="LotoExpert">
  <meta property="og:locale" content="{og_locale}">
  <meta property="og:url" content="{page_url}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:image" content="{og_image_url}">
  <meta property="og:image:type" content="image/jpeg">
  <meta property="og:image:width" content="800">
  <meta property="og:image:height" content="800">
  <meta property="og:image:alt" content="{esc(title)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(description)}">
  <meta name="twitter:image" content="{twitter_image_url}">
  <meta name="twitter:image:alt" content="{esc(title)}">
{ld_html}
  <link rel="icon" href="{root_prefix}assets/logo.webp" type="image/webp">
  <link rel="stylesheet" href="{root_prefix}styles.css?v=2">
  <script defer src="{root_prefix}guide.js?v=2"></script>
</head>
<body>
  <a class="skip-link" href="#main">{esc(ui['skip'])}</a>
  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand" href="{home_href}" aria-label="LotoExpert">
        <img src="{root_prefix}assets/logo.webp" width="36" height="36" alt="">
        <span>LotoExpert</span>
      </a>
      <nav class="site-nav">
        <a href="{home_href}#screens">{esc(ui['screens'])}</a>
        <a href="{home_href}#about">{esc(ui['about'])}</a>
        <a href="{guide_index_href}" class="nav-guide-keep">{esc(ui['guide'])}</a>
      </nav>
      <label class="language">
        <span class="globe" aria-hidden="true"></span>
        <span class="visually-hidden">{esc(ui['language'])}</span>
        <select id="language" disabled>
{render_language_options(locale)}
        </select>
      </label>
    </div>
  </header>
  <main id="main">
{hero_html}
    <section class="guide-main">
      <div class="wrap">
{body_html}
        <aside class="guide-cta">
          <div>
            <h2>{esc(guide_ui['ctaTitle'])}</h2>
            <p>{esc(guide_ui['ctaBody'])}</p>
          </div>
          <div class="store-links">
            <a class="store-link primary" href="{GOOGLE_PLAY_URL}">
              <span class="play-icon" aria-hidden="true"></span><span>Google Play</span>
            </a>
            <a class="store-link secondary" href="{MICROSOFT_STORE_URL}">
              <span class="windows-icon" aria-hidden="true"><span></span><span></span><span></span><span></span></span><span>Microsoft Store</span>
            </a>
          </div>
        </aside>
      </div>
    </section>
  </main>
  <footer class="site-footer">
    <div class="wrap footer-inner">
      <a class="brand" href="{home_href}" aria-label="LotoExpert"><img src="{root_prefix}assets/logo.webp" width="34" height="34" alt=""><span>LotoExpert</span></a>
      <nav class="footer-links">
        <a href="{guide_index_href}">{esc(ui['guide'])}</a>
        <a href="mailto:{SUPPORT_EMAIL}">{esc(ui['support'])}</a>
        <a href="{privacy_href}">{esc(ui['privacy'])}</a>
        <a href="{terms_href}">{esc(ui['terms'])}</a>
      </nav>
    </div>
  </footer>
  <dialog class="lightbox" id="lightbox" closedby="any" aria-labelledby="lightbox-title">
    <div class="lightbox-header">
      <h2 id="lightbox-title"></h2>
      <form method="dialog"><button type="submit">{esc(ui['close'])}</button></form>
    </div>
    <img id="lightbox-image" alt="">
  </dialog>
</body>
</html>
"""


def render_guide_index(
    locale: str,
    lang2: str,
    schema: dict,
    data: dict,
    ui: dict[str, str],
) -> tuple[Path, str]:
    is_root = locale == "fr-FR"
    root_prefix = "../" if is_root else "../../"
    subpath = "guide/"
    home_href = root_prefix if is_root else f"{root_prefix}{lang2}/"
    g_ui = data["ui"]
    title = f"{g_ui['indexTitle']} — LotoExpert"
    desc = g_ui["indexLead"]
    game_name = data["gameName"]

    hero_html = f"""    <section class="guide-hero">
      <div class="wrap">
        <nav aria-label="Breadcrumb">
          <ol class="guide-breadcrumb">
            <li><a href="{home_href}">LotoExpert</a></li>
            <li aria-current="page">{esc(ui['guide'])}</li>
          </ol>
        </nav>
        <h1>{esc(g_ui['indexTitle'])}</h1>
        <p class="guide-hero-lead">{esc(g_ui['indexLead'])}</p>
        <div class="guide-hero-meta">
          <span class="guide-game-badge">🎯 {esc(g_ui['gameExampleLabel'])}: {esc(game_name)}</span>
          <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
            <span class="guide-toolbar-label">{esc(g_ui['platformLabel'])}</span>
            <div class="platform-switch" role="group" aria-label="{esc(g_ui['platformLabel'])}">
              <button type="button" data-platform="android" aria-pressed="false" disabled>Android</button>
              <button type="button" data-platform="windows" aria-pressed="false" disabled>Windows</button>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    cards_by_cat: dict[str, list[str]] = {}
    for p_meta in schema["pages"]:
        slug = p_meta["slug"]
        if slug not in data["pages"]:
            continue
        p_data = data["pages"][slug]
        cat = p_meta.get("category", "pages")
        cards_by_cat.setdefault(cat, []).append(
            f"""          <a class="guide-card" href="{slug}/">
            <div class="guide-card-top">
              <span class="guide-card-icon" aria-hidden="true">{p_meta['icon']}</span>
              <span class="guide-card-num">{p_meta['order']:02d}</span>
            </div>
            <h2>{esc(p_data['title'])}</h2>
            <p>{esc(p_data['summary'])}</p>
            <span class="guide-card-cta">{esc(g_ui['readGuide'])} →</span>
          </a>"""
        )

    categories = schema.get("categories")
    if categories and all(k in g_ui for k in ("catOnboardingTitle", "catPagesTitle")):
        cat_sections: list[str] = []
        for cat in categories:
            cid = cat["id"]
            cat_cards = cards_by_cat.get(cid, [])
            if not cat_cards:
                continue
            ctitle = g_ui[cat["titleKey"]]
            cdesc = g_ui[cat["descKey"]]
            cat_sections.append(
                f"""        <section class="guide-category">
          <div class="guide-category-header">
            <h2>{esc(ctitle)}</h2>
            <p>{esc(cdesc)}</p>
          </div>
          <div class="guide-grid">
{chr(10).join(cat_cards)}
          </div>
        </section>"""
            )
        grid_html = "\n".join(cat_sections)
    else:
        all_cards = [c for lst in cards_by_cat.values() for c in lst]
        grid_html = '        <div class="guide-grid">\n' + "\n".join(all_cards) + "\n        </div>"

    body_html = grid_html + f'\n        <p class="guide-disclaimer">{esc(g_ui["disclaimer"])}</p>'

    ld_breadcrumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "LotoExpert", "item": canonical_url(locale, lang2)},
            {"@type": "ListItem", "position": 2, "name": g_ui["indexTitle"], "item": canonical_url(locale, lang2, subpath)},
        ],
    }

    html_out = render_guide_shell(
        locale=locale,
        lang2=lang2,
        root_prefix=root_prefix,
        guide_slug="",
        subpath=subpath,
        title=title,
        description=desc,
        ui=ui,
        guide_ui=g_ui,
        hero_html=hero_html,
        body_html=body_html,
        json_ld_blocks=[ld_breadcrumb],
    )
    out_path = ROOT_DIR / ("guide/index.html" if is_root else f"{lang2}/guide/index.html")
    return out_path, html_out


def render_guide_page(
    locale: str,
    lang2: str,
    schema: dict,
    data: dict,
    ui: dict[str, str],
    idx: int,
) -> tuple[Path, str]:
    pages = schema["pages"]
    p_meta = pages[idx]
    slug = p_meta["slug"]
    p_data = data["pages"][slug]
    g_ui = data["ui"]
    is_root = locale == "fr-FR"
    root_prefix = "../../" if is_root else "../../../"
    subpath = f"guide/{slug}/"
    home_href = root_prefix if is_root else f"{root_prefix}{lang2}/"
    index_href = "../"
    game_name = data["gameName"]
    title = f"{p_data['title']} — LotoExpert"
    desc = p_data["summary"]

    hero_html = f"""    <section class="guide-hero">
      <div class="wrap">
        <nav aria-label="Breadcrumb">
          <ol class="guide-breadcrumb">
            <li><a href="{home_href}">LotoExpert</a></li>
            <li><a href="{index_href}">{esc(ui['guide'])}</a></li>
            <li aria-current="page">{esc(p_data['title'])}</li>
          </ol>
        </nav>
        <h1>{esc(p_data['title'])}</h1>
        <p class="guide-hero-lead">{esc(p_data['intro'])}</p>
        <div class="guide-hero-meta">
          <span class="guide-game-badge">🎯 {esc(g_ui['gameExampleLabel'])}: {esc(game_name)}</span>
          <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
            <span class="guide-toolbar-label">{esc(g_ui['platformLabel'])}</span>
            <div class="platform-switch" role="group" aria-label="{esc(g_ui['platformLabel'])}">
              <button type="button" data-platform="android" aria-pressed="false" disabled>Android</button>
              <button type="button" data-platform="windows" aria-pressed="false" disabled>Windows</button>
            </div>
          </div>
        </div>
      </div>
    </section>"""

    step_blocks: list[str] = []
    howto_steps_ld: list[dict] = []
    for s_idx, s_meta in enumerate(p_meta["steps"], start=1):
        s_id = s_meta["id"]
        s_data = p_data["steps"][s_id]
        a_pref = s_meta["shot"]["android"]
        a_fallback = s_meta["shot"].get("androidFallback", a_pref)
        a_pref_file = ROOT_DIR / "assets" / lang2 / f"{a_pref}.webp"
        has_new_android = a_pref_file.exists()
        a_name = a_pref if has_new_android else a_fallback
        w_name = s_meta["shot"]["windows"]
        a_shot = f"{root_prefix}assets/{lang2}/{a_name}.webp"
        w_shot = f"{root_prefix}assets/{lang2}/{w_name}.webp"
        a_w, a_h = ANDROID_W, ANDROID_H
        a_file = ROOT_DIR / "assets" / lang2 / f"{a_name}.webp"
        if a_file.exists():
            try:
                from PIL import Image
                with Image.open(a_file) as aim:
                    a_w, a_h = aim.size
            except Exception:
                pass
        pins_list = s_meta.get("pins") or ([] if not s_meta.get("pin") else [s_meta["pin"]])

        def render_bullets_list(bullet_items: list[str], extra_attr: str = "") -> str:
            if pins_list:
                items = "\n".join(
                    f'                <li><span class="guide-point-num">{b_idx}</span><span>{esc(b)}</span></li>'
                    for b_idx, b in enumerate(bullet_items, start=1)
                )
                return f'\n              <ol class="guide-points"{extra_attr}>\n{items}\n              </ol>'
            items = "\n".join(f"                <li>{esc(b)}</li>" for b in bullet_items)
            return f"\n              <ul{extra_attr}>\n{items}\n              </ul>"

        bullets_html = ""
        if s_data.get("bullets"):
            if s_data.get("bulletsAndroid"):
                if pins_list and len(s_data["bulletsAndroid"]) != len(pins_list):
                    raise RuntimeError(
                        f"bulletsAndroid count mismatch on {lang2}/{slug}/{s_id}: "
                        f"{len(s_data['bulletsAndroid'])} != {len(pins_list)}"
                    )
                bullets_html = (
                    render_bullets_list(s_data["bullets"], ' data-platform-only="windows"')
                    + render_bullets_list(s_data["bulletsAndroid"], ' data-platform-only="android" hidden')
                )
            else:
                bullets_html = render_bullets_list(s_data["bullets"])

        if s_data.get("bodyAndroid"):
            body_p_html = (
                f'<p data-platform-only="windows">{esc(s_data["body"])}</p>\n'
                f'              <p data-platform-only="android" hidden>{esc(s_data["bodyAndroid"])}</p>'
            )
        else:
            body_p_html = f'<p>{esc(s_data["body"])}</p>'
        example_html = ""
        if s_data.get("example"):
            example_html = (
                f'\n              <div class="guide-example">'
                f'<strong>{esc(g_ui["exampleLabel"])} ({esc(game_name)}):</strong> {esc(s_data["example"])}'
                f"</div>"
            )
        notes_html = ""
        if s_data.get("androidTip"):
            notes_html += (
                f'\n              <p class="guide-note" data-platform-only="android">'
                f'<strong>Android:</strong> {esc(s_data["androidTip"])}</p>'
            )
        if s_data.get("windowsTip"):
            notes_html += (
                f'\n              <p class="guide-note" data-platform-only="windows">'
                f'<strong>Windows:</strong> {esc(s_data["windowsTip"])}</p>'
            )
        pin_html = ""
        callout_html = ""
        if pins_list:
            is_ej = lang2 in set(schema.get("eurojackpotLangs", []))
            pin_parts: list[str] = []
            for p_idx, pin_data in enumerate(pins_list, start=1):
                w_pin = (pin_data.get("windowsEurojackpot") if is_ej else None) or pin_data.get("windows")
                a_pin = (pin_data.get("androidEurojackpot") if is_ej else None) or pin_data.get("android")
                w_attr = f'{w_pin[0]},{w_pin[1]}' if w_pin else ""
                a_attr = f'{a_pin[0]},{a_pin[1]}' if a_pin else ""
                init_style = f' style="left:{a_pin[0]}%;top:{a_pin[1]}%;"' if a_pin else " hidden"
                pin_parts.append(
                    f'<span class="guide-pin" data-pin-android="{a_attr}" '
                    f'data-pin-windows="{w_attr}"{init_style}>{p_idx}</span>'
                )
            pin_html = "\n                  ".join(pin_parts)
        elif s_data.get("callout"):
            callout_html = f'<span class="guide-shot-callout">{esc(s_data["callout"])}</span>'

        step_blocks.append(
            f"""          <article class="guide-step">
            <div class="guide-step-body">
              <span class="guide-step-num">{esc(g_ui['stepLabel'])} {s_idx}</span>
              <h2>{esc(s_data['title'])}</h2>
              {body_p_html}{bullets_html}{example_html}{notes_html}
            </div>
            <figure class="guide-shot" data-platform-view="android">
              <button type="button" class="guide-shot-trigger" aria-haspopup="dialog">
                <span class="guide-shot-frame">
                  <img src="{a_shot}"
                       data-src-android="{a_shot}"
                       data-src-windows="{w_shot}"
                       data-w-android="{a_w}" data-h-android="{a_h}"
                       data-w-windows="{WINDOWS_W}" data-h-windows="{WINDOWS_H}"
                       width="{a_w}" height="{a_h}"
                       loading="lazy" decoding="async"
                       alt="{esc(s_data['caption'])}">
                  {pin_html}
                </span>
                {callout_html}
                <span class="zoom" aria-hidden="true"></span>
              </button>
              <figcaption>{esc(s_data['caption'])}</figcaption>
            </figure>
          </article>"""
        )
        howto_steps_ld.append({
            "@type": "HowToStep",
            "position": s_idx,
            "name": s_data["title"],
            "text": s_data["body"],
        })

    demo_html = ""

    catalog_html = ""
    if p_data.get("catalog"):
        cat = p_data["catalog"]
        labels = cat.get("labels", {})
        lbl_principle = labels.get("principle", "Principe")
        lbl_mechanism = labels.get("mechanism", "Mécanisme")
        lbl_why = labels.get("why", "Recommandé pour")
        lbl_understand = labels.get("understand", "Comprendre ce modèle")
        lbl_how = labels.get("howItWorks", "Explication détaillée")
        lbl_fictitious = labels.get("fictitiousHistory", "Historique fictif d’illustration")
        lbl_examples = labels.get("examplesTitle", "Exemples de sélections numériques")
        lbl_pool = labels.get("initialPool", "Groupe initial de numéros")
        lbl_built = labels.get("builtGrids", "Grilles construites")
        lbl_grid_fmt = labels.get("gridLabel", "Grille {0}")
        lbl_limits = labels.get("limitsTitle", "Limites du modèle")

        def render_balls(nums: list[int], extra_cls: str = "") -> str:
            cls = f"guide-ball {extra_cls}".strip()
            spans = "".join(f'<span class="{cls}">{n}</span>' for n in nums)
            return f'<div class="guide-ball-row">{spans}</div>'

        group_blocks: list[str] = []
        for grp in cat["groups"]:
            cards_html: list[str] = []
            for item in grp["items"]:
                tier_key = item.get("tier", "pro").lower()
                meta_parts: list[str] = []
                if item.get("principle"):
                    meta_parts.append(
                        f'<p><strong>{esc(lbl_principle)} :</strong> {esc(item["principle"])}</p>'
                    )
                if item.get("mechanism"):
                    meta_parts.append(
                        f'<p><strong>{esc(lbl_mechanism)} :</strong> {esc(item["mechanism"])}</p>'
                    )
                if item.get("why"):
                    meta_parts.append(
                        f'<p><strong>{esc(lbl_why)} :</strong> {esc(item["why"])}</p>'
                    )
                meta_html = (
                    f'\n                <div class="guide-strategy-meta">\n                  '
                    + "\n                  ".join(meta_parts)
                    + "\n                </div>"
                    if meta_parts
                    else ""
                )

                details_html = ""
                if (
                    item.get("shot")
                    or item.get("detailIntro")
                    or item.get("examples")
                    or item.get("limits")
                    or item.get("detailBlocks")
                ):
                    detail_sections: list[str] = []
                    if item.get("shot"):
                        w_shot_rel = item["shot"]
                        w_shot_src = f"{root_prefix}assets/{lang2}/{w_shot_rel}.webp"
                        w_shot_file = ROOT_DIR / "assets" / lang2 / f"{w_shot_rel}.webp"
                        cw, ch = 0, 0
                        if w_shot_file.exists():
                            try:
                                from PIL import Image
                                with Image.open(w_shot_file) as sim:
                                    cw, ch = sim.size
                            except Exception:
                                pass
                        a_shot_rel = w_shot_rel.replace("guide/win-", "guide/android-")
                        a_shot_file = ROOT_DIR / "assets" / lang2 / f"{a_shot_rel}.webp"
                        if a_shot_file.exists():
                            a_shot_src = f"{root_prefix}assets/{lang2}/{a_shot_rel}.webp"
                            aw, ah = cw, ch
                            try:
                                from PIL import Image
                                with Image.open(a_shot_file) as asim:
                                    aw, ah = asim.size
                            except Exception:
                                pass
                            dim_attrs = f' width="{aw}" height="{ah}"' if aw and ah else ""
                            img_tag = (
                                f'<img src="{a_shot_src}" '
                                f'data-src-android="{a_shot_src}" data-src-windows="{w_shot_src}" '
                                f'data-w-android="{aw}" data-h-android="{ah}" '
                                f'data-w-windows="{cw}" data-h-windows="{ch}"{dim_attrs} '
                                f'loading="lazy" decoding="async" alt="{esc(item["title"])}">'
                            )
                            fig_attr = ' data-platform-view="android"'
                        else:
                            dim_attrs = f' width="{cw}" height="{ch}"' if cw and ch else ""
                            img_tag = f'<img src="{w_shot_src}"{dim_attrs} loading="lazy" decoding="async" alt="{esc(item["title"])}">'
                            fig_attr = ""
                        detail_sections.append(
                            f'<figure class="guide-catalog-shot"{fig_attr}>\n'
                            f'                      <button type="button" class="guide-shot-trigger" aria-haspopup="dialog">\n'
                            f'                        {img_tag}\n'
                            f'                        <span class="zoom" aria-hidden="true"></span>\n'
                            f'                      </button>\n'
                            f'                    </figure>'
                        )
                    if item.get("detailBlocks"):
                        for blk in item["detailBlocks"]:
                            if blk.get("heading"):
                                detail_sections.append(f'<h5>{esc(blk["heading"])}</h5>')
                            for para in blk.get("paragraphs", []):
                                detail_sections.append(f'<p>{esc(para)}</p>')
                            if blk.get("bullets"):
                                b_items = "\n".join(
                                    f'                      <li>{esc(b)}</li>'
                                    for b in blk["bullets"]
                                )
                                detail_sections.append(
                                    f'<ul class="guide-detail-bullets">\n{b_items}\n                    </ul>'
                                )
                    if item.get("detailIntro"):
                        detail_sections.append(
                            f'<h5>{esc(lbl_how)}</h5>\n                    <p>{esc(item["detailIntro"])}</p>'
                        )
                    if item.get("fictitiousHistory"):
                        detail_sections.append(
                            f'<div class="guide-fictitious-note">'
                            f'<strong>{esc(lbl_fictitious)}</strong>'
                            f'<p>{esc(item["fictitiousHistory"])}</p></div>'
                        )
                    if item.get("examples"):
                        ex_blocks: list[str] = []
                        for ex in item["examples"]:
                            pool_html = ""
                            if ex.get("pool"):
                                pool_html = (
                                    f'\n                        <span class="guide-example-sublabel">{esc(lbl_pool)}</span>'
                                    f'\n                        {render_balls(ex["pool"], "is-pool")}'
                                    f'\n                        <span class="guide-example-sublabel">{esc(lbl_built)}</span>'
                                )
                            grids = ex.get("grids", [])
                            if len(grids) > 1:
                                grids_html = "\n".join(
                                    f'                        <div class="guide-grid-row">'
                                    f'<span class="guide-grid-tag">{esc(lbl_grid_fmt.replace("{0}", str(g_i)))}</span>'
                                    f'{render_balls(g_nums)}</div>'
                                    for g_i, g_nums in enumerate(grids, start=1)
                                )
                            elif grids:
                                grids_html = f'                        {render_balls(grids[0])}'
                            else:
                                grids_html = ""
                            ex_blocks.append(
                                f"""                      <div class="guide-example-box">
                        <div class="guide-example-title">{esc(ex["title"])}</div>{pool_html}
{grids_html}
                        <p>{esc(ex["desc"])}</p>
                      </div>"""
                            )
                        detail_sections.append(
                            f'<h5>{esc(lbl_examples)}</h5>\n' + "\n".join(ex_blocks)
                        )
                    if item.get("limits"):
                        detail_sections.append(
                            f'<h5>{esc(lbl_limits)}</h5>\n'
                            f'                    <div class="guide-limits-box">{esc(item["limits"])}</div>'
                        )
                    details_html = (
                        f'\n                <details class="guide-strategy-details">'
                        f'\n                  <summary>{esc(lbl_understand)}</summary>'
                        f'\n                  <div class="guide-strategy-detail-body">\n                    '
                        + "\n                    ".join(detail_sections)
                        + "\n                  </div>"
                        + "\n                </details>"
                    )

                link_html = (
                    f'\n                <a class="guide-strategy-link" href="{esc(item["link"])}">{esc(item["linkLabel"])}</a>'
                    if item.get("link") and item.get("linkLabel")
                    else ""
                )
                cards_html.append(
                    f"""              <article class="guide-strategy-card">
                <div class="guide-strategy-head">
                  <span class="guide-strategy-icon" aria-hidden="true">{esc(item["icon"])}</span>
                  <h4>{esc(item["title"])}</h4>
                  <span class="guide-tier-badge is-{esc(tier_key)}">{esc(item["tier"])}</span>
                </div>
                <p class="guide-strategy-desc">{esc(item["desc"])}</p>{meta_html}{details_html}{link_html}
              </article>"""
                )
            group_blocks.append(
                f"""          <div class="guide-catalog-group">
            <h3>{esc(grp["name"])}</h3>
            <div class="guide-catalog-grid">
{chr(10).join(cards_html)}
            </div>
          </div>"""
            )
        catalog_intro = (
            f'\n          <p class="guide-catalog-intro">{esc(cat["intro"])}</p>'
            if cat.get("intro")
            else ""
        )
        catalog_context = (
            f'\n          <p class="guide-catalog-context">{esc(cat["contextNote"])}</p>'
            if cat.get("contextNote")
            else ""
        )
        catalog_html = (
            f'\n        <section class="guide-catalog">\n'
            f'          <h2>{esc(cat["title"])}</h2>{catalog_intro}\n'
            + "\n".join(group_blocks)
            + catalog_context
            + "\n        </section>"
        )

    faq_html = ""
    ld_extra: dict
    if p_data.get("faq"):
        faq_items_html = "\n".join(
            f'          <div class="guide-faq-item"><h3>{esc(q["q"])}</h3><p>{esc(q["a"])}</p></div>'
            for q in p_data["faq"]
        )
        faq_html = f'\n        <section class="guide-faq-list">\n{faq_items_html}\n        </section>'
        ld_extra = {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": q["q"],
                    "acceptedAnswer": {"@type": "Answer", "text": q["a"]},
                }
                for q in p_data["faq"]
            ],
        }
    else:
        ld_extra = {
            "@context": "https://schema.org",
            "@type": "HowTo",
            "name": p_data["title"],
            "description": desc,
            "inLanguage": locale,
            "step": howto_steps_ld,
        }

    pager_links: list[str] = []
    if idx > 0:
        prev_slug = pages[idx - 1]["slug"]
        prev_title = data["pages"][prev_slug]["title"]
        pager_links.append(
            f'          <a class="prev" href="../{prev_slug}/"><span>← {esc(g_ui["prevLabel"])}</span><strong>{esc(prev_title)}</strong></a>'
        )
    if idx + 1 < len(pages):
        next_slug = pages[idx + 1]["slug"]
        next_title = data["pages"][next_slug]["title"]
        pager_links.append(
            f'          <a class="next" href="../{next_slug}/"><span>{esc(g_ui["nextLabel"])} →</span><strong>{esc(next_title)}</strong></a>'
        )
    pager_html = '\n        <nav class="guide-pager" aria-label="Pagination">\n' + "\n".join(pager_links) + "\n        </nav>"

    body_html = (
        '        <div class="guide-steps">\n'
        + "\n".join(step_blocks)
        + "\n        </div>"
        + catalog_html
        + demo_html
        + faq_html
        + f'\n        <p class="guide-disclaimer">{esc(g_ui["disclaimer"])}</p>'
        + pager_html
    )

    ld_breadcrumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "LotoExpert", "item": canonical_url(locale, lang2)},
            {"@type": "ListItem", "position": 2, "name": g_ui["indexTitle"], "item": canonical_url(locale, lang2, "guide/")},
            {"@type": "ListItem", "position": 3, "name": p_data["title"], "item": canonical_url(locale, lang2, subpath)},
        ],
    }

    html_out = render_guide_shell(
        locale=locale,
        lang2=lang2,
        root_prefix=root_prefix,
        guide_slug=slug,
        subpath=subpath,
        title=title,
        description=desc,
        ui=ui,
        guide_ui=g_ui,
        hero_html=hero_html,
        body_html=body_html,
        json_ld_blocks=[ld_breadcrumb, ld_extra],
    )
    out_path = ROOT_DIR / (f"guide/{slug}/index.html" if is_root else f"{lang2}/guide/{slug}/index.html")
    return out_path, html_out


def generate_robots_txt() -> str:
    return (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /scripts/\n"
        "Disallow: /content/\n"
        "\n"
        f"Sitemap: {BASE_URL}/sitemap.xml\n"
    )


def generate_sitemap_xml(today: str, guide_subpaths: list[str]) -> str:
    url_entries: list[str] = []
    all_subpaths = [""] + guide_subpaths

    for subpath in all_subpaths:
        alt_lines = "\n".join(
            f'    <xhtml:link rel="alternate" hreflang="{alt_lang2}" href="{canonical_url(alt_locale, alt_lang2, subpath)}"/>'
            for alt_locale, alt_lang2, _ in LOCALES
        )
        alt_lines += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{BASE_URL}/{subpath}"/>'
        for locale, lang2, _ in LOCALES:
            url = canonical_url(locale, lang2, subpath)
            url_entries.append(
                "  <url>\n"
                f"    <loc>{url}</loc>\n"
                f"    <lastmod>{today}</lastmod>\n"
                f"{alt_lines}\n"
                "  </url>"
            )

    for legal_page in ("privacy.html", "terms.html"):
        url_entries.append(
            "  <url>\n"
            f"    <loc>{BASE_URL}/{legal_page}</loc>\n"
            f"    <lastmod>{today}</lastmod>\n"
            "  </url>"
        )

    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(url_entries)
        + "\n</urlset>\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate localized LotoExpert pages.")
    parser.add_argument("--lang", help="Generate only a single 2-letter language code (e.g. fr).")
    args = parser.parse_args()
    target_lang = args.lang.lower() if args.lang else None

    selected_locales = [t for t in LOCALES if target_lang is None or t[1] == target_lang]
    if not selected_locales:
        raise RuntimeError(f"Unknown language code: {args.lang}")

    store_copy = load_store_copy()
    _, interface_copy = load_interface_copy()
    today = date.today().isoformat()

    for locale, lang2, _ in selected_locales:
        if locale not in store_copy:
            raise RuntimeError(f"Missing store copy for {locale}")
        if locale not in interface_copy:
            raise RuntimeError(f"Missing interface copy for {locale}")

        output_html = render_page(locale, lang2, store_copy[locale], interface_copy[locale])
        if locale == "fr-FR":
            out_path = ROOT_DIR / "index.html"
        else:
            out_path = ROOT_DIR / lang2 / "index.html"
            out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(output_html, encoding="utf-8", newline="\n")
        print(f"Wrote {out_path.relative_to(ROOT_DIR)}")

    guide_subpaths: list[str] = []
    schema_path = GUIDES_DIR / "schema.json"
    if schema_path.exists():
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        guide_subpaths.append("guide/")
        for p_meta in schema["pages"]:
            guide_subpaths.append(f"guide/{p_meta['slug']}/")

        guide_count = 0
        for locale, lang2, _ in selected_locales:
            lang_file = GUIDES_DIR / f"{lang2}.json"
            if not lang_file.exists():
                raise RuntimeError(f"Missing guide translation file: {lang_file}")
            g_data = json.loads(lang_file.read_text(encoding="utf-8"))
            idx_path, idx_html = render_guide_index(locale, lang2, schema, g_data, interface_copy[locale])
            idx_path.parent.mkdir(parents=True, exist_ok=True)
            idx_path.write_text(idx_html, encoding="utf-8", newline="\n")
            guide_count += 1
            for i in range(len(schema["pages"])):
                p_path, p_html = render_guide_page(locale, lang2, schema, g_data, interface_copy[locale], i)
                p_path.parent.mkdir(parents=True, exist_ok=True)
                p_path.write_text(p_html, encoding="utf-8", newline="\n")
                guide_count += 1
        print(f"Wrote {guide_count} localized guide pages across {len(selected_locales)} language(s)")

    robots_path = ROOT_DIR / "robots.txt"
    robots_path.write_text(generate_robots_txt(), encoding="utf-8", newline="\n")
    print(f"Wrote {robots_path.relative_to(ROOT_DIR)}")

    if target_lang is None:
        sitemap_path = ROOT_DIR / "sitemap.xml"
        sitemap_path.write_text(generate_sitemap_xml(today, guide_subpaths), encoding="utf-8", newline="\n")
        print(f"Wrote {sitemap_path.relative_to(ROOT_DIR)}")
    else:
        print(f"Skipped sitemap.xml update (partial build --lang {target_lang})")


if __name__ == "__main__":
    main()
