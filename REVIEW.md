# Local migration review

| | Original Jekyll | Hugo migration |
| --- | --- | --- |
| Home | <http://127.0.0.1:4001/> | <http://127.0.0.1:1314/> |
| About | <http://127.0.0.1:4001/about/> | <http://127.0.0.1:1314/about/> |
| Model selection | <http://127.0.0.1:4001/ml-model-selection/> | <http://127.0.0.1:1314/ml-model-selection/> |
| Search | — | <http://127.0.0.1:1314/search/> |

Hugo replaces Minimal Mistakes' wide, image-backed headers with PaperMod's single-column layout and captioned covers below the title. The homepage is a compact post index with GitHub and LinkedIn links in the intro, not the footer. About keeps its biography, profile photo, social links and thesis download. The posts keep their published URLs, heading and footnote anchors, illustrations and code. Hugo adds a collapsible, bullet-free TOC, a labeled mode button, and browser search. The feed stays Atom at `/feed.xml`, with unchanged IDs, permalinks and publication timestamps for the existing entries. The sitemap includes the new navigation and taxonomy pages as well as the preserved routes.

The comparison build used the clean `gh-pages` checkout at `a39ae31d0df2a2d0553e642736e6dc62fe3f4c8a`. With that checkout's Ruby bundle already available, reproduce the baseline without building into it:

```sh
# From this migration worktree
migration=$PWD
mkdir -p .review
(cd ../docs && JEKYLL_ENV=production bundle exec jekyll build \
  --destination "$migration/.review/jekyll" --disable-disk-cache \
  --baseurl '' --strict_front_matter)
python3 scripts/check-site.py --baseline .review/jekyll
python3 -m http.server 4001 --bind 127.0.0.1 --directory .review/jekyll
```

The simple Jekyll preview serves its generated custom page at `/404.html`; it doesn't use it as the response to arbitrary missing URLs. Hugo's preview does. Jekyll's existing Sass deprecation warnings remain non-blocking. The current content has no TeX equations; the checker exercises math with an isolated fixture. Native MathML targets modern browsers; external links and live feed-reader behavior are not tested by the offline checker.

## Proposed Pages cutover — after approval only

1. Confirm the last successful Pages deployment and record its SHA and artifact, if retained. The known-good Jekyll source for this review is **`a39ae31d0df2a2d0553e642736e6dc62fe3f4c8a`**; keep it reachable and re-confirm immediately before cutover. Keep Pages configured for **GitHub Actions** and continue deploying Jekyll while reviewing Hugo. If CI is wanted before cutover, use a build-only check without deploy permissions.
2. In one approved cutover PR, replace the existing Jekyll build steps with a checkout that initializes the pinned PaperMod submodule, pinned Hugo `0.172.0`, and `python3 scripts/check-site.py`. Build a fresh production artifact with `hugo --baseURL https://dschoenleber.github.io/ --panicOnWarning` and no draft flags. Upload only the Hugo output. Retain the single Pages deployment path, production-branch guard, Pages environment and deploy permissions; PRs validate but never publish. Land the migration and workflow swap together, preferably as one squash commit for straightforward rollback. **The local review branch is not deployable as-is:** its unchanged Jekyll workflow still expects the removed Jekyll files.
3. After the approved deployment, smoke-test all preserved routes, an arbitrary missing URL (custom body and HTTP 404), assets including the thesis PDF, post anchors, canonical links, sitemap, the Atom document and entry IDs, search and absence of drafts. Check at least one existing feed-reader subscription for duplicate or missing entries.
4. If checks fail, revert the entire cutover commit on `gh-pages` (for a squash commit: `git revert <cutover-sha>`; for a merge commit: `git revert -m 1 <cutover-merge-sha>`). This restores the Jekyll source **and** deploy workflow without rewriting history. If intervening changes make the revert unsuitable and an exact restore is approved, create a recovery branch from current `gh-pages`, restore the known-good tracked tree with `git restore --source=a39ae31d0df2a2d0553e642736e6dc62fe3f4c8a --staged --worktree -- .`, check `git diff --cached --exit-code a39ae31d0df2a2d0553e642736e6dc62fe3f4c8a`, then commit and land that recovery. After the revert or restore, let `gh-pages` trigger **Check and deploy Jekyll**, or dispatch it manually on `gh-pages`. Verify the restored live site and feed before retrying Hugo.
