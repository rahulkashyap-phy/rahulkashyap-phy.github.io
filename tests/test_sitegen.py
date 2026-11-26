"""sitegen unit tests (D45, D51). Run from the website repo:  python -m unittest discover -s tests"""
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sitegen"))

from build import Site, check  # noqa: E402
from twmd import to_markdown  # noqa: E402


def make_site(pages: dict, yaml_extra: str = "") -> Site:
    d = Path(tempfile.mkdtemp())
    (d / "content").mkdir()
    for title, (text, fields) in pages.items():
        name = title.replace("/", "_")
        (d / "content" / f"{name}.md").write_text(text, encoding="utf-8")
        meta = [f"title: {title}"] + [f"{k}: {v}" for k, v in fields.items()]
        (d / "content" / f"{name}.md.meta").write_text("\n".join(meta) + "\n", encoding="utf-8")
    (d / "site.yaml").write_text("title: T\nhome: Home\nnav:\n  - caption: Site\n    tag: Site\n" + yaml_extra, encoding="utf-8")
    return Site(d)


class Markup(unittest.TestCase):
    def render(self, text, others=None):
        pages = {"Home": (text, {"tags": "Site"})}
        pages.update(others or {})
        s = make_site(pages)
        return s, s.renderer.render(s.pages["Home"])[0]

    def test_links(self):
        s, h = self.render("see [[Other]] and [[label|Other]] and [[Missing]] and [[x|https://a.org]]", {"Other": ("o", {})})
        self.assertIn('<a href="other.html">Other</a>', h)
        self.assertIn('<a href="other.html">label</a>', h)
        self.assertIn('class="sg-nolink"', h)
        self.assertIn('href="https://a.org"', h)
        self.assertEqual(sum(s.report.missing_links.values()), 1)

    def test_hash_link(self):
        _, h = self.render("[go](#Two%20Words)", {"Two Words": ("t", {})})
        self.assertIn('href="two-words.html"', h)

    def test_transclusion(self):
        _, h = self.render("{{Part}}\n\nfield: {{Part!!caption}}\n\n{{Part||Tpl}}",
                           {"Part": ("**bold part**", {"caption": "Cap"}), "Tpl": ("T:<<currentTiddler>>", {})})
        self.assertIn("<strong>bold part</strong>", h)
        self.assertIn("field: Cap", h)
        self.assertIn("T:Part", h)

    def test_transclusion_loop_and_missing(self):
        s, h = self.render("{{A}} {{Nope}}", {"A": ("a {{B}}", {}), "B": ("b {{A}}", {})})
        self.assertIn("transclusion loop", h)
        self.assertEqual(sum(s.report.missing_transclusions.values()), 1)

    def test_maths(self):
        _, h = self.render("inline $$a_1$$ and $b*c$ here\n\n$$\nx_{2}\n$$.\n\nafter $$y$$")
        self.assertIn(r'<span class="math">\(a_1\)</span>', h)
        self.assertIn(r'<span class="math">\(b*c\)</span>', h)
        self.assertIn(r'<div class="math display">\[x_{2}\,.\]</div>', h)
        self.assertIn(r'\(y\)', h)

    def test_maths_pairs_left_to_right(self):
        # the Special Relativity problem box: a line starting with $$ closes the pair before it (TiddlyWiki's rule)
        src = ("coordinates $$(ct,x)$$, $$\n\\nabla^2 \\phi = 0\n$$ \nPerform the same transformation to Schrodinger "
               "equation, $$\n\\hbar \\phi\n$$ where $$V$$ is scalar.")
        _, h = self.render(src)
        self.assertIn(r'<span class="math">\((ct,x)\)</span>', h)
        self.assertIn(r'<span class="math display">\[\nabla^2 \phi = 0\]</span>', h)
        self.assertIn("Perform the same transformation to Schrodinger equation,", h)   # words, not maths
        self.assertIn(r'<span class="math display">\[\hbar \phi\]</span>', h)
        self.assertIn(r'<span class="math">\(V\)</span> is scalar', h)
        _, h = self.render('<<problem "Show $$\na=b\n$$ then $$c$$.">>')
        self.assertIn(r'<span class="math display">\[a=b\]</span>', h)                # inside a macro's text too
        self.assertIn(r'<span class="math">\(c\)</span>.', h)

    def test_youtube_watch_address_becomes_embed(self):
        _, h = self.render('<iframe width="560" height="315" src="https://www.youtube.com/watch?v=iuGgjDKafdY" '
                           'title="x"></iframe>\n\n<iframe src="https://youtu.be/JmSV8mISWmU?t=3"></iframe>\n\n'
                           'see https://www.youtube.com/watch?v=iuGgjDKafdY')
        self.assertIn('src="https://www.youtube.com/embed/iuGgjDKafdY"', h)
        self.assertIn('src="https://www.youtube.com/embed/JmSV8mISWmU"', h)
        self.assertIn('href="https://www.youtube.com/watch?v=iuGgjDKafdY"', h)          # links stay as they are
        self.assertIn('<iframe referrerpolicy="strict-origin-when-cross-origin" width="560"', h)

    def test_caption_with_citation_italics_and_link(self):
        s = bib_site('<<image-polaroid img:"files/a.png" caption:"""Fig 2. //Left:// from <<citep "Bauswein:2013jpa" n>>, '
                     '([[img|files/a.png]])""" tooltip:"tip">> after')
        (s.root / "files").mkdir(exist_ok=True)
        (s.root / "files" / "a.png").write_bytes(b"PNG")
        s = Site(s.root)
        h = s.renderer.render(s.pages["Home"])[0]
        self.assertIn("<figcaption>Fig 2. <em>Left:</em> from <a", h)
        self.assertIn("Bauswein et al. (2013)</a>", h)
        self.assertIn('<a href="files/a.png"', h.split("<figcaption>")[1])
        self.assertNotIn("tooltip:", h)                                               # the call ended at its own >>
        self.assertIn("References", h)                                                # the caption's citation counts

    def test_maths_entities(self):
        _, h = self.render("so $$a &lt;&lt; b$$ holds")
        self.assertIn(r"\(a &lt;&lt; b\)", h)          # decoded, then escaped once for HTML

    def test_toc_macro_and_unsupported(self):
        s, h = self.render("<<toc-selective-expandable 'Site'>>\n\n<<nosuchmacro x>>", {"Kid": ("k", {"tags": "Site"})})
        self.assertIn('href="kid.html"', h)
        self.assertIn('class="sg-unsupported"', h)
        self.assertEqual(s.report.unsupported[("nosuchmacro", "Home")], 1)

    def test_figure(self):
        _, h = self.render('<<image-polaroid img:"images/a.png" width:"300px" align:"right" caption:"Fig 1">>')
        self.assertIn('<figure class="sg-figure image-polaroid align-right" style="width:300px">', h)
        self.assertIn("<figcaption>Fig 1</figcaption>", h)

    def test_code_untouched(self):
        _, h = self.render("```\n[[NotALink]] $x$\n```")
        self.assertIn("[[NotALink]] $x$", h)

    def test_headings_and_toc(self):
        s = make_site({"Home": ("# One\n\n## Two\n\ntext", {})})
        body, toc = s.renderer.render(s.pages["Home"])
        self.assertIn('<h2 id="one">', body)                 # the page title is the only h1
        self.assertEqual([t[2] for t in toc], ["One", "Two"])


