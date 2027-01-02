# Christoph Komenda — Open Source Ecosystem

A lightweight, accessible, local-first project directory hosted with GitHub Pages.

The portal presents 12 independently maintained projects, their installation guides, releases and community spaces. HACS catalog inclusions are recorded from the Home Assistant Community Apps distribution snapshot of 2026-12-29. Individual projects retain their own release and validation boundaries.

[![Build & deploy](https://github.com/ChristophKomenda/ChristophKomenda.github.io/actions/workflows/pages.yml/badge.svg?branch=main)](https://github.com/ChristophKomenda/ChristophKomenda.github.io/actions/workflows/pages.yml)

## Local development

Requires Python 3 (standard library only). No npm dependencies or third-party tracking.

```sh
python3 scripts/build.py
python3 scripts/check.py
python3 -m http.server 8000 --directory dist
```

Open http://localhost:8000. Edit `config/projects.json` to update the project directory; styles and client interactions live in `site/`.

## Deployment

The Pages workflow builds and deploys on pushes to `main`, daily, or manually from `main`. Pull requests targeting `main` build offline, validate the generated site, and upload a Pages artifact without deploying or using production metadata credentials. The deploy job alone has Pages write and OIDC permissions. Public GitHub star counts and latest stable tags are refreshed at build time when available. API failures degrade gracefully to the documented catalog/release snapshot without inventing counts. The website itself does not send GitHub API requests from visitors' browsers.

## Community

Use each project's Discussions and Issues for questions and bug reports. Report portal-specific feedback in this repository. Sponsorship is voluntary: https://github.com/sponsors/ChristophKomenda.
