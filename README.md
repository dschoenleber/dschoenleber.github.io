# Moving Upwards

A Jekyll blog using Minimal Mistakes, published at <https://dschoenleber.github.io/>.

## Preview locally

Install the Ruby version in [`.ruby-version`](.ruby-version), then run:

```sh
bundle install
bundle exec jekyll serve
```

Open <http://localhost:4000/>. Posts live in `_posts/`, standalone pages in `_pages/`, and images and downloads in `assets/`.

## Run the CI checks locally

```sh
JEKYLL_ENV=production bundle exec jekyll build --baseurl '' --strict_front_matter
bundle exec ruby .github/scripts/check-site.rb _site
```

The check verifies the homepage, 404 page, feed, sitemap, and same-site links and asset references in generated HTML. It runs offline and does not check external URLs or fragment anchors. Minimal Mistakes currently emits Sass deprecation warnings; they do not block the build.

## Publish

Open a pull request targeting `gh-pages` to run a production build and the site checks without deploying. A successful push to `gh-pages` publishes through GitHub Pages; you can also run **Check and deploy Jekyll** manually from the Actions tab with `gh-pages` selected. In the repository settings, **Pages → Build and deployment → Source** should be **GitHub Actions**.