BIB = {"title": "Hartle 2003", "bibtex-entry-type": "book", "bibtex-title": "Gravity", "bibtex-author": "Hartle, James B",
       "bibtex-year": "2003", "bibtex-publisher": "Addison Wesley"}
BIB2 = {"title": "Bauswein:2013jpa", "bibtex-entry-type": "ARTICLE", "bibtex-title": "{Prompt merger collapse}",
        "bibtex-author": "Bauswein, A and Baumgarte, T W and Janka, H-T", "bibtex-journal": "Phys. Rev. Lett.",
        "bibtex-year": "2013", "bibtex-volume": "111", "bibtex-pages": "131101", "bibtex-doi": "10.1103/PhysRevLett.111.131101"}


def bib_site(text: str, extra=None) -> "Site":
    s = make_site({"Home": (text, {"tags": "Site"}), **(extra or {})})
    for f in (BIB, BIB2):
        (s.root / "content" / "bibtex").mkdir(exist_ok=True)
        (s.root / "content" / "bibtex" / (f["title"].replace(":", "_") + ".tid")).write_text(
            "".join(f"{k}: {v}\n" for k, v in f.items()) + "\n", encoding="utf-8")
    return Site(s.root)


class Citations(unittest.TestCase):
    """alt-TW's <<citep>> / <<bibliography>> (D55) and the old site's <<ref>> / <<showrefs>> (D51)."""

    def test_narrative_parenthetical_and_list(self):
        s = bib_site('As <<citep "[[Hartle 2003]]" n>> shows (<<citep Bauswein:2013jpa>>).\n\n## Refs\n\n<<bibliography>>')
        self.assertNotIn("Hartle 2003", s.pages)                  # bib entries are data, not pages
        h = s.renderer.render(s.pages["Home"])[0]
        self.assertIn('href="#ref-Hartle-2003"', h)
        self.assertIn(">Hartle (2003)</a>", h)
        self.assertIn(">Bauswein et al. 2013</a>)", h)
        self.assertIn('<li id="ref-Bauswein-2013jpa">Bauswein, A; Baumgarte, T W; Janka, H-T (2013). Prompt merger collapse.', h)
        self.assertIn("<i>Phys. Rev. Lett.</i> <b>111</b>, 131101.", h)
        self.assertIn('href="https://doi.org/10.1103/PhysRevLett.111.131101"', h)
        self.assertEqual(h.count("<ol class=\"sg-refs\">"), 1)   # no second, automatic list

    def test_old_site_macros_and_automatic_list(self):
        s = bib_site("<<ref Bauswein:2013jpa>> and <<citep missing:1>>")
        h = s.renderer.render(s.pages["Home"])[0]
        self.assertIn(">Bauswein et al. (2013)</a>", h)
        self.assertIn(">References<", h)                           # appended, as alt-TW's References section
        self.assertEqual(s.report.missing_refs[("missing:1", "Home")], 2)
        s = bib_site('<<ref Bauswein:2013jpa>>\n\n<<showrefs title:"References:">>')
        h = s.renderer.render(s.pages["Home"])[0]
        self.assertIn(">References<", h)
        self.assertNotIn("References:", h)

    def test_link_to_a_bib_entry(self):
        s = bib_site("see [[Hartle 2003]] and <<citep [[Hartle 2003]] n>>")
        h = s.renderer.render(s.pages["Home"])[0]
        self.assertIn('<a class="sg-cite" href="#ref-Hartle-2003"', h)


