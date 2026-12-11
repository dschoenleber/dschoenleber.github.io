# Moving Upwards

[Moving Upwards](https://dschoenleber.github.io/) is a Hugo blog published from `gh-pages` by the [GitHub Pages workflow](.github/workflows/hugo.yml). Pull requests run the build and site checks without deploying.

## Preview and check

Use Git and [Hugo](https://gohugo.io/installation/) **0.172.0** (standard edition is sufficient). The site checker also requires Python 3.9+. Run from the repository root:

```sh
git submodule update --init -- themes/PaperMod
hugo server --bind 127.0.0.1 --port 1314 \
  --baseURL http://127.0.0.1:1314/ --renderToMemory
```

Open <http://127.0.0.1:1314/>. At [/search/](http://127.0.0.1:1314/search/), `pandas` should return only the pandas article, and `pands` should still find it. Search runs in the browser against Hugo’s generated index; it needs JavaScript but no search service or Node build.

```sh
python3 scripts/check-site.py
hugo --panicOnWarning  # production-style artifact in public/; does not publish
```

The checker builds in temporary directories and validates routes, internal links, assets, the search index, syntax highlighting, the Atom feed, and the sitemap. It also tests MathML rendering and confirms drafts are excluded from normal builds. Use a fresh destination for any build you intend to publish: Hugo may leave stale files in an existing output directory.

## Edit or add content

- Edit Markdown in `content/`. New posts start as drafts: `hugo new content posts/my-next-post.md`. Preview drafts only with `hugo server --buildDrafts` on loopback; that preview also indexes drafts. Remove `--buildDrafts` and restart the server to review the public site again.
- New posts use `/posts/<filename>/`; `url:` in the migrated posts pins their original paths. `assets/images/` and `assets/docs/` are mounted at their original `/assets/` URLs. Local theme CSS lives in `assets/css/extended/`; the PaperMod version is pinned by the `themes/PaperMod` submodule.
- Inline plots use transparent WebP variants so the same figures work in both color modes. The original images still resolve at their public URLs. Regenerate the variants with `python3 scripts/make-transparent-diagrams.py` (requires Pillow with WebP support; not needed to build the site).
- Use `\(...\)` for inline TeX and `$$...$$` or `\[...\]` for displayed TeX. Hugo emits native MathML at build time, without a MathJax CDN dependency.
