# Moving Upwards

**Moving Upwards is my personal blog.** I’m a lead ML engineer working on applied AI, including agentic AI.

[Read the blog](https://dschoenleber.github.io/) · [About me](https://dschoenleber.github.io/about/) · [Atom feed](https://dschoenleber.github.io/feed.xml)

## About this repository

This repository contains the posts and the [Hugo](https://gohugo.io/) site that publishes them. Posts are Markdown files in [`content/posts/`](content/posts/). The site uses the PaperMod theme, pinned as a Git submodule, with local CSS in [`assets/css/extended/`](assets/css/extended/).

The [GitHub Actions workflow](.github/workflows/hugo.yml) builds and checks pull requests without deploying. Changes on `gh-pages` are published to GitHub Pages after the checks pass.

## Preview locally

From the repository root, initialize the theme and start Hugo **0.172.0** (standard edition is sufficient):

```sh
git submodule update --init -- themes/PaperMod
hugo server --bind 127.0.0.1 --port 1314 \
  --baseURL http://127.0.0.1:1314/ --renderToMemory
```

Open <http://127.0.0.1:1314/>. To smoke-test [search](http://127.0.0.1:1314/search/), check that `pandas` returns only the pandas article and that `pands` still finds it. Search runs in the browser; it needs JavaScript but no separate service or Node build.

## Write and check posts

- Start a draft with `hugo new content posts/my-next-post.md`. Add `--buildDrafts` to the local preview command to see drafts; this also adds them to the preview’s search index.
- New posts use `/posts/<filename>/`. Keep existing `url:` overrides to preserve published links. Images and downloads in `assets/images/` and `assets/docs/` are served under `/assets/`.
- Use `\(...\)` for inline TeX and `$$...$$` or `\[...\]` for displayed TeX. Hugo renders native MathML at build time.
- To regenerate the transparent WebP diagrams used in light and dark mode, run `python3 scripts/make-transparent-diagrams.py` with Pillow and WebP support. This is not needed for a normal build.

Run `python3 scripts/check-site.py` with Python 3.9+ before opening a PR. It builds in temporary directories and checks routes, links, assets, the search index, syntax highlighting, the feed, the sitemap, MathML, and draft exclusion.