class Boxes(unittest.TestCase):
    def test_alert_question_detail_details(self):
        s = make_site({"Home": ('<<alert info src:"Tuesday, 8 AM">>\n\n<<question "Why is $x^2$ positive?">>\n\n'
                                "<<detail 'Kid'>>\n\n<<details sum:\"More\" src:\"hidden *text*\">>", {"tags": "Site"}),
                       "Kid": ("kid text", {"tags": "Site"})})
        h = s.renderer.render(s.pages["Home"])[0]
        self.assertRegex(h, r'<div class="sg-alert sg-alert-info"><p>Tuesday, 8 AM</p>\s*</div>')
        self.assertIn('<div class="sg-box sg-box-question"><div class="sg-box-label">Question</div>', h)
        self.assertIn(r"\(x^2\)", h)                              # maths inside a macro's text (nested passes)
        self.assertIn('<details class="sg-details"><summary><a href="kid.html">Kid</a></summary><p>kid text</p>', h)
        self.assertIn("<summary>More</summary><p>hidden <em>text</em></p>", h)

    def test_tabs_and_pdf(self):
        s = make_site({"Home": ('<<tabs "[tag[Home]]">>\n\n<<pdfembed ./files/cv.pdf>>', {"tags": "Site"}),
                       "A": ("aaa", {"tags": "Home"}), "B": ("bbb", {"tags": "Home"})})
        (s.root / "files").mkdir()
        (s.root / "files" / "cv.pdf").write_bytes(b"%PDF")
        h = s.renderer.render(s.pages["Home"])[0]
        self.assertIn('<button type="button" role="tab" aria-selected="true">A</button>', h)
        self.assertIn('data-on="0"><p class="sg-tabtitle"><strong>B</strong></p><p>bbb</p>', h)
        self.assertNotIn("<h4", h)                                # tab titles are not page headings
        self.assertIn('<object data="files/cv.pdf" type="application/pdf">', h)

    def test_missing_files_become_plain_text(self):
        s = make_site({"Home": ("[paper](private/x.pdf) and [img[private/y.png]]", {"tags": "Site"})})
        h = s.renderer.render(s.pages["Home"])[0]
        self.assertIn('<span class="sg-nolink" title="file not on the site">paper</span>', h)
        self.assertIn("[picture not on the site]", h)
        self.assertEqual(len(s.report.missing_files), 2)


