# Moving Upwards · Hugo prototype

**Review only.** Production remains on Jekyll. This prototype is isolated under `_hugo/` and only ports the pandas JSON post. The site title links home and **Posts** opens the article list. The labeled **Dark mode** / **Light mode** button is in the navigation, separate from the site title; the first visit follows the browser preference. The article's collapsible table of contents uses an indented list without bullets.

## Preview side by side

**Jekyll**, from the original `docs` worktree:

```sh
bundle install
bundle exec jekyll serve --host 127.0.0.1 --port 4000
```

**Hugo**, from the `docs-hugo-prototype` worktree. Install [Hugo](https://gohugo.io/installation/macos/) if needed (`brew install hugo` on macOS; tested with standard Hugo 0.172.0):

```sh
git submodule update --init -- _hugo/themes/PaperMod
hugo server --source _hugo --bind 127.0.0.1 --port 1313 \
  --baseURL http://127.0.0.1/ --buildDrafts --renderToMemory
```

| | Jekyll baseline | Hugo prototype |
| --- | --- | --- |
| Home | <http://127.0.0.1:4000/> | <http://127.0.0.1:1313/> |
| Same article URL | <http://127.0.0.1:4000/pandas-json-performance/> | <http://127.0.0.1:1313/pandas-json-performance/> |

## Why PaperMod

[PaperMod](https://themes.gohugo.io/themes/hugo-papermod/) gives us system-aware dark/light mode, a compact chronological index, and a single-column reading layout with a collapsible table of contents. The same cover photo and credit now sit below the title instead of behind it. The list doesn't require a photo on every post, so it can accommodate short notes as well as long articles. There is a small local stylesheet, but no theme fork or Node build. The theme is pinned to commit `1181196`; the `v8.0` release did not build with the tested Hugo version.

[Hugo Bear Blog](https://themes.gohugo.io/themes/hugo-bearblog/) is a lighter alternative if you'd rather have a text-first site with less visual framing. I would start with PaperMod for the longer technical articles and keep the custom CSS small.

## Try search

Open <http://127.0.0.1:1313/search/> and try `pandas` (title) or `orjson` (body text). [PaperMod's built-in search](https://github.com/adityatelange/hugo-PaperMod/wiki/Features#search-page) uses Fuse.js in the browser and a Hugo-generated JSON index. It needs JavaScript but no search service or Node build. The search page isn't an article or a feed item; only the one migrated article is indexed in a normal prototype build. A draft-enabled preview can also index local drafts, so keep that server local and don't use `--buildDrafts` for publishing.

## Edit or add a post

- **Edit:** change `_hugo/content/posts/pandas-json-performance.md` in the prototype, rather than the dated `_posts/` file in Jekyll. The Hugo server watches for edits and reloads the browser. Fenced Python blocks stay unchanged; captioned figures use Hugo's `figure` shortcode instead of a Liquid include. Existing image URLs are reused from the repo's `assets/images/` directory.
- **Write:** from the prototype worktree root, run `hugo new content --source _hugo posts/my-next-post.md`. The archetype creates a dated Markdown draft. Edit its title, summary and body, then preview at `http://127.0.0.1:1313/posts/my-next-post/`. New posts don't need dates in their filenames. If a deleted draft still responds at its old URL during preview, restart the server.
- **Make it publishable:** set `draft: false` when ready, keeping the date no later than the intended publication time. A normal build omits drafts; `--buildDrafts` is for preview only. New posts use `/posts/<filename>/`; `url:` pins an explicit legacy path for a migrated post. Nothing in this worktree publishes to GitHub Pages.

To check a production-style build locally (from the prototype worktree root; `bundle install` first if needed for the existing checker):

```sh
out=$(mktemp -d)
hugo --source _hugo --destination "$out" --panicOnWarning
bundle exec ruby .github/scripts/check-site.rb "$out"
```

## Importer and follow-up

I tested [`hugo import jekyll`](https://gohugo.io/commands/hugo_import_jekyll/) against a temporary clean export. It extracted dates and slugs and copied the post bodies, but left the Liquid figure includes and theme-specific header/excerpt fields intact. It did not bring over About, the custom 404, or the assets. In the working checkout it also tried to import fixture posts from `vendor/`. With three posts and an intentional redesign, hand-porting the content and verifying each route is less work than cleaning up importer output.

If this direction is approved:

1. Port the two remaining posts and About; customize the 404. Verify `/`, `/about/`, `/404.html`, `/feed.xml`, `/sitemap.xml`, `/ml-model-selection/`, `/pandas-json-performance/`, and `/challenges-building-data-driven-orgs/`. The prototype already generates a 404, feed and sitemap, but feed behavior (including existing subscribers) and the custom 404 still need review.
2. Inventory and check every existing public image and PDF URL, including `/assets/docs/thesis_ds.pdf`; check heading anchors, math rendering and highlighting with the remaining articles in both themes. If we keep the prototype's search for the full site, verify the index excludes drafts and any pages you don't want searchable.
3. Review a proposed cutover before touching production: add a Hugo PR build and route/asset checks while Jekyll still deploys, pin Hugo and the theme, and record the known-good Jekyll revision. After approval, switch the existing GitHub Pages Actions deployment to the validated Hugo artifact in one reviewable change, with no second deploy workflow competing for Pages. Smoke-test live URLs, assets, feed and sitemap. If verification fails, revert that change and rerun the restored Jekyll deployment, then check those URLs again.

Hugo references: [server](https://gohugo.io/commands/hugo_server/), [archetypes](https://gohugo.io/content-management/archetypes/), [front matter](https://gohugo.io/content-management/front-matter/), [figures](https://gohugo.io/shortcodes/figure/), [syntax highlighting](https://gohugo.io/content-management/syntax-highlighting/), [mounts](https://gohugo.io/configuration/module/#mounts), [Pages deployment](https://gohugo.io/hosting-and-deployment/hosting-on-github/).
