# Website editor guide

Use [Pages CMS](https://app.pagescms.org/) to update the [Computational Arithmetic Geometry website](https://arith-geom.github.io/ag-comp-arith-geom/). If this is your first edit, start with [Getting started](1-getting-started.md). The [screenshot gallery](https://arith-geom.github.io/ag-comp-arith-geom/docs/cms-gallery/) shows where to find the forms.

## Choose a task

| I want to… | Guide |
| --- | --- |
| Add a profile, change a photo or move a member to alumni | [Members](2-managing-members.md) |
| List a paper, add a DOI or attach a PDF | [Publications](3-managing-publications.md) |
| Add a semester, course or lecture notes | [Teaching](4-managing-teaching.md) |
| Change the homepage, research, links or contact details | [Pages](5-managing-pages.md) |
| Edit the German version of an overview page | [German pages](5-managing-pages.md#german-pages) |
| Share a short URL that redirects to another page | [Shortlinks](8-shortlinks.md) |
| Prepare an image or PDF for upload | [Uploading files](uploading-files.md) |

## Rename a published entry

Before changing a name or title, open the **published detail page** and copy the final part of its address. For `/members/anna-mueller/`, copy `anna-mueller`. This part is called the **slug**.

1. In the same edit, put the old slug in **URL slug** for a publication or course, or **URL slug and member ID** for a person. Keep an existing slug unchanged. Leave this field blank for a new record unless you need a specific address.
2. Update the name or title. Keep a course in its original year and semester. Changing either changes the rest of its address.
3. Save and test the old link after deployment. If the editor rejects the old slug or you need to retire an address, ask a maintainer for help before publishing.

## When something goes wrong

- **My change is missing or a check failed.** [Find the relevant check and fix the error](6-troubleshooting.md).
- **I accidentally removed or changed content.** [Recover an earlier version](recovering-changes.md).

For local setup, tests and deployment, see the [developer instructions](../README.md).
