# Maintaining the site

## Review editorial findings

The [editorial workflow](../../.github/workflows/editorial-report.yml) runs on
pull requests, monthly and on manual dispatch. Download the `editorial-report`
artifact and open `editorial-report.txt`. To review locally after [setup](../../README.md),
run `.venv/bin/python scripts/editorial_report.py`.

The default report runs offline. For an optional metadata comparison, select
`verify_dois` on a manual run or add `--verify-dois` locally. This sends DOI
identifiers to Crossref or DataCite. Compare discrepancies with the document
and publisher record. A preprint and journal article may have different years.
The report leaves the source files unchanged.

## Back up and recover source files

Before a bulk edit, back up the committed branch from a complete clone. From the
repository root, run the following in Bash and keep the verified bundle outside
the working copy in access-controlled storage.

```bash
backup="../ag-site-$(git rev-parse --short HEAD).bundle"
git bundle create "$backup" HEAD
git bundle verify "$backup"
git bundle list-heads "$backup"
```

Compare the listed commit with `git rev-parse HEAD`. A bundle includes committed
uploads and history. Unsaved CMS drafts, uncommitted files, GitHub settings and
credentials need separate recovery arrangements.

To inspect a backup, use `git clone "$backup" ../ag-site-review` in a shell where
`backup` points to the bundle. Compare the recovered data with the latest branch.
Restore only the affected entries in a new change, preserve IDs and later edits,
and [test the result](testing.md). The [editor recovery guide](../recovering-changes.md)
also covers individual records.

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

## Before a long maintenance break

Assign a maintainer who can access GitHub Actions, Pages CMS and Search Console.
After deploying, open the live homepage, a course, a publication download and the
German overview. Verify the sitemap in Search Console and check a CMS edit on a
non-production branch before publishing new material.

GitHub can [disable scheduled workflows after 60 days of inactivity](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows)
in public repositories. A disabled audit cannot create a failure issue. Use a
monitor outside Actions to check the homepage, robots.txt and sitemap daily.
Check the latest weekly audit and monthly reports as well. If a workflow is
disabled, open Actions, select the workflow, enable it and run it manually when
available. Check the default branch and the run logs before closing alerts.
Review Dependabot updates and runtime support dates at least quarterly.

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

## Check sitemap reporting

The build publishes `sitemap.xml` and a plain-text `sitemap.txt` derived from the
same canonical URLs. The deployment job compares both live files. If Search
Console reports a fetch failure, open the sitemap's details and test the URL
live. Check the exact property and path before submitting the text version.
Submission confirms receipt. Check the discovered page count separately.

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
