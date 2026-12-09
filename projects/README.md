# Standalone research project pages

Each project lives in its own directory with an `index.html` and its own assets:

```text
projects/
  sar-synthesis/
    index.html
    citation.bib
    figures/
  drone-behaviour-recognition/
    index.html
    assets/
    scripts/
    tests/
```

The build copies this directory unchanged to `dist/projects/`. A directory named
`projects/<slug>/` is published at `https://denisaqosja.github.io/projects/<slug>/`.
Keep styles, scripts, images and citations within the individual project directory.
Use relative paths for its local assets; do not import the portfolio's styles or
scripts. This keeps each page independent of the portfolio and other projects.

The SAR page was migrated from `denisaqosja/SAR_Synthesis_DDPM` at commit
`454e25f0aca1170da60bbc33d53e40067f7bba02`. Its HTML, figures and supporting
materials are preserved unchanged. The original repository remains available.

To link a publication to a project, add a `project_url` such as
`projects/sar-synthesis/` to its entry in `content/publications.json`. The existing
publication resource links on the homepage and Publications page will include it.

Build and verify with `python3 scripts/build.py` and `python3 scripts/check.py`.
For local preview, run `python3 -m http.server 8000 --directory dist` and open
`http://localhost:8000/projects/sar-synthesis/`.

The drone page was migrated from `denisaqosja/drone-behavior-recognition` at
commit `9d42b70dc618e2f107dc2837697c7e95ee400853`. All scientific images, videos,
predictions, styles and interaction scripts are preserved byte-for-byte. The
initial empty modal-image alt text now has a fallback description, and its README
explains the portfolio publishing workflow. Its homepage/project links use
`projects/drone-behaviour-recognition/`; future edits belong in this directory.

A project with `project_url` in `content/projects.json` links directly from the
homepage to its standalone page. `image_url` can reference that project's own
assets, avoiding a shared image dependency or duplicate preview files.

The former drone project URL is retained by
`redirects/drone-behavior-recognition/index.html`, copied to the deployment root.
It redirects to the new project page while retaining the query and section anchor.
After the standalone repository is removed, the account website serves this path.
