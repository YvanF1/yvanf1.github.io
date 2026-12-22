#!/usr/bin/env python3
"""Generate localized static landing pages, robots.txt, and sitemap.xml for yvanf1.github.io."""

from __future__ import annotations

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
    # Convert JS single-quoted array to JSON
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


def canonical_url(locale: str, lang2: str) -> str:
    return f"{BASE_URL}/" if locale == "fr-FR" else f"{BASE_URL}/{lang2}/"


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
                lines_out.append(f"            <li>{html.escape(line[2:], quote=True)}</li>")
                continue
            if in_list:
                lines_out.append("          </ul>")
                in_list = False
            text = line.strip()
            is_heading = len(text) < 120 and text == text.upper() and text != text.lower()
            tag = "h3" if is_heading else "p"
            lines_out.append(f"          <{tag}>{html.escape(line, quote=True)}</{tag}>")
        if in_list:
            lines_out.append("          </ul>")
    return "\n".join(lines_out)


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

    hreflang_links = "\n".join(
        f'  <link rel="alternate" hreflang="{alt_lang2}" href="{canonical_url(alt_locale, alt_lang2)}">'
        for alt_locale, alt_lang2, _ in LOCALES
    )
    hreflang_links += f'\n  <link rel="alternate" hreflang="x-default" href="{BASE_URL}/">'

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
    json_ld_str = json.dumps(json_ld, ensure_ascii=False, indent=2)
    # Prevent accidental </script> breakout
    json_ld_str = json_ld_str.replace("</", "<\\/")

    options_html = "\n".join(
        f'          <option value="{opt_locale}" lang="{opt_lang2}"'
        + (" selected" if opt_locale == locale else "")
        + f">{html.escape(opt_label, quote=True)}</option>"
        for opt_locale, opt_lang2, opt_label in LOCALES
    )

    legal_dir = "" if is_root else f"legal/{locale}/"
    privacy_href = f"{root_prefix}{legal_dir}privacy.html"
    terms_href = f"{root_prefix}{legal_dir}terms.html"
    description_html = render_description(listing["description"])

    esc = lambda s: html.escape(s, quote=True)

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
{hreflang_links}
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
  <script type="application/ld+json">
{json_ld_str}
  </script>
  <link rel="icon" href="{root_prefix}assets/logo.webp" type="image/webp">
  <link rel="stylesheet" href="{root_prefix}styles.css">
  <script defer src="{root_prefix}store-copy.js"></script>
  <script defer src="{root_prefix}site.js"></script>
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
      </nav>
      <label class="language">
        <span class="globe" aria-hidden="true"></span>
        <span class="visually-hidden" data-copy="language">{esc(ui['language'])}</span>
        <select id="language" disabled>
{options_html}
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
            <img id="hero-desktop" src="{root_prefix}assets/{lang2}/desktop.webp" width="1280" height="720" alt="LotoExpert — Windows" fetchpriority="high">
          </div>
          <div class="phone-preview">
            <img id="hero-phone" src="{root_prefix}assets/{lang2}/home.webp" width="504" height="1120" alt="LotoExpert — Android" fetchpriority="high">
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


def generate_robots_txt() -> str:
    return (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /scripts/\n"
        "\n"
        f"Sitemap: {BASE_URL}/sitemap.xml\n"
    )


def generate_sitemap_xml(today: str) -> str:
    alt_lines = "\n".join(
        f'    <xhtml:link rel="alternate" hreflang="{alt_lang2}" href="{canonical_url(alt_locale, alt_lang2)}"/>'
        for alt_locale, alt_lang2, _ in LOCALES
    )
    alt_lines += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{BASE_URL}/"/>'

    url_entries: list[str] = []
    for locale, lang2, _ in LOCALES:
        url = canonical_url(locale, lang2)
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
    store_copy = load_store_copy()
    _, interface_copy = load_interface_copy()
    today = date.today().isoformat()

    for locale, lang2, _ in LOCALES:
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

    robots_path = ROOT_DIR / "robots.txt"
    robots_path.write_text(generate_robots_txt(), encoding="utf-8", newline="\n")
    print(f"Wrote {robots_path.relative_to(ROOT_DIR)}")

    sitemap_path = ROOT_DIR / "sitemap.xml"
    sitemap_path.write_text(generate_sitemap_xml(today), encoding="utf-8", newline="\n")
    print(f"Wrote {sitemap_path.relative_to(ROOT_DIR)}")


if __name__ == "__main__":
    main()
