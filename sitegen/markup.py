"""One page's markdown -> HTML, with the TiddlyWiki pieces the site needs (sitegen, D45).

Order: transclusions are expanded first (the included text is rendered in place), then code, maths, links, images
and macros are put aside as placeholders, markdown-it renders the rest, and the placeholders come back as HTML.
Anything the site doesn't support yet is shown as a small grey marker and counted in the build report.
"""
from __future__ import annotations

import html
import re
import urllib.parse
from collections import Counter

from markdown_it import MarkdownIt
from mdit_py_plugins.deflist import deflist_plugin
from mdit_py_plugins.footnote import footnote_plugin

from twmd import _inline as tw_inline

MD = (MarkdownIt("commonmark", {"html": True, "typographer": False}).enable(["table", "strikethrough"])
      .use(deflist_plugin).use(footnote_plugin))
# bare web addresses become links (markdown-it's linkify needs linkify-it-py, which alt-TW's pins don't have)
BARE_URL = re.compile(r"(?<![\w\"'=(<\]/])(https?://[^\s<>\"')\]]+[^\s<>\"')\].,;:!?])")

MAX_DEPTH = 6


class Report:
    def __init__(self):
        self.unsupported: Counter = Counter()        # (macro, page)
        self.missing_links: Counter = Counter()      # (target, page)
        self.missing_transclusions: Counter = Counter()
        self.missing_refs: Counter = Counter()       # (key, page): cited, but no bib entry on the site
        self.missing_files: Counter = Counter()      # (path, page): a link or image to a file the site doesn't have

    def lines(self) -> list[str]:
        out = []
        by_macro: Counter = Counter()
        for (m, _), n in self.unsupported.items():
            by_macro[m] += n
        if by_macro:
            out.append("not supported yet (shown as grey markers): " + ", ".join(f"<<{m}>> ×{n}" for m, n in by_macro.most_common()))
        if self.missing_links:
            out.append(f"links to pages not on the site (shown as plain text): {sum(self.missing_links.values())} — "
                       + ", ".join(sorted({t for t, _ in self.missing_links}))[:600])
        if self.missing_transclusions:
            out.append("transclusions of pages not on the site: " + ", ".join(sorted({t for t, _ in self.missing_transclusions})))
        if self.missing_refs:
            out.append("citations without a bib entry (shown as the key): " + ", ".join(sorted({k for k, _ in self.missing_refs})))
        if self.missing_files:
            out.append("links to files the site doesn't have (shown as plain text): "
                       + ", ".join(sorted({f for f, _ in self.missing_files}))[:600])
        return out


# ----------------------------------------------------------------------------- citations
_ACCENTS = {'"': "\u0308", "'": "\u0301", "`": "\u0300", "^": "\u0302", "~": "\u0303", "c": "\u0327", "=": "\u0304",
            ".": "\u0307", "u": "\u0306", "v": "\u030c", "H": "\u030b"}


# <<name args>>: an argument in """...""", "...", '...' or [[...]] may hold >> (e.g. a citation in a caption)
MACRO_CALL = re.compile(r"<<([\w.-]+)(\s(?:\"\"\"[\s\S]*?\"\"\"|\"[^\"]*\"|'[^']*'|\[\[[^\]]*\]\]|[^\"'>]|>(?!>))*?)?>>")

VIDEO_SRC = re.compile(r'(<iframe\b[^>]*?\ssrc=")https?://(?:www\.|m\.)?(?:youtube\.com/watch\?(?:[^"]*?&(?:amp;)?)?v=|youtu\.be/)'
                       r'([\w-]{11})[^"]*(")', re.I)


def video_src(text: str) -> str:
    """YouTube refuses to show a watch?v= or youtu.be address inside a page (a blank box): use /embed/ instead."""
    text = VIDEO_SRC.sub(lambda m: f"{m.group(1)}https://www.youtube.com/embed/{m.group(2)}{m.group(3)}", text)
    return re.sub(r'<iframe\b(?![^>]*\breferrerpolicy=)([^>]*\ssrc="https://www\.youtube(?:-nocookie)?\.com/embed/)',
                  r'<iframe referrerpolicy="strict-origin-when-cross-origin"\1', text, flags=re.I)


