# Deploying to GitHub Pages

Use [GitHub Actions](https://github.com/arith-geom/ag-comp-arith-geom/actions)
to find the run for the exact commit you are investigating. Several workflows can
run for one revision. Compare the commit ID with the edit before interpreting a result.

## From review to publication

1. A pull request runs [CI](../../.github/workflows/ci.yml) to check the source,
   build the site and exercise the generated pages in Playwright. Review the separate
   dependency and Lighthouse results as well. A pull request does not publish the site.
2. A push to `main`, including a CMS commit on that branch, starts the
   [Pages workflow](../../.github/workflows/pages.yml). It reuses CI and uploads
   the tested `_site/` output as a Pages artifact.
3. The deployment job publishes that artifact after the build checks pass.
   It then requests the live `robots.txt` and `sitemap.xml` and checks for the
   sitemap declaration.

Use the manual **CI** workflow to validate a branch without publishing it.
A manual run of **Deploy Jekyll site to GitHub Pages** can publish changes.

## Diagnose a failed run

| Stage | What to do |
| --- | --- |
| Validation, build or browser checks | This run did not publish a new artifact to the website. [Reproduce the checks](testing.md), correct the source and verify the new run. |
| Upload or deployment | Inspect the failing step and the GitHub Pages environment for the last successful deployment. Check whether a newer run superseded this one. |
| Live verification | The new version may already be public. Open the affected URL, check the deployment URL and inspect the live robots and sitemap responses before deciding whether to revert. |

If a published change is wrong, follow the [recovery guide](../recovering-changes.md).
Verify the corrected page and its incoming links after the new deployment. For URL
or indexing changes, use the [search visibility checklist](../search-visibility.md).
