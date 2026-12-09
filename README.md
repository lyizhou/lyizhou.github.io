# 2θ Lab · 2ThetaLab

Public build log for a **Personal Agent OS** — a personal AI operating system
made of plain text, Git, CLI, and role-scoped specialized agents. A zero-build,
zero-dependency static site in a warm-paper Swiss editorial grid, deployed at
[2thetalab.com](https://2thetalab.com/).

## Stack

Pure HTML5, CSS3, and vanilla JavaScript. No frameworks, no bundler, no CDN
fonts, no runtime dependencies. The bilingual EN / 中文 toggle is client-side
with `localStorage` persistence and `?lang=en|zh` URL overrides. The static HTML
is the complete English experience; Chinese switches at runtime.

## Structure

```
index.html          Single-page site
styles.css          Editorial grid, palette, responsive rules
app.js              EN/zh dictionaries, language toggle, runtime SEO, filters
studio/             Commercial video landing page (HTML, CSS, JS, local media)
favicon.svg         2ThetaLab geometric mark
og-card.png         Social card, 1200×630
robots.txt          Crawler policy + sitemap pointer
sitemap.xml         Canonical URLs for the homepage and /studio/
llms.txt            AI-search and agent index for the brand, five layers, tools
scripts/build_og.py Generates og-card.png with headless Chrome
scripts/verify.py   Quality gates + verification screenshots
```

## Local preview

```sh
python3 -m http.server 8000
# http://localhost:8000/
# http://localhost:8000/studio/
# http://localhost:8000/?lang=zh
```

## Verify

```sh
python3 scripts/verify.py
```

Checks asset existence, PNG dimensions, forbidden CDNs, EN/zh dictionary
parity, domain migration, JSON-LD, XML, internal-name boundaries, and every
external link. Renders screenshots into `/tmp/2thetalab-verify/`:

- `/tmp/2thetalab-verify/desktop-en-1440.png`
- `/tmp/2thetalab-verify/desktop-zh-1440.png`
- `/tmp/2thetalab-verify/mobile-en-390.png`
- `/tmp/2thetalab-verify/mobile-zh-390.png`
- `/tmp/2thetalab-verify/studio-en-1440.png`
- `/tmp/2thetalab-verify/studio-zh-1440.png`

Use `python3 scripts/verify.py --no-screenshots` for the static checks only.

## Rebuild the social card

```sh
python3 scripts/build_og.py
```

Uses `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome` in
headless mode. No image libraries required.

## Deploy

The repository is a plain GitHub Pages site bound to `2thetalab.com` via `CNAME`:
push `main` and serve from the repository root. No build step and no Actions
workflow required.

## License

Site copy and design © 2026 2ThetaLab. Product names and linked repositories
retain their own licenses.
