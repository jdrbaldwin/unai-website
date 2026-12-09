#!/usr/bin/env python3
"""Build the static www.unai.com site from source/ into the repository root.

Run from anywhere:  python3 source/build.py
No dependencies beyond the Python standard library.

Inputs
  source/pages/*.html   one file per page: a <!--meta {...} --> JSON header, then body HTML
  source/posts/*.html   one file per blog post, same format (written by the restoration extractor)
  source/posts/_excerpts.json   listing excerpts for the blog index, keyed by post slug
Outputs (repository root)
  index.html, 404.html, <path>/index.html for every page and post, sitemap.xml, robots.txt
"""
import datetime as dt
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "source"
SITE = "https://www.unai.com"
EMAIL = "james.baldwin@unai.com"
SITE_NAME = "UNAI"

COMPANY_LINKS = [("/how-we-work/", "How we Work"), ("/news-blog/", "Blog"), ("/work-with-us/", "Work with us")]


def read_source(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"<!--meta (.*?) -->\n", text, re.S)
    if not m:
        raise SystemExit(f"{path}: missing <!--meta {{...}} --> header")
    return json.loads(m.group(1)), text[m.end():]


def esc(s):
    return html.escape(s, quote=True)


def header(current):
    def cls(path):
        return ' aria-current="page"' if current == path else ""
    company_active = " is-active" if current in dict(COMPANY_LINKS) or current.startswith("/news/") else ""
    sub = "".join(f'<li><a href="{p}"{cls(p)}>{esc(t)}</a></li>' for p, t in COMPANY_LINKS)
    return f"""<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
  <div class="site-header__inner">
    <a class="site-logo" href="/" aria-label="Unai home"><img src="/assets/img/unai-logo-white.png" alt="Unai" width="109" height="36"></a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">Menu</button>
    <nav class="site-nav" id="site-nav" aria-label="Main">
      <ul class="site-nav__list">
        <li class="site-nav__folder{company_active}">
          <a class="site-nav__folder-title" href="/how-we-work/">Company</a>
          <ul class="site-nav__sub">{sub}</ul>
        </li>
        <li><a class="site-nav__button" href="/contact/"{cls('/contact/')}>Contact</a></li>
      </ul>
    </nav>
  </div>
</header>"""


def footer():
    return f"""<footer class="site-footer">
  <p class="site-footer__line">Unai Limited, UK <span aria-hidden="true">&middot;</span> <a href="mailto:{EMAIL}">{EMAIL}</a></p>
  <a class="site-footer__logo" href="/"><img src="/assets/img/unai-logo-white.png" alt="Unai" width="145" height="48" loading="lazy"></a>
  <p class="site-footer__links"><a href="/privacypolicy/">privacy policy</a> | <a href="/cookies/">cookie information</a> | <a href="/contact/">contact</a></p>
  <p class="site-footer__legal">Unai Ltd is registered in England and Wales, company number 07383400.<br>Registered office: 4 Parkside Court, Greenhough Road, Lichfield, Staffordshire, WS13 7FE.</p>
</footer>"""


def page(meta, body, current):
    title = meta["title"]
    full_title = SITE_NAME if title == SITE_NAME else f"{title} — {SITE_NAME}"
    desc = meta.get("description") or "Unai is a bespoke software consultancy focused on taking complex problems involving enormous datasets and creating clarity and insights."
    path = meta["path"]
    og_image = meta.get("og_image", "/assets/img/hero-seedling.jpg")
    noindex = '\n  <meta name="robots" content="noindex">' if meta.get("noindex") else ""
    body_class = meta.get("body_class", "")
    return f"""<!doctype html>
<html lang="en-GB">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(full_title)}</title>
  <meta name="description" content="{esc(desc)}">{noindex}
  <link rel="canonical" href="{SITE}{path}">
  <meta property="og:type" content="{meta.get('og_type', 'website')}">
  <meta property="og:site_name" content="{SITE_NAME}">
  <meta property="og:url" content="{SITE}{path}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(desc)}">
  <meta property="og:image" content="{SITE}{og_image}">
  <link rel="icon" type="image/png" href="/assets/favicon.png">
  <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
  <link rel="preload" href="/assets/fonts/urbanist-latin-var.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/assets/site.css">
  <script>document.documentElement.classList.add("js")</script>
  <script src="/assets/site.js" defer></script>
</head>
<body class="{body_class}">
{header(current)}
<main id="main">
{body}
</main>
{footer()}
</body>
</html>
"""


def company_layout(title, inner, current, banner=False):
    current_attr = ' aria-current="page"'
    side = "".join(
        f'<li><a href="{p}"{current_attr if p == current else ""}>{esc(t)}</a></li>' for p, t in COMPANY_LINKS)
    top = f'<section class="banner banner--plain"><h1 class="banner__title">{esc(title)}</h1></section>\n' if banner else ""
    heading = "" if banner else f'<h1 class="page-title">{esc(title)}</h1>\n'
    return f"""{top}<div class="company">
  <aside class="company__side" aria-label="Company">
    <p class="company__side-title">Company</p>
    <ul>{side}</ul>
  </aside>
  <div class="company__main">
{heading}{inner}
  </div>
</div>"""


def plain_layout(title, inner, banner=False):
    if banner:
        return f'<section class="banner banner--plain"><h1 class="banner__title">{esc(title)}</h1></section>\n<div class="plain">\n{inner}\n</div>'
    return f'<div class="plain">\n<h1 class="page-title">{esc(title)}</h1>\n{inner}\n</div>'


