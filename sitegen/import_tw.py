#!/usr/bin/env python3
"""One-time import of the old single-file TiddlyWiki website into markdown pages (sitegen, D45).

  python sitegen/import_tw.py <index.html> --out <group wiki>/tiddlers/website --bib-out <group wiki>/tiddlers/bibtex
         --assets-from <website repo> --assets-to <group wiki>/files/site --assets-prefix files/site/
         [--link-map links.yaml] [--macros-out <group wiki>/tiddlers]

The website's pages live in the group wiki (Neo, 2026-11-26: personal wiki -> group wiki -> public); this moves the
old single-file site there once. Pages are tagged `public` so `stackctl site sync` copies them back to the website.

Reads the tiddler store of the TiddlyWiki file (read only), keeps the real pages, converts wikitext to markdown
(twmd), and writes Title.md + Title.md.meta like TiddlyWiki's own files: tags kept plus `public`; the menu tag
TableOfContents becomes `Website`; system tags and TiddlyWiki notes are left out (listed).
Citation tiddlers (bibtex-* fields, used by <<ref>> and <<showrefs>>) go to --bib-out/<key>.tid, where alt-TW
files bib entries, with the bibliographic fields only. --link-map rewrites link targets (a private PDF path -> its
DOI page). --assets-from/--assets-to copy the repo's images/ and pdfs/, and every reference to them in the pages
gets --assets-prefix, so the same path works in the group wiki and on the site. --macros-out also writes the old
site's own macro tiddler and its icons (question, problem, exercise, detail ...), so the pages look the same in
the group wiki's alt-TW and TiddlyWiki.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from content import parse_tags  # noqa: E402
from twmd import to_markdown  # noqa: E402

SKIP_TITLES = {"Import Bibtex", "Markdown-TiddlyWiki Macro Compatiblity Test", "Tutorial on tiddlywiki commands usage",
               "Contents", "TitlesWithNumbers.css", "rahul_N-N_TW_settings", "rahulkashyap411_githubIO_published",
               "TableOfContents", "Resources"}
DROP_TAGS = {"rahulkashyap411_githubIO_published", "published", "exported_PDF", "Archived_tiddlers"}
KEEP_FIELDS = ("caption", "list", "created", "modified", "description")
MACRO_TITLES = {"$:/rkashyap/macros"}          # the old site's own macros: question, problem, excercise, detail, date
BIB_KEEP = ("entry-type", "title", "author", "editor", "journal", "journaltitle", "booktitle", "year", "date", "month",
            "volume", "number", "issue", "pages", "publisher", "address", "edition", "school", "institution",
            "howpublished", "doi", "url", "eprint", "eprinttype", "archiveprefix", "primaryclass", "eprintclass", "isbn")


REF = re.compile(r"""<<ref\s+(?:"([^"]+)"|'([^']+)'|\[\[([^\]]+)\]\]|(\S+?))\s*>>""")
SHOWREFS = re.compile(r"<<showrefs(\s[^>]*)?>>")


def native_citations(md: str) -> str:
    """refnotes -> alt-TW's native citations (D55): <<ref K>> 'Author (Year)' = <<citep "K" n>>;
    <<showrefs title:"References">> = a heading + <<bibliography>> (this page's reference list)."""
    def key(m):
        k = next(g for g in m.groups() if g).strip()
        return '<<citep "%s" n>>' % (f"[[{k}]]" if re.search(r"[\s,]", k) else k)    # a title with spaces: [[...]]
    md = REF.sub(key, md)

    def refs(m):
        t = re.search(r"""title:\s*(?:"([^"]*)"|'([^']*)'|(\S+))""", m.group(1) or "")
        title = next((g for g in t.groups() if g), "").strip().rstrip(":") if t else ""
        return (f"\n\n## {title}\n\n" if title else "\n\n") + "<<bibliography>>\n\n"
    return SHOWREFS.sub(refs, md)


def one_line(v: str) -> str:
    return re.sub(r"\s+", " ", str(v)).strip()


def store(path: Path) -> list[dict]:
    raw = path.read_text(encoding="utf-8")
    out = []
    for m in re.finditer(r'<script class="tiddlywiki-tiddler-store" type="application/json">(.*?)</script>', raw, re.S):
        out += json.loads(m.group(1))
    if not out:                                   # TiddlyWiki before 5.2: <div title=...><pre>text</pre></div>
        for m in re.finditer(r'<div ([^>]*title="[^"]*"[^>]*)>\s*<pre>(.*?)</pre>\s*</div>', raw, re.S):
            fields = {k: html.unescape(v) for k, v in re.findall(r'([\w.-]+)="([^"]*)"', m.group(1))}
            fields["text"] = html.unescape(m.group(2))
            out.append(fields)
    return out