def latex_text(s: str) -> str:
    """Bib field -> plain text: accents ({\\"u}, \\'e), escapes (\\&), braces dropped."""
    import unicodedata
    s = s or ""
    s = re.sub(r"\\([\"'`^~=.]|[cuvH](?=[\s{]))\s*\{?([A-Za-z])\}?",
               lambda m: unicodedata.normalize("NFC", m.group(2) + _ACCENTS[m.group(1)]), s)
    s = re.sub(r"\\([&%$#_])", r"\1", s).replace("--", "–")
    return re.sub(r"\s+", " ", s.replace("{", "").replace("}", "")).strip()


def authors_of(f: dict) -> list[str]:
    raw = f.get("bibtex-author") or f.get("bibtex-editor") or ""
    return [latex_text(a) for a in re.split(r"\s+and\s+", raw) if a.strip()]


def surname(author: str) -> str:
    if "," in author:
        return author.split(",")[0].strip()
    return author.split()[-1] if author.split() else author


def year_of(f: dict) -> str:
    y = (f.get("bibtex-year") or f.get("bibtex-date") or "").strip()
    return y[:4] if y else "n.d."


def cite_text(f: dict, narrative: bool, pages: str = "") -> str:
    au = authors_of(f)
    names = [surname(a) for a in au]
    if not names or names[0].lower() in ("others", "et al."):
        who = latex_text(f.get("bibtex-title", ""))[:40]
    elif len(names) == 1 or names[1].lower() in ("others", "et al."):
        who = names[0] + (" et al." if len(names) > 1 else "")
    elif len(names) == 2:
        who = f"{names[0]} and {names[1]}"
    else:
        who = f"{names[0]} et al."
    y = year_of(f)
    if narrative:
        return f"{who} ({y}" + (f", p. {pages}" if pages else "") + ")"
    return f"{who}, {y}" + (f", p. {pages}" if pages else "") if pages else f"{who} {y}"


def ref_links(f: dict) -> list[tuple[str, str]]:
    out = []
    doi = (f.get("bibtex-doi") or "").strip()
    if doi:
        out.append(("DOI", "https://doi.org/" + re.sub(r"^https?://(dx\.)?doi\.org/", "", doi)))
    kind = (f.get("bibtex-eprinttype") or f.get("bibtex-archiveprefix") or "").lower()
    ep = (f.get("bibtex-eprint") or "").strip()
    if ep and (kind == "arxiv" or re.match(r"^\d{4}\.\d{4,5}", ep)):
        out.append(("arXiv", "https://arxiv.org/abs/" + ep))
    url = (f.get("bibtex-url") or "").strip()
    if url and not any(url == u or "doi.org/" in url and doi for _, u in out):
        out.append(("link", url))
    return out


def reference_html(key: str, f: dict) -> str:
    """Author–year, as alt-TW's reference list (citations.py): Authors (Year). Title. *Journal* **vol**(no), pages."""
    au = authors_of(f)
    if len(au) > 10:
        au = au[:10] + ["et al."]
    who = "; ".join(au)
    typ = (f.get("bibtex-entry-type") or "").lower()
    title = latex_text(f.get("bibtex-title") or key)
    journal = latex_text(f.get("bibtex-journal") or f.get("bibtex-journaltitle") or "")
    booktitle = latex_text(f.get("bibtex-booktitle") or "")
    publisher = latex_text(f.get("bibtex-publisher") or "")
    vol, num, pages = (latex_text(f.get(k, "")) for k in ("bibtex-volume", "bibtex-number", "bibtex-pages"))
    parts = [html.escape(who) + " " if who else "", f"({html.escape(year_of(f))}). "]
    if typ in ("book", "mvbook") and not journal:
        parts.append(f"<i>{html.escape(title)}</i>. ")
        if f.get("bibtex-edition"):
            parts.append(html.escape(latex_text(f["bibtex-edition"])) + " ed. ")
        if publisher:
            parts.append(html.escape(publisher) + ". ")
    else:
        parts.append(html.escape(title) + ". ")
        if journal:
            parts.append(f"<i>{html.escape(journal)}</i>" + (f" <b>{html.escape(vol)}</b>" if vol else "")
                         + (f"({html.escape(num)})" if vol and num else "") + (f", {html.escape(pages)}" if pages else "") + ". ")
        elif booktitle:
            parts.append(f"In <i>{html.escape(booktitle)}</i>" + (f" (pp. {html.escape(pages)})" if pages else "") + ". ")
            if publisher:
                parts.append(html.escape(publisher) + ". ")
        elif typ in ("phdthesis", "mastersthesis", "thesis"):
            school = latex_text(f.get("bibtex-school") or f.get("bibtex-institution") or "")
            parts.append(("PhD thesis" if typ == "phdthesis" else "Thesis") + (f", {html.escape(school)}" if school else "") + ". ")
        elif publisher:
            parts.append(html.escape(publisher) + ". ")
    links = " ".join(f'<a class="external" href="{html.escape(u)}">{n}</a>' for n, u in ref_links(f))
    return f'<li id="ref-{_slug(key)}">{"".join(parts)}<span class="sg-ref-links">{links}</span></li>'


