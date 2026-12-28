# Saz Works — AI engineering studio

Company page for **Saz Works**, the freelance AI engineering studio of Andrés Rubio del Saz.

Live at: https://andresrubio.github.io/sazworks
Final home: https://sazworks.com (all canonical and Open Graph URLs already point there).

Plain HTML/CSS/JS. No build step, no dependencies. Open `index.html` in a browser to preview.

## Files

| File | Purpose |
| --- | --- |
| `index.html` | The whole page in English. Content lives in the markup. |
| `es/index.html` | Spanish version, same structure. Keep both in sync when editing copy. |
| `styles.css` | Single stylesheet, dark theme, responsive, print-safe. |
| `script.js` | Progressive enhancement only: scroll reveal, active nav, mobile menu. |
| `legal/index.html`, `es/legal/index.html` | Legal notice and privacy (LSSI + GDPR). The NIF and address lines are commented out until both are available. |
| `assets/` | Logo SVGs (`logo.svg`, `logo-light-bg.svg`, `logo-mark.svg`, `logo-mono.svg`), Open Graph image (`og.svg` source, `og.png` export), app icons. |
| `favicon.svg`, `favicon.ico` | Tab icons. |
| `scripts/check.sh` | Checks HTML, links, anchors, the domain and EN/ES structure. |
| `scripts/build_site.sh` | Lists the files that get published. Add new site files here. |
| `.github/workflows/deploy.yml` | Publishes to GitHub Pages on every push to `main`. |
| `.nojekyll` | Stops GitHub running Jekyll over the files. |

## Check

```bash
scripts/check.sh
```

Needs `python3` (3.9+) and `node`. No dependencies to install.

## Deploy

`.github/workflows/deploy.yml` runs the check on every push to `main`, then publishes the files
listed in `scripts/build_site.sh` to GitHub Pages. The repo
must be public (or on a paid plan), and Pages must be set once to **Source: GitHub Actions**
under Settings → Pages.

## Custom domain (sazworks.com)

1. Add a file named `CNAME` at the repo root containing `sazworks.com`, commit and push.
2. At the registrar, add `A` records for the apex pointing to 185.199.108.153,
   185.199.109.153, 185.199.110.153 and 185.199.111.153, and a `CNAME` record
   `www → andresrubio.github.io`.
3. In Settings → Pages, enter the custom domain and enable *Enforce HTTPS*.

## Brand assets

Everything starts from `assets/og.svg` and `assets/logo*.svg`. If you change the accent
colour, edit the hex values in those SVGs and re-export the PNGs:

```bash
# headless Chrome: loads the web fonts and keeps 1200x630 (Quick Look makes a square)
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --force-device-scale-factor=1 \
  --window-size=1200,630 --virtual-time-budget=10000 --screenshot="$PWD/assets/og.png" "file://$PWD/assets/og.svg"
qlmanage -t -s 180 -o /tmp/ic favicon.svg && cp /tmp/ic/favicon.svg.png assets/apple-touch-icon.png
```

## Testimonials

Both `index.html` and `es/index.html` contain a commented-out `#testimonials` section
before the FAQ. Uncomment it once you have real quotes. Never publish invented ones.

## Booking link

The "Book a call" buttons are `mailto:` links. When you set up Calendly / cal.com, replace
every `href="mailto:..."` whose class is `cta` with the booking URL.
