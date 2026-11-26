#!/usr/bin/env python3
"""sitegen: the public website from markdown pages (D45). The same builder runs in GitHub Actions and, as a demo,
in the collab stack's `website` container.

  python sitegen/build.py build [--out _site]        content/ + site.yaml -> _site/ (static HTML)
  python sitegen/build.py serve [--host H] [--port P] build, serve _site/, rebuild when a file changes
  python sitegen/build.py check                       build, then check every link and image resolves

Run from the site folder (the one holding site.yaml and content/).
"""
from __future__ import annotations

import argparse
import functools
import html
import http.server
import json
import os
import shutil
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import yaml  # noqa: E402

from content import load  # noqa: E402
from markup import Renderer, Report  # noqa: E402

# Seven looks (layout x colours), each with light and dark; site.yaml appearance: chooses the default and the offer.
LOOKS = {"profile": "Profile", "observatory": "Observatory", "campus": "Campus", "furo": "Furo", "paper": "Paper",
         "classic": "Classic", "minimal": "Minimal"}


class Site:
    def __init__(self, root: Path):
        self.root = root
        self.cfg = yaml.safe_load((root / "site.yaml").read_text(encoding="utf-8")) or {}
        loaded = load(root / self.cfg.get("content", "content"))
        # bib entries are the citations' data, not pages (alt-TW files them under tiddlers/bibtex/)
        self.refs = {t: p.fields for t, p in loaded.items() if p.fields.get("bibtex-entry-type")}
        self.pages = {t: p for t, p in loaded.items() if t not in self.refs}
        self.report = Report()
        self.renderer = Renderer(self)

    @staticmethod
    def hidden(page) -> bool:
        """A menu root (stackctl site sync marks it): its list orders the menu; no page of its own."""
        return page.fields.get("site-hidden", "").lower() in ("yes", "true")

    # ------------------------------------------------------------------ helpers for markup
    def href(self, page) -> str:
        return "index.html" if page.title == self.cfg.get("home") else f"{page.slug}.html"

    def asset(self, src: str) -> str:
        return src.lstrip("/") if not src.startswith(("http:", "https:", "data:")) else src

    def children(self, tag: str) -> list:
        kids = [p for p in self.pages.values() if tag in p.tags]
        parent = self.pages.get(tag)
        order = parent.list_field() if parent else []
        for sec in self.cfg.get("nav", []):                 # site.yaml nav: order: [...] for a tag with no page
            if sec.get("tag") == tag and sec.get("order"):
                order = list(sec["order"]) + order
        rank = {t: i for i, t in enumerate(order)}
        return sorted(kids, key=lambda p: (rank.get(p.title, len(rank)), p.caption.lower()))

    def tree_html(self, tag: str, depth: int, current=None, expandable=True, _seen=()) -> str:
        kids = [k for k in self.children(tag) if k.title not in _seen and k.title != tag]    # About tagged About
        if not kids or depth <= 0:
            return ""
        items = []
        for k in kids:
            sub = self.tree_html(k.title, depth - 1, current, expandable, _seen + (tag,))
            cls = ' class="current"' if current is not None and k.title == current.title else ""
            a = f'<a href="{self.href(k)}"{cls}>{html.escape(k.caption)}</a>'
            if sub and expandable:
                is_open = current is not None and (k.title == current.title or f'>{html.escape(current.caption)}<' in sub)
                items.append(f'<li><details{" open" if is_open else ""}><summary>{a}</summary>{sub}</details></li>')
            else:
                items.append(f"<li>{a}{sub}</li>")
        return "<ul>" + "".join(items) + "</ul>"

    # ------------------------------------------------------------------ navigation
    def nav_html(self, current) -> str:
        parts, reached = [], set()
        for sec in self.cfg.get("nav", []):
            body = ""
            if sec.get("tag"):
                body = self.tree_html(sec["tag"], int(sec.get("depth", 3)), current)
                stack = [sec["tag"]]
                while stack:                                     # every page this caption reaches
                    t = stack.pop()
                    for k in self.children(t):
                        if k.title not in reached:
                            reached.add(k.title)
                            stack.append(k.title)
            elif sec.get("titles"):
                items = [self.pages[t] for t in sec["titles"] if t in self.pages]
                reached.update(p.title for p in items)
                body = "<ul>" + "".join(f'<li><a href="{self.href(p)}"{" class=current" if current and p.title == current.title else ""}>'
                                        f"{html.escape(p.caption)}</a></li>" for p in items) + "</ul>"
            parts.append(f'<p class="sg-caption">{html.escape(sec.get("caption", ""))}</p>{body}')
        if self.cfg.get("more", True):
            nav_tags = {s.get("tag") for s in self.cfg.get("nav", [])}
            rest = sorted((p for p in self.pages.values() if p.title not in reached and p.title not in nav_tags
                           and p.title != self.cfg.get("home")), key=lambda p: p.caption.lower())
            if rest:
                parts.append('<details class="sg-more"><summary class="sg-caption">More pages</summary><ul>' +
                             "".join(f'<li><a href="{self.href(p)}">{html.escape(p.caption)}</a></li>' for p in rest) +
                             "</ul></details>")
        return "".join(parts)

    def profile_html(self) -> str:
        """site.yaml profile: the card the Profile look shows beside the page (and the mastheads' strap line)."""
        pr = self.cfg.get("profile") or {}
        if not pr:
            return ""
        photo = (f'<img class="sg-photo" src="{html.escape(self.asset(pr["photo"]))}" alt="{html.escape(pr.get("name", ""))}">'
                 if pr.get("photo") else "")
        lines = "".join(f"<li>{html.escape(x)}</li>" for x in pr.get("lines", []))
        email = (f'<li><a href="mailto:{html.escape(pr["email"])}">{html.escape(pr["email"])}</a></li>' if pr.get("email") else "")
        links = "".join(f'<li><a class="external" href="{html.escape(l["url"])}">{html.escape(l["label"])}</a></li>'
                        for l in pr.get("links", []))
        path = f'<p class="sg-path">{html.escape(pr["path"])}</p>' if pr.get("path") else ""
        return (f'<div class="sg-profile">{photo}<p class="sg-name">{html.escape(pr.get("name", ""))}</p>'
                f'<ul class="sg-lines">{lines}{email}</ul>{path}<ul class="sg-links">{links}</ul></div>')

    def topnav_html(self) -> str:
        """Top-level entries for the Minimal look's menu bar."""
        out = []
        for sec in self.cfg.get("nav", []):
            for k in (self.children(sec["tag"]) if sec.get("tag") else
                      [self.pages[t] for t in sec.get("titles", []) if t in self.pages]):
                out.append(f'<a href="{self.href(k)}">{html.escape(k.caption)}</a>')
        return "".join(out)

    # ------------------------------------------------------------------ build
    def page_html(self, page, body: str, toc: list) -> str:
        cfg = self.cfg
        ap = cfg.get("appearance", {})
        offer = [x for x in ap.get("offer", list(LOOKS)) if x in LOOKS]
        default = ap.get("default", "profile")
        look_select = ("" if len(offer) < 2 else
                       '<label class="sg-look"><span>Look</span><select id="sg-look" aria-label="Appearance">' +
                       "".join(f'<option value="{k}">{LOOKS[k]}</option>' for k in offer) + "</select></label>")
        toc_html = ("" if len(toc) < 2 else '<p class="sg-caption">On this page</p><ul>' +
                    "".join(f'<li class="l{lv}"><a href="#{hid}">{html.escape(t)}</a></li>' for lv, hid, t in toc) + "</ul>")
        tags = [t for t in page.tags if t in self.pages and t not in ("public", page.title) and not self.hidden(self.pages[t])]
        tag_html = ('<p class="sg-tags">' + "".join(f'<a href="{self.href(self.pages[t])}">{html.escape(self.pages[t].caption)}</a>' for t in tags) + "</p>") if tags else ""
        macros = json.dumps(cfg.get("math_macros", {}))
        title = html.escape(page.caption)
        site_title = html.escape(cfg.get("title", "Site"))
        home = page.title == cfg.get("home")
        # old TiddlyWiki addresses (…github.io/#Page%20Title) land on the home page: send them to the page's new address
        redirect = ("<script>window.SG_PAGES=" + json.dumps({p.title: self.href(p) for p in self.pages.values() if not self.hidden(p)}) + ";</script>"
                    if home else "")
        hero = (f'<div class="sg-hero"><p class="sg-hero-title">{site_title}</p>'
                f'<p class="sg-hero-sub">{html.escape(cfg.get("subtitle", ""))}</p></div>')
        return f"""<!doctype html>
<html lang="{cfg.get('lang', 'en')}" data-look="{default}" data-theme="{ap.get('theme', 'auto')}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · {site_title}</title>
<link rel="stylesheet" href="static/katex/katex.min.css">
<link rel="stylesheet" href="static/site.css">
<script>try{{var q=new URLSearchParams(location.search);if(q.get("look"))localStorage.setItem("sg-look",q.get("look"));if(q.get("theme"))localStorage.setItem("sg-theme",q.get("theme"))}}catch(e){{}}try{{var l=localStorage.getItem("sg-look"),t=localStorage.getItem("sg-theme");if(l&&{json.dumps(offer)}.indexOf(l)>=0)document.documentElement.dataset.look=l;if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
</head>
<body class="{'sg-home' if home else 'sg-inner'}">
<input type="checkbox" id="sg-nav-toggle" class="sg-toggle" aria-hidden="true">
<header class="sg-header">
  <label for="sg-nav-toggle" class="sg-burger" title="Menu">☰</label>
  <a class="sg-brand" href="index.html">{site_title}<small>{html.escape(cfg.get('subtitle', ''))}</small></a>
  <nav class="sg-topnav">{self.topnav_html()}</nav>
  <div class="sg-controls">{look_select}<button id="sg-theme" type="button" title="Light / dark / auto">◐</button></div>
</header>
{hero}
<div class="sg-layout">
  <aside class="sg-nav">{self.profile_html()}<div class="sg-tree">{self.nav_html(page)}</div></aside>
  <main class="sg-main">
    <article class="sg-article"><h1>{title}</h1>{tag_html}{body}</article>
    <footer class="sg-footer">{cfg.get('footer', '')}</footer>
  </main>
  <aside class="sg-toc">{toc_html}</aside>
</div>
<script>window.SG_MATH_MACROS={macros};</script>{redirect}
<script defer src="static/katex/katex.min.js"></script>
<script defer src="static/katex/auto-render.min.js"></script>
<script defer src="static/site.js"></script>
</body>
</html>
"""

    def build(self, out: Path) -> list[str]:
        if out.exists():
            shutil.rmtree(out)
        out.mkdir(parents=True)
        shutil.copytree(HERE / "static", out / "static")
        for folder in self.cfg.get("copy", []):
            src = self.root / folder
            if src.is_dir():
                shutil.copytree(src, out / folder)
        home = self.cfg.get("home")
        for page in self.pages.values():
            if self.hidden(page):                     # a menu root: its list orders the nav
                continue
            body, toc = self.renderer.render(page)
            (out / Path(self.href(page)).name).write_text(self.page_html(page, body, toc), encoding="utf-8")
        if home not in self.pages:
            first = sorted(self.pages.values(), key=lambda p: p.caption.lower())
            if first:
                body, toc = self.renderer.render(first[0])
                (out / "index.html").write_text(self.page_html(first[0], body, toc), encoding="utf-8")
        from content import Page
        nf = Page(title="Page not found", text="This page is not on the site. Start from the [[%s]] page." % home)
        body, toc = self.renderer.render(nf)
        (out / "404.html").write_text(self.page_html(nf, body, toc), encoding="utf-8")
        (out / ".nojekyll").write_text("", encoding="utf-8")
        return [f"{len(self.pages)} pages -> {out}"] + self.report.lines()


