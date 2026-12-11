# Moving Upwards

The Hugo migration is ready for local review. Production at <https://dschoenleber.github.io/> still runs Jekyll. This branch includes the replacement Pages workflow; **do not merge it into `gh-pages` until the cutover is approved.** See [the review and cutover plan](REVIEW.md).

## Preview and check

Use [Hugo](https://gohugo.io/installation/) **0.172.0** (standard edition is sufficient), Git, and Python 3.9+ for the checks. Run from this worktree's root:

```sh
git submodule update --init -- themes/PaperMod
hugo server --bind 127.0.0.1 --port 1314 \
  --baseURL http://127.0.0.1:1314/ --renderToMemory
```

Open <http://127.0.0.1:1314/>. At [/search/](http://127.0.0.1:1314/search/), try `orjson`, `matryoshka`, `Goldberg`, or `quantum mechanical systems`. PaperMod queries the generated index in the browser; it needs JavaScript but no search service or Node build.

```sh
python3 scripts/check-site.py
hugo --panicOnWarning  # production-style artifact in public/; does not publish
```

The checker builds in fresh temporary directories and verifies routes, same-site links and fragments, static assets, the search index, syntax highlighting, Atom, and sitemap. It also builds math and draft fixtures, with a draft-enabled build as a positive control. No Jekyll configuration or Ruby is needed. Use a fresh destination for any artifact intended for publishing; Hugo does not clear all stale files from a previous build by default.

## Edit or add content

- Edit Markdown in `content/`. New posts start as drafts: `hugo new content posts/my-next-post.md`. Preview drafts only with `hugo server --buildDrafts` on loopback; that preview also indexes drafts. Remove `--buildDrafts` and restart the server to review the public site again.
- New posts use `/posts/<filename>/`; `url:` in the migrated posts pins their original paths. `assets/images/` and `assets/docs/` are mounted at their original `/assets/` URLs. Local theme CSS lives in `assets/css/extended/`; PaperMod is pinned at `118119693d8b5ac211b939775678310973bcb232`.
- Inline plots use transparent WebP variants so the same figures work in both color modes. The original images still resolve at their public URLs. Regenerate the variants with `python3 scripts/make-transparent-diagrams.py` (requires Pillow with WebP support; not needed to build the site).
- Use `\(...\)` for inline TeX and `$$...$$` or `\[...\]` for displayed TeX. Hugo emits native MathML at build time, without a MathJax CDN dependency.