def fmt_date(iso, short=False):
    d = dt.date.fromisoformat(iso[:10])
    return d.strftime(("%b " if short else "%B ") + str(d.day) + ", %Y")


def write(path, text):
    out = ROOT / path.lstrip("/")
    if path.endswith("/"):
        out = out / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    return out


def redirect(from_path, to_path):
    return f"""<!doctype html>
<html lang="en-GB">
<head>
  <meta charset="utf-8">
  <title>Redirecting…</title>
  <meta name="robots" content="noindex">
  <link rel="canonical" href="{SITE}{to_path}">
  <meta http-equiv="refresh" content="0; url={to_path}">
</head>
<body><p>This page has moved to <a href="{to_path}">{SITE}{to_path}</a>.</p></body>
</html>
"""


def build():
    written = []
    sitemap = []

    # Blog posts, newest first.
    posts = []
    for f in sorted((SRC / "posts").glob("*.html")):
        meta, body = read_source(f)
        posts.append((meta, body))
    posts.sort(key=lambda p: p[0]["date"], reverse=True)
    excerpts = json.loads((SRC / "posts" / "_excerpts.json").read_text(encoding="utf-8"))

    for i, (meta, body) in enumerate(posts):
        path = f"/news/{meta['slug']}/"
        newer = posts[i - 1][0] if i > 0 else None
        older = posts[i + 1][0] if i + 1 < len(posts) else None
        nav = '<nav class="post-nav" aria-label="More posts">'
        nav += f'<a class="post-nav__newer" href="/news/{newer["slug"]}/"><span>Newer Post</span>{esc(newer["title"])}</a>' if newer else "<span></span>"
        nav += f'<a class="post-nav__older" href="/news/{older["slug"]}/"><span>Older Post</span>{esc(older["title"])}</a>' if older else "<span></span>"
        nav += "</nav>"
        tags = f'<p class="post-tags">Tagged: {esc(", ".join(meta["tags"]))}</p>' if meta.get("tags") else ""
        banner_style = f' style="background-image:url(\'{meta["banner_local"]}\')"' if meta.get("banner_local") else ""
        content = f"""<article class="post">
<header class="banner banner--image"{banner_style}>
  <div class="banner__inner">
    <h1 class="banner__title">{esc(meta['title'])}</h1>
    <p class="banner__meta"><time datetime="{meta['date'][:10]}">{fmt_date(meta['date'])}</time></p>
  </div>
</header>
<div class="post__body">
{body}{tags}
</div>
{nav}
</article>"""
        pm = {"path": path, "title": meta["title"], "description": meta.get("description") or " ".join(excerpts.get(meta["slug"], []))[:300],
              "og_type": "article", "og_image": meta.get("banner_local") or "/assets/img/hero-seedling.jpg"}
        written.append(write(path, page(pm, content, path)))
        sitemap.append((path, meta["date"][:10]))

    # Blog index.
    items = []
    for meta, _ in posts:
        ex = "".join(f"<p>{esc(p)}</p>" for p in excerpts.get(meta["slug"], []))
        thumb = meta.get("banner_local", "").replace(".jpg", "-thumb.jpg")
        img = f'<a class="post-list__thumb" href="/news/{meta["slug"]}/" tabindex="-1" aria-hidden="true"><img src="{thumb}" alt="" loading="lazy"></a>' if thumb else ""
        items.append(f"""<li class="post-list__item">{img}
  <div class="post-list__text">
    <p class="post-list__date"><time datetime="{meta['date'][:10]}">{fmt_date(meta['date'], short=True)}</time></p>
    <h2 class="post-list__title"><a href="/news/{meta['slug']}/">{esc(meta['title'])}</a></h2>
    {ex}
  </div>
</li>""")
    blog_inner = '<ul class="post-list">\n' + "\n".join(items) + "\n</ul>"
    written.append(write("/news-blog/", page({"path": "/news-blog/", "title": "Blog",
                                               "description": "News and articles from Unai."},
                                              company_layout("Blog", blog_inner, "/news-blog/", banner=True), "/news-blog/")))
    sitemap.append(("/news-blog/", posts[0][0]["date"][:10]))

    # Pages.
    for f in sorted((SRC / "pages").glob("*.html")):
        meta, body = read_source(f)
        layout = meta.get("layout", "plain")
        if layout == "home":
            content = body
        elif layout == "company":
            content = company_layout(meta["title"], body, meta["path"], banner=meta.get("banner", False))
        else:
            content = plain_layout(meta["title"], body, banner=meta.get("banner", False))
        target = "/404.html" if meta["path"] == "/404.html" else meta["path"]
        written.append(write(target, page(meta, content, meta["path"])))
        if not meta.get("noindex"):
            sitemap.append((meta["path"], meta.get("updated", "")))

    # Old addresses that now live elsewhere.
    for old, new in {"/careers/": "/work-with-us/", "/press-contact/": "/contact/",
                     "/home/": "/", "/homepage/": "/", "/news/": "/news-blog/"}.items():
        written.append(write(old, redirect(old, new)))

    entries = "".join(
        f"  <url><loc>{SITE}{p}</loc>{f'<lastmod>{d}</lastmod>' if d else ''}</url>\n" for p, d in sorted(sitemap))
    written.append(write("/sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{entries}</urlset>\n'))
    written.append(write("/robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n"))

    for w in written:
        print(w.relative_to(ROOT))


if __name__ == "__main__":
    build()
