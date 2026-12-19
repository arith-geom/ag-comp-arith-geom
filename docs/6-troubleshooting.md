# Troubleshooting website changes

## My edit is missing

1. Reopen the entry in Pages CMS and check that your saved text is there. Changes on a branch other than `main` appear on the website only after they reach `main`.
2. Open [website deployments](https://github.com/arith-geom/ag-comp-arith-geom/actions/workflows/pages.yml) and find the run for your change by its time and description. A separate weekly audit or a check on a pull request does not tell you whether your edit was published.
3. Check the run status. If it is waiting or running, give it a few minutes. If it was cancelled, check whether a newer save started another run.
4. After a successful deployment, reload the [live site](https://arith-geom.github.io/ag-comp-arith-geom/) in a new tab. Check the relevant list and detail page.

If your edit was saved by mistake, follow [Recovering changes](recovering-changes.md).

## A check failed

Open the failed run, select the job marked with a red cross and expand the failed step. Look for the first error that mentions a filename or field. A later line saying the process exited with code 1 only tells you the check failed.

A failed build stops that run before deployment. A check that runs **after** deployment can fail even when the update is already live. Check the deployment step and the live page before trying to undo an edit.

| Message or symptom | What to do |
| --- | --- |
| `path contains unsafe characters` | Use a filename such as `max-mustermann-cv.pdf`. Use letters A–Z, numbers, dots, hyphens or underscores. |
| `upload exceeds the 5 MB limit` | This blocks publication. Compress the file and replace the oversized upload. The check scans the whole uploads folder, including files no longer linked from a page. |
| `unsupported upload type` or `file content does not match` | Export a real PDF or supported image. Changing only the filename extension will not convert a file. See [Uploading files](uploading-files.md). |
| `expected non-empty text` or `field is required` | Reopen the named entry. For example, `_data/publications.yml.publications[5].title` refers to the fifth publication’s title in the saved list. |
| Duplicate name, title or address | Check for a repeated entry. Two titles that differ only in punctuation may produce the same page address. Ask the administrator before renaming an existing page that others may have linked to. |
| A previously published address is missing | Restore the original [URL slug](README.md#rename-a-published-entry). For a course, also check the year and term. |
| A citation is missing an author | Compare the full [Author list](3-managing-publications.md#check-authors-and-citations) with the original document. A partial list takes priority over the legacy credit. |
| Broken link or missing image | Check the selected file and the spelling and capitalization of its path. Test external links yourself, since a successful build does not guarantee that another website is available. |

The [editorial report](developers/maintenance.md#review-editorial-findings) flags records worth checking. Verify each suggestion against the original source before editing. A report finding alone does not mean a deployment failed.

After correcting the content, save once and follow the new deployment. If the file itself is invalid, the editor will not open, or the error concerns a build tool, send the site administrator the run link, the affected page and the first error message. Leave out passwords and other private information.

[Editor guide](README.md) · [Screenshots of build checks](https://arith-geom.github.io/ag-comp-arith-geom/docs/cms-gallery/#error-detection-and-builds)
