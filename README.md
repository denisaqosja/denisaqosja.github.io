# Denisa Qosja — research portfolio

A responsive academic website for GitHub Pages: profile, publications, three detailed code projects, and a public CV that opens in a new tab. The current design combines a compact academic profile inspired by Angel Villar-Corrales’s homepage with top navigation inspired by Ilyes Jaouedi’s portfolio.

The site works without a framework, runtime dependencies, accounts, or third-party assets. All essential content and navigation work without JavaScript. JavaScript adds a mobile navigation menu, citation copying, and an illustrative Doppler response slider.

## Preview

```bash
python3 scripts/build.py
python3 scripts/check.py
python3 -m http.server 8000 --directory dist
```

Open `http://localhost:8000`, or open `dist/index.html` directly. Direct file opening supports the complete site; clipboard behavior depends on browser permissions and falls back to selecting the citation.

## Publish on GitHub

Source repository: [denisaqosja/denisaqosja.github.io](https://github.com/denisaqosja/denisaqosja.github.io).

The included workflow builds and checks the site, then deploys only `dist/` to GitHub Pages. Publishing uses **Settings → Pages → Build and deployment → Source: GitHub Actions**.

Push source changes to `main` to deploy an update, or run **Deploy portfolio to GitHub Pages** from the Actions tab. Wait for a successful deployment before treating an update as live. The account-site address is `https://denisaqosja.github.io/`.

Publishing setup follows [GitHub’s Pages documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site). All local site links are relative, so the generated site can also be hosted in a project repository or opened locally.

## Update content

| File | Purpose |
| --- | --- |
| `content/profile.json` | Homepage biography, headline, profile links and keywords |
| `content/background.json` | Professional Background page: FHR research areas, earlier roles, education and technical expertise |
| `content/publications.json` | Publication metadata, summaries, links, BibTeX |
| `content/projects.json` | Project abstracts, repository links, descriptions, figures |
| `web/styles.css` | Typography, colors, responsive layouts, print styles |
| `web/main.js` | Mobile navigation, section scrolling, citation copy, Doppler illustration |
| `scripts/build.py` | Generates About, Professional Background, Projects, Publications and bibliography |
| `assets/` | Local photographs, diagrams, chart, and CV PDF for viewing in a new tab |
| `projects/<slug>/` | Self-contained research project webpages and their own assets, copied unchanged during the build; see [projects/README.md](projects/README.md) |

After editing, run the build and check commands. Push source changes to `main`; the workflow generates the published HTML. Generated `dist/` and temporary files are ignored by Git.

The published CV is the exact PDF explicitly selected by the user: `Resume_DenisaQosja.pdf`, copied to `assets/Denisa-Qosja-CV.pdf` without rewriting or reformatting. To update it, replace that asset with the user’s chosen PDF and rebuild the website. CV links include a content version so browsers load the replacement immediately. The older `scripts/build_cv.py` generator is not part of the publishing workflow and should not be used to replace this supplied PDF.

The optional `scripts/generate_figures.py` regenerates original research diagrams and charts using NumPy and Matplotlib. Figure generation is not needed for normal site builds or deployment.

## Content and verification

See [SOURCES.md](SOURCES.md) for provenance and figure interpretation. Professional history was drafted from the local English CV dated March 2026 and cross-checked against the public ORCID record. Review the current affiliation, dates, and contact details when updating the site. The published PDF was subsequently replaced with the exact current file explicitly supplied by the user; it is separate from the website’s profile data.

About presents Projects followed by a compact four-publication overview. The dedicated `publications.html` page contains the latest full-size scientific figures, complete bibliographic information, abstracts, BibTeX, citation copying, search, Google Scholar and bibliography downloads. Both publication views and the downloadable citations are generated from `content/publications.json`. Individual publication anchors remain available on both pages.

The integrity check verifies local resources, fragment links, page landmarks, image descriptions, SVG parsing, bibliography output, and PDF presence. Browser-based desktop/mobile visual verification was unavailable in the authoring session. Responsive rules are included; inspect the pages on desktop and mobile before the first public release.
