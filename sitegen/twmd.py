"""TiddlyWiki wikitext -> markdown, source to source (sitegen, D45).

Converts the block and inline syntax the old website uses: headings, lists, quotes, definition lists, tables,
bold/italic/underline/super/subscript, external links, styled spans. Leaves alone what markdown pages in the wikis
also carry and sitegen renders itself: [[links]], {{transclusions}}, <<macros>>, $$maths$$, [img[...]], HTML.
"""
from __future__ import annotations

import re

_PROTECT = re.compile(
    r"(\$\$.*?\$\$|`[^`\n]+`|<<.*?>>|\{\{.*?\}\}|\[img[^\[]*\[[^\]]*\]\]|\[\[[^\]]*\]\]|\[ext\[[^\]]*\]\]"
    r"|<[^>\n]+>|https?://[^\s<>\]\)]+)", re.S)


def _inline(s: str) -> str:
    keep: list[str] = []

    def stash(m):
        tok = m.group(0)
        if tok.startswith("[ext["):
            body = tok[5:-2]
            label, _, url = body.rpartition("|")
            tok = f"[{label}]({url})" if label else f"<{url}>"
        elif tok.startswith("[[") and "|" in tok:
            label, _, target = tok[2:-2].rpartition("|")
            if re.match(r"(https?|mailto|ftp):", target):
                tok = f"[{label}]({target})"
        keep.append(tok)
        return f"\x00{len(keep) - 1}\x00"

    s = _PROTECT.sub(stash, s)
    s = re.sub(r"''(?=\S)(.+?)(?<=\S)''", r"**\1**", s)
    s = re.sub(r"(?<![:/\w])//(?=\S)(.+?)(?<=\S)//", r"*\1*", s)
    s = re.sub(r"__(?=\S)(.+?)(?<=\S)__", r"<u>\1</u>", s)
    s = re.sub(r"\^\^(.+?)\^\^", r"<sup>\1</sup>", s)
    s = re.sub(r",,(?=\S)(.+?)(?<=\S),,", r"<sub>\1</sub>", s)
    s = re.sub(r"@@\.([\w-]+)\s+(.+?)@@", r'<span class="\1">\2</span>', s)
    s = re.sub(r"@@([\w-]+:[^;@]+;)\s*(.+?)@@", r'<span style="\1">\2</span>', s)
    s = re.sub(r"@@(.+?)@@", r"\1", s)
    return re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], s)


def _table(rows: list[str]) -> list[str]:
    head, body, caption = None, [], ""
    for r in rows:
        r = r.rstrip()
        flag = ""
        if not r.endswith("|"):
            flag = r[-1].lower()
            r = r[:-1]
        cells = [c.strip() for c in r[1:-1].split("|")]
        cells = [_inline(c[1:].strip() if c.startswith("!") else c).replace("|", "\\|") for c in cells]
        if flag == "c":
            caption = " ".join(cells)
        elif flag == "h" and head is None:
            head = cells
        elif flag in ("", "f"):
            body.append(cells)
    if head is None:
        head, body = (body[0], body[1:]) if body else ([""], [])
    n = max([len(head)] + [len(b) for b in body])
    pad = lambda c: c + [""] * (n - len(c))  # noqa: E731
    out = ["| " + " | ".join(pad(head)) + " |", "|" + "---|" * n]
    out += ["| " + " | ".join(pad(b)) + " |" for b in body]
    if caption:
        out += ["", f"*{caption}*"]
    return out


def to_markdown(text: str) -> str:
    lines = text.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    i, fence, quote = 0, False, False
    while i < len(lines):
        ln = lines[i]
        if ln.lstrip().startswith("```"):
            fence = not fence
            out.append(ln)
            i += 1
            continue
        if fence:
            out.append(ln)
            i += 1
            continue
        if ln.startswith("<<<"):                       # <<< block quote >>> ... <<< cite
            if quote:
                cite = ln[3:].strip()
                if cite:
                    out.append("> — " + _inline(cite))
                out.append("")
            else:
                if out and out[-1].strip():
                    out.append("")
            quote = not quote
            i += 1
            continue
        if ln.startswith("|") and ln.rstrip()[-1:] in ("|", "h", "c", "f", "k"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(lines[i])
                i += 1
            block = _table(rows)
            if out and out[-1].strip():
                out.append("")
            out += (["> " + r for r in block] if quote else block) + [""]
            continue
        # TiddlyWiki skips whitespace before a block: " ## item" is a list item, and an indented line is not code
        if re.match(r"^[ \t]+[*#!|;:]", ln) or re.match(r"^( {4,}|\t)\S", ln):
            ln = ln.lstrip(" \t")
        m = re.match(r"^(!{1,6})\s*(.*)$", ln)
        if m:
            conv = "#" * len(m.group(1)) + " " + _inline(m.group(2))
        elif re.match(r"^[*#]+\s", ln) or re.match(r"^[*#]+\S", ln) and not ln.startswith(("#!", "**")):
            m = re.match(r"^([*#]+)\s*(.*)$", ln)
            marks, body = m.group(1), m.group(2)
            indent = "".join("  " if c == "*" else "   " for c in marks[:-1])
            conv = indent + ("- " if marks[-1] == "*" else "1. ") + _inline(body)
            if out and out[-1].strip() and not re.match(r"^\s*(- |1\. )", out[-1]):
                out.append("")
        elif ln.startswith(";"):
            if out and out[-1].strip():
                out.append("")
            conv = _inline(ln[1:].strip())
        elif ln.startswith(":") and not ln.startswith("::"):
            conv = ": " + _inline(ln[1:].strip())
        else:
            conv = _inline(ln)
        out.append("> " + conv if quote and conv.strip() else (">" if quote else conv))
        i += 1
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip() + "\n"
