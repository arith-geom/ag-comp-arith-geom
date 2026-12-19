# Maintaining the site

## Resolve a dependency alert

The [dependency workflow](../../.github/workflows/dependency-audit.yml) runs on
pull requests, on Mondays and on manual dispatch. A scheduled failure opens or updates
the weekly audit issue. Check both audit steps and distinguish a setup or network
failure from a package advisory.

Run both commands from the repository root after [local setup](../../README.md).

```bash
bundle exec bundler-audit check --update
npm audit --audit-level=high
```

The npm command reports lower severities too. High or critical findings fail the check.
Identify the affected package and its parent dependency. Prefer the smallest compatible
upgrade that resolves the advisory, then inspect the lockfile changes. Run `bundle install`
and `npm ci` against the updated files, repeat both audits and run the
[site checks](testing.md). Close the weekly issue after confirming a passing workflow
on the corrected revision. Use the [security policy](../../SECURITY.md) for private reports.

## Review uploads and archived files

Run `bundle exec rake audit:assets` for a summary. To inspect the full inventory,
download the [asset inventory workflow](../../.github/workflows/asset-inventory.yml)
artifact or write a local report outside the site source.

```bash
.venv/bin/python scripts/audit_assets.py --json ../asset-inventory.json
```

A missing source reference can still be an externally shared course link. Before
moving or removing a document, check its published URL, generated pages and course
materials. Confirm any replacement with the content owner, especially when a file’s
contents disagree with its extension. See the [upload guide](../uploading-files.md).

## Check external links

The [external link check](../../.github/workflows/external-links.yml) runs monthly
and on manual dispatch. It runs separately from publishing so an unavailable
university server cannot block a CMS edit. Verify reported failures in a browser
before replacing a URL. Some archives rate-limit or block automated requests.

## Investigate a performance regression

The [Lighthouse workflow](../../.github/workflows/lighthouse.yml) audits the home,
publications and teaching pages. Download `lighthouse-results` from the run, extract
the JSON files into a directory outside the repository and compare them with a
successful run of the same page. For example, if the files are in a sibling directory,
run the same [budget checker](../../scripts/check_lighthouse.py) locally.

```bash
.venv/bin/python scripts/check_lighthouse.py ../lighthouse-results/*.json
```

Look at the slowest resource, layout shifts and main-thread work before changing
a threshold. Recheck mobile layout, mathematics and keyboard navigation after
changing shared styles or scripts.