def _slug(s: str) -> str:
    return re.sub(r"[^\w-]+", "-", s).strip("-")


CITE_RE = re.compile(r"<<(citep|ref)\s+([^>]*?)>>", re.S)


def cite_args(args: str) -> tuple[str, str, str]:
    """<<citep …>> / <<ref …>> arguments -> (keys, type, pages). Lenient where TiddlyWiki is strict: an unquoted
    Key:2013 (which TiddlyWiki reads as a named parameter) and an unquoted [[two words]] both stay one key."""
    pos, named = parse_args(args)
    unknown = [f"{k}:{v}" for k, v in named.items() if k not in ("keys", "type", "pages", "tid")]
    bracket = re.match(r"\s*\[\[([^\]]+)\]\]", args or "")
    if named.get("keys") or named.get("tid"):
        raw, rest = named.get("keys") or named["tid"], pos
    elif bracket:
        raw, rest = "[[" + bracket.group(1) + "]]", pos[1:]
    elif unknown:
        raw, rest = " ".join(unknown), pos
    else:
        raw, rest = (pos[0] if pos else ""), pos[1:]
    typ = named.get("type") or (rest[0] if rest else "p")
    pages = named.get("pages") or (rest[1] if len(rest) > 1 else "")
    return raw, typ.lower(), pages


def cited_keys(text: str) -> list[str]:
    """Keys in order of first citation (alt-TW mdexport.cited_keys): <<citep "K1 K2" n>>, <<ref K>>."""
    out = []
    for m in CITE_RE.finditer(text or ""):
        raw = cite_args(m.group(2))[0]
        for k in split_keys(raw):
            if k not in out:
                out.append(k)
    return out


def split_keys(raw: str) -> list[str]:
    """'K1 K2', 'K1, K2' or '[[Poisson and Will 2014]] K3' (TiddlyWiki list syntax keeps a title with spaces whole)."""
    return [(a or b).strip().strip(",") for a, b in re.findall(r"\[\[([^\]]+)\]\]|([^\s,]+)", raw or "") if (a or b).strip(",")]


# ----------------------------------------------------------------------------- macro arguments
_ARG = re.compile(r'(?:(\w[\w-]*):)?(?:"""(.*?)"""|"([^"]*)"|\'([^\']*)\'|\[\[([^\]]*)\]\]|([^\s"\'\]]+))', re.S)


def parse_args(s: str) -> tuple[list[str], dict[str, str]]:
    pos, named = [], {}
    for m in _ARG.finditer(s or ""):
        name = m.group(1)
        val = next((g for g in m.groups()[1:] if g is not None), "")
        if name:
            named[name] = val
        else:
            pos.append(val)
    return pos, named


