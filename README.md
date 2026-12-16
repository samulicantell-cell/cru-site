# cru-site

Static landing page for Cru (cru.design). No build step: Vercel serves this folder as is.

- `index.html`: the page, exported from the Design canvas artboard LandingV3.
- `support.js`: the canvas runtime the page needs.
- `assets/`: example work and award logos. `fonts/`: self-hosted Inter and JetBrains Mono (SIL OFL).
- Favicons, `site.webmanifest`, `og-image.png`, `robots.txt`, `sitemap.xml` at the root.

Vercel: Framework preset "Other", no build command, output directory = repository root.