def check(out: Path) -> list[str]:
    """Every local href/src in _site points at a file that exists."""
    import re
    bad = []
    for f in sorted(out.glob("*.html")):
        for ref in re.findall(r'(?:href|src)="([^"#?]+)', f.read_text(encoding="utf-8")):
            if re.match(r"(https?:|mailto:|data:|//)", ref):
                continue
            if not (out / ref).exists():
                bad.append(f"{f.name}: {ref}")
    return bad


def snapshot(root: Path) -> float:
    paths = [root / "site.yaml", HERE] + [root / c for c in ("content",)]
    m = 0.0
    for p in paths:
        for f in ([p] if p.is_file() else p.rglob("*")):
            try:
                m = max(m, f.stat().st_mtime)
            except OSError:
                pass
    return m


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--out", default="_site")
    s = sub.add_parser("serve")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=7190)
    s.add_argument("--out", default="_site")
    sub.add_parser("check").add_argument("--out", default="_site")
    a = ap.parse_args(argv)
    root = Path.cwd()
    out = (root / a.out).resolve()

    def do_build():
        t0 = time.time()
        for line in Site(root).build(out):
            print(line, flush=True)
        print(f"built in {time.time() - t0:.1f} s", flush=True)

    do_build()
    if a.cmd == "check":
        bad = check(out)
        print("links and images: all resolve" if not bad else f"{len(bad)} broken:\n  " + "\n  ".join(bad[:50]))
        return 1 if bad else 0
    if a.cmd == "serve":
        def watch():
            last = snapshot(root)
            while True:
                time.sleep(1.5)
                now = snapshot(root)
                if now != last:
                    last = now
                    try:
                        do_build()
                    except Exception as e:  # noqa: BLE001  (keep serving the last good build)
                        print(f"build failed: {e}", flush=True)
        threading.Thread(target=watch, daemon=True).start()
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(out))
        os.chdir(out.parent)
        with http.server.ThreadingHTTPServer((a.host, a.port), handler) as httpd:
            print(f"serving http://{a.host}:{a.port}/ (rebuilds on change)", flush=True)
            httpd.serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
