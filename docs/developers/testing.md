# Testing changes

Complete [local setup](../../README.md) first. Run commands from the repository root.
Rake picks up `.venv/bin/python` automatically. Set `PYTHON` to select a different
interpreter with the packages from [requirements-dev.txt](../../requirements-dev.txt).

## Choose a check

| Change | Command |
| --- | --- |
| CMS records or uploads | `bundle exec rake validate` |
| YAML or SCSS | `bundle exec rake lint:yaml lint:styles` |
| Python validators or Ruby plugins | `bundle exec rake test` |
| Templates, URLs, metadata or page resources | `JEKYLL_ENV=production bundle exec rake site` |
| One browser project during development | `npm run test:e2e -- --project=desktop-chromium` |

See the [Rakefile](../../Rakefile) for the full task definitions. HTMLProofer checks
internal paths with the project prefix removed. It skips external destinations and
fragment IDs. Open any changed off-site links and test anchor navigation separately.

## Reproduce the site checks

Stop any server using port 4000, then run both commands in order.

```bash
JEKYLL_ENV=production bundle exec rake check && PREBUILT_SITE=1 npm run test:e2e
```

The second command serves the output of the first. Rerun the build after a source
change to avoid testing stale HTML. [Playwright](../../playwright.config.js) uses
Chromium for desktop and both mobile profiles. The iPhone profile emulates a mobile
viewport in Chromium. Check actual Safari separately for Safari-specific behavior.

## Debug a failure

1. Find the first failing command in the job log. For a content error, match the
   reported file and field to the changed YAML record.
2. For an incorrect page, inspect the corresponding `_site/…/index.html` and compare
   the generated link with its target. Resolve links under the project path.
3. For a browser failure, inspect the screenshot or trace under `test-results/`.
   Run `npx playwright show-trace` and open the saved `trace.zip` in the viewer.
4. Add a regression case that fails on the old behavior. Rerun the focused check,
   then the full site checks before sharing the change.

Dependency audits and Lighthouse have [separate workflows](maintenance.md).
