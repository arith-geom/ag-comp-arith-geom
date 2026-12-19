# AG Computational Arithmetic Geometry

[Visit the website](https://arith-geom.github.io/ag-comp-arith-geom/) of Prof. Dr. Gebhard Böckle’s
research group at Heidelberg University’s Interdisciplinary Center for Scientific Computing (IWR).
The group studies Galois representations, deformation theory, modular forms, L-functions,
Drinfeld modular forms and computational methods in number theory and arithmetic geometry.
Contact the group at [arithgeo@iwr.uni-heidelberg.de](mailto:arithgeo@iwr.uni-heidelberg.de).

## Edit the website

Use the [Pages CMS editor guide](docs/README.md) to update members, publications,
teaching and the [German overview pages](docs/5-managing-pages.md#german-pages).
See [publication credits and citation downloads](docs/3-managing-publications.md#check-authors-and-citations)
for BibTeX and RIS exports.
If an edit is missing from the live site, start with [troubleshooting](docs/6-troubleshooting.md).

## Local development

These commands target Bash on x86-64 Linux, including Ubuntu under WSL on Windows.
Use Ruby 3.4 with Bundler, Node.js 24 with npm and Python 3.12 with `venv` to match CI.
Install Git, a C/C++ compiler, Make and Ruby development headers for native gems.
The [Ruby lockfile](Gemfile.lock) targets `x86_64-linux-gnu`.

```bash
git clone https://github.com/arith-geom/ag-comp-arith-geom.git
cd ag-comp-arith-geom
bundle install
npm ci
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
npx playwright install --with-deps chromium
```

Playwright may request administrator access to install Linux system libraries.
If those libraries are already available, use `npx playwright install chromium`.

Run `bundle exec jekyll serve --watch` and open
[the local site](http://127.0.0.1:4000/ag-comp-arith-geom/).
Keep the project path in the URL. Restart the server after changing `_config.yml` or Ruby plugins.

Stop the preview with Ctrl+C before running the production checks from the repository root.

```bash
JEKYLL_ENV=production bundle exec rake check
PREBUILT_SITE=1 npm run test:e2e
```

Run the second command only after the first succeeds. It tests the files just built in `_site/`.

## Developer guides

| Task | Guide |
| --- | --- |
| Trace a CMS field through Jekyll to its published URL | [Architecture](docs/developers/architecture.md) |
| Run a focused test or debug a browser failure | [Testing](docs/developers/testing.md) |
| Follow a change from pull request to GitHub Pages | [Deployment](docs/developers/deployment.md) |
| Review editorial findings, back up sources, inspect assets or resolve audits | [Maintenance](docs/developers/maintenance.md) |
| Report a suspected vulnerability privately | [Security policy](SECURITY.md) |

## AI Assistance Disclosure

AI-assisted development tools have been used for parts of this repository's code,
tooling, tests, and documentation. Changes remain subject to human review and the
same validation and testing requirements as other contributions.
