### Hi there 👋

This is the repository of my academic website, https://rahulkashyap-phy.github.io/ (research, lecture notes,
outreach, opportunities in my group). I will add my group's updates here as well.

## How the site is made

- **The pages are written in the CompAstro group wiki** (markdown, edited in alt-TW). A page that is tagged `public`
  there goes on the site; nothing else does. My own pages reach the group wiki first and go public from there.
- **This repository holds a copy of those pages** in `content/` (pages as `Title.md` + `Title.md.meta`, citations
  as bib entries in `content/bibtex/`) and the pictures and PDFs they use in `files/`. Both folders are generated:
  edit the page in the group wiki, not here.
- **Two branches.** `public` (this one) is the source: work happens here, and a push to it runs
  `.github/workflows/static.yml` (the tests, the builder in `sitegen/`, a check of every link and picture). Nothing
  goes live from a push to `public`.
- **`main` is the live site**, which GitHub Pages serves as it is. To put `public` live, merge it into `main` with
  `stackctl site merge --yes`: it builds the site from `public` (Python, markdown-it, KaTeX for the maths), puts the
  finished pages on `main` as a merge commit (its second parent is the `public` commit) and pushes `main`. Never
  merge with plain git: `main` holds the built pages, not this source.
- **Four looks** (layout and colours, each light and dark): Paper (the default), Profile, Observatory and Campus. Visitors can
  switch with the *Look* menu; `site.yaml` sets the default and which looks are offered (the builder has three more:
  Furo, Classic, Minimal). `?look=observatory` in an address opens a page in that look.

## Preview it locally

```bash
pip install -r sitegen/requirements.txt
python sitegen/build.py serve      # http://127.0.0.1:7190/, rebuilt whenever a file changes
python sitegen/build.py check      # build, then check every link and picture
python -m unittest discover -s tests
```

`legacy/index.html` is the old single-file TiddlyWiki version of the site (until November 2026), kept for reference;
it is not on the live site. Pictures and PDFs come only from the group wiki (`files/`); the old site's `images/` and
`pdfs/` copies were removed on 2026-11-29 so that `main` holds one copy of each file.

This work is licensed under a
[Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License][cc-by-nc-sa].

[![CC BY-NC-SA 4.0][cc-by-nc-sa-image]][cc-by-nc-sa]

[cc-by-nc-sa]: http://creativecommons.org/licenses/by-nc-sa/4.0/
[cc-by-nc-sa-image]: https://licensebuttons.net/l/by-nc-sa/4.0/88x31.png
[cc-by-nc-sa-shield]: https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-lightgrey.svg
[![CC BY-NC-SA 4.0][cc-by-nc-sa-shield]][cc-by-nc-sa]