class Renderer:
    def __init__(self, site):
        self.site = site                  # build.Site: pages, report, tree(), href()

    # ------------------------------------------------------------------ transclusion
    def expand(self, text: str, page, depth: int = 0, seen: tuple = ()) -> str:
        def field_of(pg, name):
            if name == "title":
                return pg.title
            return pg.text if name == "text" else pg.fields.get(name, "")

        def sub(m):
            body = m.group(1).strip()
            target, _, template = body.partition("||")
            target, _, fld = target.partition("!!")
            target = target.strip() or page.title
            tp = self.site.pages.get(target)
            if tp is None:
                self.site.report.missing_transclusions[(target, page.title)] += 1
                return f'<span class="sg-missing" title="not on the site">{html.escape(target)}</span>'
            if fld:
                return field_of(tp, fld.strip())
            if template.strip():
                tpl = self.site.pages.get(template.strip())
                if tpl is None:
                    self.site.report.missing_transclusions[(template.strip(), page.title)] += 1
                    return ""
                src = re.sub(r"\{\{!!(\w[\w-]*)\}\}", lambda mm: field_of(tp, mm.group(1)), tpl.text)
                src = src.replace("<<currentTiddler>>", tp.title)
            else:
                src = tp.text
            if depth >= MAX_DEPTH or tp.title in seen:
                return f'<span class="sg-missing" title="transclusion loop">{html.escape(tp.title)}</span>'
            return self.expand(src, tp, depth + 1, seen + (tp.title,))

        return re.sub(r"\{\{(?!\{)(.+?)\}\}", sub, text)

    # ------------------------------------------------------------------ the page
    def render(self, page) -> tuple[str, list[tuple[int, str, str]]]:
        text = self.expand(page.text, page, 0, (page.title,))
        self._page_text = text
        body = self.fragment(text, page)
        keys = cited_keys(text)
        if keys and not re.search(r"<<(bibliography|showrefs)\b", text):       # alt-TW's References section
            body += "<h2>References</h2>" + self.reflist(keys, page)
        body = self.check_files(body, page)
        return self.headings(body)

    def fragment(self, text: str, page) -> str:
        """Markdown (+ the TiddlyWiki pieces) -> HTML; used for a page and for text inside a macro."""
        text = video_src(text)
        keep: list[str] = []
        blocks: set[int] = set()
        self._fid = getattr(self, "_fid", 0) + 1          # each pass has its own placeholders: a macro's text may
        tag = f"SGPH{self._fid}N"                           # still hold the outer pass's (maths, code)

        def ph(htmltext: str, block: bool = False) -> str:
            keep.append(htmltext)
            if block:
                blocks.add(len(keep) - 1)
            return f"{tag}{len(keep) - 1}X"

        # code first: nothing inside it is touched
        text = re.sub(r"(?ms)^```.*?^```[ \t]*$", lambda m: ph(MD.render(m.group(0)), True), text)
        text = re.sub(r"`[^`\n]+`", lambda m: ph(MD.renderInline(m.group(0))), text)

        # maths, as TiddlyWiki's KaTeX reads it: $$ pairs are taken strictly left to right (a line that starts with $$
        # may be closing the pair before it), and a pair with a line break inside is display maths. A pair alone on
        # its line(s) is a display block of its own ("$$...$$." keeps its full stop); other pairs, and $...$, are inline.
        def dollars(m):
            src, inner, punct = m.string, m.group(1), m.group(2) or ""
            ls = src.rfind("\n", 0, m.start()) + 1
            le = src.find("\n", m.end())
            alone = not src[ls:m.start()].strip() and not src[m.end():len(src) if le < 0 else le].strip()
            if alone:
                tex = html.unescape(inner.strip()) + (r"\," + punct.strip() if punct else "")
                return "\n\n" + ph('<div class="math display">\\[' + html.escape(tex) + "\\]</div>", True) + "\n\n"
            if "\n" in inner.strip(" \t"):
                return ph('<span class="math display">\\[' + html.escape(html.unescape(inner.strip())) + "\\]</span>") + punct
            return ph('<span class="math">\\(' + html.escape(html.unescape(inner)) + "\\)</span>") + punct
        text = re.sub(r"\$\$((?:(?!\$\$).)+?)\$\$([ \t]*[.,;](?=[ \t]*(?:\n|\Z)))?", dollars, text, flags=re.S)
        text = re.sub(r"(?<![\\$\w])\$(?=\S)([^$\n]+?)(?<=\S)\$(?![\w$])",
                      lambda m: ph('<span class="math">\\(' + html.escape(html.unescape(m.group(1))) + "\\)</span>"), text)

        # macros
        def macro(m):
            name, args = m.group(1), m.group(2) or ""
            out = self.macro(name, args, page)
            s = m.string
            ls = s.rfind("\n", 0, m.start()) + 1
            le = s.find("\n", m.end())
            le = len(s) if le < 0 else le
            alone = not s[ls:m.start()].strip() and not s[m.end():le].strip()
            if alone and out.lstrip().startswith(("<div", "<ul", "<ol", "<figure", "<nav", "<details", "<h2")):
                return "\n\n" + ph(out, True) + "\n\n"
            return ph(out)
        text = MACRO_CALL.sub(macro, text)

        # images [img[...]] and links [[...]]
        def img(m):
            attrs, src = m.group(1) or "", m.group(2)
            tip, _, src = src.rpartition("|")
            w = re.search(r'width=["\']?(\d+\w*)', attrs)
            style = f' style="width:{w.group(1) if not w.group(1).isdigit() else w.group(1) + "px"}"' if w else ""
            return ph(f'<img src="{html.escape(self.site.asset(src))}" alt="{html.escape(tip)}" title="{html.escape(tip)}"{style}>')
        text = re.sub(r"\[img([^\[]*)\[([^\]]+)\]\]", img, text)

        def link(m):
            label, _, target = m.group(1).rpartition("|")
            label = label or target
            if re.match(r"(https?|mailto|ftp):", target):
                return ph(f'<a class="external" href="{html.escape(target)}">{html.escape(label)}</a>')
            return ph(self.link(target, label, page))
        text = re.sub(r"\[\[([^\]]+)\]\]", link, text)

        text = BARE_URL.sub(lambda m: ph(f'<a class="external" href="{html.escape(html.unescape(m.group(1)))}">{html.escape(html.unescape(m.group(1)))}</a>'), text)
        body = MD.render(text)
        # placeholders back; a block placeholder alone in a paragraph replaces the paragraph
        body = re.sub(r"<p>\s*" + tag + r"(\d+)X\s*</p>", lambda m: keep[int(m.group(1))] if int(m.group(1)) in blocks
                      else "<p>" + keep[int(m.group(1))] + "</p>", body)
        for _ in range(3):                                  # placeholders inside placeholders (links in captions)
            body = re.sub(tag + r"(\d+)X", lambda m: keep[int(m.group(1))], body)
        return self.fix_hash_links(body, page)

    def inline(self, wikitext: str, page) -> str:
        """A short piece of wikitext (a caption) as inline HTML: italics, links, citations, maths."""
        out = self.fragment(tw_inline(wikitext), page).strip()
        m = re.fullmatch(r"<p>(.*)</p>", out, re.S)
        return m.group(1) if m else out

    # ------------------------------------------------------------------ pieces
    def link(self, target: str, label: str, page) -> str:
        tp = self.site.pages.get(target)
        if tp is None and target in self.site.refs:          # [[Hartle 2003]]: a bib entry, not a page
            tip = html.escape(html.unescape(re.sub(r"<[^>]+>", "", reference_html(target, self.site.refs[target]))))
            if target in cited_keys(getattr(self, "_page_text", "")):
                return f'<a class="sg-cite" href="#ref-{_slug(target)}" title="{tip}">{html.escape(label)}</a>'
            return f'<span class="sg-cite" title="{tip}">{html.escape(label)}</span>'
        if tp is None and re.fullmatch(r"[^\s|]*/[^\s|/]+\.[A-Za-z0-9]{2,5}", target):
            return f'<a href="{html.escape(self.site.asset(target))}">{html.escape(label)}</a>'   # a file (check_files checks it)
        if tp is None:
            self.site.report.missing_links[(target, page.title)] += 1
            return f'<span class="sg-nolink" title="not on the site">{html.escape(label)}</span>'
        return f'<a href="{self.site.href(tp)}">{html.escape(label)}</a>'

    def fix_hash_links(self, body: str, page) -> str:
        """Markdown links to a page, TiddlyWiki style: [text](#Page%20Title)."""
        def sub(m):
            t = urllib.parse.unquote(m.group(1))
            tp = self.site.pages.get(t)
            return f'href="{self.site.href(tp)}"' if tp else m.group(0)
        return re.sub(r'href="#([^"]+)"', sub, body)

    def headings(self, body: str):
        toc, used = [], set()

        def sub(m):
            level = min(int(m.group(1)) + 1, 6)                 # the page title is the only h1
            inner = m.group(3)
            plain = html.unescape(re.sub(r"<[^>]+>", "", inner)).strip()
            hid = re.sub(r"[^\w]+", "-", plain.lower()).strip("-") or "section"
            base, n = hid, 2
            while hid in used:
                hid, n = f"{base}-{n}", n + 1
            used.add(hid)
            if level <= 4:
                toc.append((level, hid, plain))
            return f'<h{level} id="{hid}"{m.group(2)}>{inner}<a class="sg-anchor" href="#{hid}">¶</a></h{level}>'
        body = re.sub(r"<h([1-5])((?:\s[^>]*)?)>(.*?)</h\1>", sub, body, flags=re.S)
        return body, toc

    def reflist(self, keys: list[str], page) -> str:
        items = []
        for k in keys:
            f = self.site.refs.get(k)
            if f is None:
                self.site.report.missing_refs[(k, page.title)] += 1
                items.append(f'<li id="ref-{_slug(k)}"><span class="sg-missing">{html.escape(k)}</span></li>')
            else:
                items.append(reference_html(k, f))
        return '<ol class="sg-refs">' + "".join(items) + "</ol>"

    def cite(self, raw: str, narrative: bool, pages: str, page) -> str:
        chips = []
        for k in split_keys(raw):
            f = self.site.refs.get(k)
            if f is None:
                self.site.report.missing_refs[(k, page.title)] += 1
                chips.append(f'<span class="sg-missing">{html.escape(k)}</span>')
                continue
            tip = re.sub(r"<[^>]+>", "", reference_html(k, f))
            chips.append(f'<a class="sg-cite" href="#ref-{_slug(k)}" title="{html.escape(html.unescape(tip))}">'
                         f"{html.escape(cite_text(f, narrative, pages))}</a>")
        return ", ".join(chips) if narrative else "(" + "; ".join(chips) + ")"

    def check_files(self, body: str, page) -> str:
        """A link or image to a local file the site doesn't have becomes plain text (and is reported)."""
        def local(ref):
            ref = urllib.parse.unquote(ref.split("#")[0].split("?")[0])
            if not ref or re.match(r"^([a-z]+:|//|#)", ref) or ref.endswith(".html") and "/" not in ref:
                return None
            return ref

        def a_sub(m):
            ref = local(m.group(2))
            if ref is None or (self.site.root / ref).exists():
                return m.group(0)
            self.site.report.missing_files[(ref, page.title)] += 1
            return f'<span class="sg-nolink" title="file not on the site">{m.group(3)}</span>'
        body = re.sub(r'<a ([^>]*?)href="([^"]*)"[^>]*>(.*?)</a>', a_sub, body, flags=re.S)

        def img_sub(m):
            ref = local(m.group(1))
            if ref is None or (self.site.root / ref).exists():
                return m.group(0)
            self.site.report.missing_files[(ref, page.title)] += 1
            return '<span class="sg-missing" title="picture not on the site">[picture not on the site]</span>'
        return re.sub(r'<img [^>]*?src="([^"]*)"[^>]*>', img_sub, body)

    def box(self, kind: str, label: str, inner_md: str, page) -> str:
        return (f'<div class="sg-box sg-box-{kind}"><div class="sg-box-label">{html.escape(label)}</div>'
                f'<div class="sg-box-body">{self.fragment(inner_md, page)}</div></div>')

    def macro(self, name: str, args: str, page) -> str:
        pos, named = parse_args(args)
        # citations: alt-TW's native <<citep>> (D55) and the old site's refnotes <<ref>>
        if name == "citep":
            raw, typ, pages = cite_args(args)
            return self.cite(raw, typ == "n", pages, page)
        if name == "ref":                               # refnotes: "Author (Year)"
            return self.cite(cite_args(args)[0], True, "", page)
        if name in ("bibliography", "showrefs"):
            keys = cited_keys(getattr(self, "_page_text", page.text))
            if not keys:
                return ""
            title = named.get("title", "").strip().rstrip(":")
            return '<div class="sg-reflist">' + (f"<h2>{html.escape(title)}</h2>" if title else "") + self.reflist(keys, page) + "</div>"
        # boxes: Shiraz <<alert type src:"…">>, the old site's question / problem / excercise
        if name == "alert":
            kind = (named.get("type") or (pos[0] if pos else "info")).lower()
            src = named.get("src") or (pos[1] if len(pos) > 1 else "")
            return f'<div class="sg-alert sg-alert-{html.escape(kind)}">{self.fragment(src, page)}</div>'
        if name in ("question", "problem", "excercise", "exercise"):
            label = {"question": "Question", "problem": "Problem"}.get(name, "Exercise")
            return self.box(name.replace("excercise", "exercise"), label, named.get("TEXT") or (pos[0] if pos else ""), page)
        if name == "detail":                           # the old site's <<detail 'Page'>>: a page, folded
            t = named.get("tiddler") or (pos[0] if pos else "")
            tp = self.site.pages.get(t)
            if tp is None:
                self.site.report.missing_transclusions[(t, page.title)] += 1
                return f'<span class="sg-nolink">{html.escape(t)}</span>'
            return (f'<details class="sg-details"><summary>{self.link(t, tp.caption, page)}</summary>'
                    f"{self.fragment(self.expand(tp.text, tp, 1, (page.title, tp.title)), tp)}</details>")
        if name == "details":                          # Shiraz <<details sum:"…" src:"…">>
            summ = named.get("sum") or named.get("summary") or (pos[0] if pos else "Details")
            src = named.get("src") or (pos[1] if len(pos) > 1 else "")
            return f'<details class="sg-details"><summary>{html.escape(summ)}</summary>{self.fragment(src, page)}</details>'
        if name == "tabs":                             # TiddlyWiki's <<tabs "[tag[X]]" default>>
            flt = named.get("tabsList") or (pos[0] if pos else "")
            m = re.fullmatch(r"\s*\[tag\[([^\]]+)\]\]\s*", flt)
            titles = [p.title for p in self.site.children(m.group(1))] if m else \
                [a or b for a, b in re.findall(r"\[\[([^\]]+)\]\]|(\S+)", flt)]
            tabs = [self.site.pages[t] for t in titles if t in self.site.pages]
            if not tabs:
                return ""
            default = named.get("default") or (pos[1] if len(pos) > 1 else tabs[0].title)
            bar, panels = [], []
            for i, tp in enumerate(tabs):
                on = tp.title == default or (default not in titles and i == 0)
                bar.append(f'<button type="button" role="tab" aria-selected="{"true" if on else "false"}">{html.escape(tp.caption)}</button>')
                inner = self.fragment(self.expand(tp.text, tp, 1, (page.title, tp.title)), tp)
                panels.append(f'<div class="sg-tabpanel" role="tabpanel" data-on="{"1" if on else "0"}"><p class="sg-tabtitle"><strong>'
                              f"{html.escape(tp.caption)}</strong></p>{inner}</div>")
            return f'<div class="sg-tabs"><div class="sg-tabbar" role="tablist">{"".join(bar)}</div>{"".join(panels)}</div>'
        if name == "pdfembed":
            src = self.site.asset((named.get("src") or (pos[0] if pos else "")).lstrip("./"))
            return (f'<div class="sg-pdf"><object data="{html.escape(src)}" type="application/pdf">'
                    f'<p><a href="{html.escape(src)}">Open the PDF</a></p></object>'
                    f'<p class="sg-pdf-link"><a href="{html.escape(src)}">Open the PDF in a new tab ↗</a></p></div>')
        if name in ("badge", "date"):
            txt = named.get("TEXT") or named.get("text") or (pos[-1] if pos else "")
            return f'<span class="sg-badge">{html.escape(txt)}</span>'
        if name == "hghlt":
            return f'<mark>{html.escape(named.get("TEXT") or (pos[0] if pos else ""))}</mark>'
        if name in ("toc", "toc-expandable", "toc-selective-expandable"):
            tag = named.get("tag") or (pos[0] if pos else page.title)
            return '<nav class="sg-pagetoc">' + self.site.tree_html(tag, depth=4, current=page, expandable=name != "toc") + "</nav>"
        if name == "list-links":
            flt = named.get("filter") or (pos[0] if pos else "")
            m = re.search(r"tag\[([^\]]+)\]", flt)
            if m:
                items = self.site.children(m.group(1))
                return "<ul>" + "".join(f'<li><a href="{self.site.href(p)}">{html.escape(p.caption)}</a></li>' for p in items) + "</ul>"
        if name in ("image-pretty", "image-polaroid"):
            src = named.get("img") or (pos[0] if pos else "")
            width = named.get("width", "")
            align = named.get("align", "")
            cap = named.get("caption", "")
            cap_html = self.inline(cap, page) if cap else ""
            tip = named.get("tooltip", "") or html.unescape(re.sub(r"<[^>]+>", "", cap_html))
            style = f' style="width:{html.escape(width)}"' if width else ""
            caption = f"<figcaption>{cap_html}</figcaption>" if cap else ""
            return (f'<figure class="sg-figure {name} align-{html.escape(align or "none")}"{style}>'
                    f'<img src="{html.escape(self.site.asset(src))}" alt="{html.escape(tip)}" title="{html.escape(tip)}">{caption}</figure>')
        self.site.report.unsupported[(name, page.title)] += 1
        return (f'<span class="sg-unsupported" title="&lt;&lt;{html.escape(name)}&gt;&gt; is not supported on the site yet">'
                f"{html.escape(name)}</span>")