def tw_list(items: list[str]) -> str:
    return " ".join(f"[[{t}]]" if " " in t else t for t in items)


def safe_name(title: str) -> str:
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", title).strip() or "page"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html")
    ap.add_argument("--out", default="content")
    ap.add_argument("--assets-from", help="folder with images/ and pdfs/ to copy")
    ap.add_argument("--assets-to", help="where images/ and pdfs/ go (default: beside --out)")
    ap.add_argument("--assets-prefix", default="", help="prefix for images/... and pdfs/... references in the pages")
    ap.add_argument("--bib-out", help="folder for the citation tiddlers (default: <out>/bibtex)")
    ap.add_argument("--macros-out", help="write the site's macro tiddler and icons into this tiddlers folder")
    ap.add_argument("--link-map", help="YAML {old link target: new target}, applied to the page text")
    a = ap.parse_args(argv)
    link_map = {}
    if a.link_map:
        import yaml
        link_map = yaml.safe_load(Path(a.link_map).read_text(encoding="utf-8")) or {}
    rewritten = []
    tids = store(Path(a.html))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    bib_out = Path(a.bib_out) if a.bib_out else out / "bibtex"
    prefix = a.assets_prefix
    pages = {t["title"]: t for t in tids if not t["title"].startswith("$:/")}
    has_children = {tag for t in pages.values() for tag in parse_tags(t.get("tags", ""))}
    written, skipped, cites = [], [], []
    for title, t in sorted(pages.items()):
        text = t.get("text", "")
        if title in SKIP_TITLES:
            skipped.append(f"{title} (TiddlyWiki note or setting)")
            continue
        if any(k.startswith("bibtex-") for k in t):
            fields = {"title": title}
            fields.update({f"bibtex-{k}": one_line(t[f"bibtex-{k}"]) for k in BIB_KEEP if t.get(f"bibtex-{k}")})
            fields["type"] = "text/vnd.tiddlywiki"
            bib_out.mkdir(parents=True, exist_ok=True)
            (bib_out / f"{safe_name(title)}.tid").write_text(
                "".join(f"{k}: {v}\n" for k, v in fields.items()) + "\n", encoding="utf-8")
            cites.append(title)
            continue
        if not text.strip() and title not in has_children:
            skipped.append(f"{title} (empty)")
            continue
        tags = [("Website" if g == "TableOfContents" else g) for g in parse_tags(t.get("tags", ""))
                if not g.startswith("$:/") and g not in DROP_TAGS]
        tags.append("public")
        ttype = t.get("type", "") or "text/vnd.tiddlywiki"
        md = text if ttype in ("text/markdown", "text/x-markdown") else to_markdown(text)
        md = native_citations(md)
        if prefix:          # images/x.png, ./pdfs/cv.pdf -> files/site/images/x.png (not inside web addresses)
            md = re.sub(r"(?<![\w/.:-])(?:\./)?(images|pdfs)/", lambda m: prefix + m.group(1) + "/", md)
        for old, new in link_map.items():
            if old in md:
                md = md.replace(f"]({old})", f"]({new})")
                rewritten.append(f"{title}: {old} -> {new}")
        meta = [f"title: {title}", f"tags: {tw_list(tags)}", "type: text/markdown"]
        meta += [f"{k}: {t[k]}" for k in KEEP_FIELDS if t.get(k)]
        meta.append("source: rahulkashyap-phy.github.io (imported, website version)")
        name = safe_name(title)
        (out / f"{name}.md").write_text(md, encoding="utf-8")
        (out / f"{name}.md.meta").write_text("\n".join(meta) + "\n", encoding="utf-8")
        written.append(title)
    if a.assets_from:
        dest_root = Path(a.assets_to) if a.assets_to else out.parent
        for folder in ("images", "pdfs"):
            src = Path(a.assets_from) / folder
            if src.is_dir():
                dst = dest_root / folder
                if dst.exists():
                    shutil.rmtree(dst)
                shutil.copytree(src, dst)
    if a.macros_out:
        mdir = Path(a.macros_out)
        for t in tids:
            if t["title"] in MACRO_TITLES or t["title"].startswith("$:/rkashyap/images/"):
                fields = {k: one_line(v) for k, v in t.items() if k != "text" and v not in (None, "")}
                (mdir / f"{safe_name(t['title'])}.tid").write_text(
                    "".join(f"{k}: {v}\n" for k, v in fields.items()) + "\n" + t.get("text", ""), encoding="utf-8")
                written.append(t["title"])
    print(f"imported {len(written)} tiddlers into {out}/ (and macros), {len(cites)} citations into {bib_out}/; "
          f"rewrote {len(rewritten)} links; left out {len(skipped)}:")
    for r in rewritten:
        print("  ~ " + r)
    for s in skipped:
        print("  - " + s)
    return 0


if __name__ == "__main__":
    sys.exit(main())
