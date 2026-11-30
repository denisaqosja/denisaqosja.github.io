# Standalone research project pages

Each project lives in its own directory with an `index.html` and its own assets:

```text
projects/
  sar-synthesis/
    index.html
    citation.bib
    figures/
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
