"""Read a folder of TiddlyWiki tiddler files the way TiddlyWiki does (sitegen, D45).

  Title.md + Title.md.meta   markdown, fields in the .meta file ("key: value" lines; no front matter)
  Title.tid                  fields, a blank line, then the text (wikitext unless a type field says otherwise)

Wikitext pages are converted to markdown on load (twmd), so everything after this works on markdown only.
"""
from __future__ import annotations

import html
import re
from dataclasses import dataclass, field
from pathlib import Path

from twmd import to_markdown

MARKDOWN_TYPES = {"text/markdown", "text/x-markdown"}


def parse_tags(s: str) -> list[str]:
    """TiddlyWiki's list syntax: [[two words]] one three."""
    return [a or b for a, b in re.findall(r"\[\[([^\]]+)\]\]|(\S+)", s or "")]


def _fields(lines: list[str]) -> dict[str, str]:
    out: dict[str, str] = {}
    for ln in lines:
        if ":" in ln:
            k, v = ln.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def slugify(title: str) -> str:
    s = re.sub(r"[^\w]+", "-", title.lower(), flags=re.U).strip("-")
    return s or "page"


@dataclass
class Page:
    title: str
    text: str                       # markdown
    fields: dict = field(default_factory=dict)
    source: str = ""                # file name, for reports
    slug: str = ""

    @property
    def tags(self) -> list[str]:
        return parse_tags(self.fields.get("tags", ""))

    @property
    def caption(self) -> str:
        return html.unescape(self.fields.get("caption") or self.title)     # captions may hold entities (&copy;)

    def list_field(self, name: str = "list") -> list[str]:
        return parse_tags(self.fields.get(name, ""))


def read_file(path: Path) -> Page | None:
    if path.suffix == ".md":
        meta = path.with_name(path.name + ".meta")
        fields = _fields(meta.read_text(encoding="utf-8").splitlines()) if meta.exists() else {}
        fields.setdefault("type", "text/markdown")
        text = path.read_text(encoding="utf-8")
    elif path.suffix == ".tid":
        raw = path.read_text(encoding="utf-8").replace("\r\n", "\n")
        head, _, text = raw.partition("\n\n")
        fields = _fields(head.splitlines())
    else:
        return None
    title = fields.get("title") or path.stem
    if title.startswith("$:/"):
        return None
    if fields.get("type", "text/vnd.tiddlywiki") not in MARKDOWN_TYPES:
        text = to_markdown(text)
    return Page(title=title, text=text, fields=fields, source=path.name)


def load(folder: Path) -> dict[str, Page]:
    pages: dict[str, Page] = {}
    for p in sorted(folder.rglob("*")):
        if p.is_file() and p.suffix in (".md", ".tid"):
            pg = read_file(p)
            if pg and pg.fields.get("draft", "").lower() not in ("yes", "true"):
                pages[pg.title] = pg
    used: set[str] = set()
    for pg in pages.values():                     # stable, unique file names
        s = slugify(pg.title)
        n, base = 2, s
        while s in used or s in ("index", "404"):
            s, n = f"{base}-{n}", n + 1
        used.add(s)
        pg.slug = s
    return pages