class Build(unittest.TestCase):
    def test_menu_root_profile_redirect_and_looks(self):
        s = make_site({"Home": ("hi", {"tags": "Site"}), "B": ("b", {"tags": "Site"}), "A": ("a", {"tags": "Site"}),
                       "Site": ("", {"list": "B A", "site-hidden": "yes"})},
                      "profile:\n  name: R K\n  photo: files/me.jpg\n  lines: [Physics]\n  email: r@x.org\n")
        out = s.root / "_site"
        s.build(out)
        self.assertFalse((out / "site.html").exists())             # a menu root has no page
        home = (out / "index.html").read_text(encoding="utf-8")
        self.assertLess(home.index('href="b.html"'), home.index('href="a.html"'))   # its list orders the menu
        self.assertNotIn('href="site.html"', home)
        self.assertIn('<p class="sg-name">R K</p>', home)
        self.assertIn('"Home": "index.html"', home)                              # old #Title addresses
        self.assertNotIn('"Site": ', home)
        self.assertNotIn("SG_PAGES", (out / "a.html").read_text(encoding="utf-8"))
        self.assertIn('data-look="profile"', home)
        self.assertEqual(home.count("<option value="), 7)

    def test_build_and_check(self):
        s = make_site({"Home": ("hi [[Kid]]", {"tags": "Site"}), "Kid": ("k", {"tags": "Site", "caption": "&copy;Kid"})},
                      "appearance:\n  default: paper\n  offer: [furo, paper]\n")
        out = s.root / "_site"
        s.build(out)
        self.assertTrue((out / "index.html").exists() and (out / "kid.html").exists() and (out / "404.html").exists())
        self.assertTrue((out / ".nojekyll").exists())
        home = (out / "index.html").read_text(encoding="utf-8")
        self.assertIn('data-look="paper"', home)
        self.assertIn('<option value="furo">', home)
        self.assertNotIn('<option value="classic">', home)
        self.assertIn("©Kid", home)                           # caption entities decoded once
        self.assertEqual(check(out), [])


class Twmd(unittest.TestCase):
    def test_blocks(self):
        md = to_markdown(textwrap.dedent("""\
            !! Title
            * one
            ** two
            # first
            <<<
            ''quoted''
            <<< Someone
            |!a|!b|h
            |1|2|
            ; term
            : def"""))
        self.assertIn("## Title", md)
        self.assertIn("- one\n  - two", md)
        self.assertIn("1. first", md)
        self.assertIn("> **quoted**", md)
        self.assertIn("> — Someone", md)
        self.assertIn("| a | b |\n|---|---|\n| 1 | 2 |", md)
        self.assertIn("term\n: def", md)

    def test_inline(self):
        md = to_markdown("''b'' //i// __u__ ^^s^^ ,,d,, [ext[L|https://x.org]] [[keep|Me]] https://a.org/b//c $$x//y$$")
        self.assertIn("**b** *i* <u>u</u> <sup>s</sup> <sub>d</sub> [L](https://x.org) [[keep|Me]] https://a.org/b//c $$x//y$$", md)


if __name__ == "__main__":
    unittest.main()
