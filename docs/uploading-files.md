# Uploading and replacing files

Use an **Image** or **File** field in Pages CMS to attach a photo, paper, CV or course handout. Treat every upload as public. Check that you have permission to share it and remove private details, comments and tracked changes before uploading.

## Prepare the file

| Check | What the website accepts |
| --- | --- |
| Size | More than zero bytes and at most 5 MB (5,242,880 bytes) per file. Larger uploads fail validation. |
| Images | `.jpg`, `.jpeg`, `.png`, `.webp`, `.gif` or `.svg` |
| Documents | `.pdf`. Export the document as a PDF and open it to check the contents. Changing the extension alone will fail validation. |
| Names | Use letters A–Z or a–z, digits, hyphens, underscores and periods only. The same rule applies to folder names. |

For example, rename `Müller CV (2026).pdf` to `mueller-cv-2026.pdf`. You can still use the original spelling in the visible link label.

If a file is too large, resize the image or export a smaller PDF. For a paper already available online, consider adding the stable publisher or repository URL in **Links** instead.

## Attach a file

1. Open the relevant entry in [Pages CMS](https://pagescms.org/). For a portrait, open the member's photo field. For a paper or handout, open the publication or course and add an item to its PDF list.
2. Select an existing file or upload the prepared copy. Pages CMS stores new uploads in `assets/uploads/` and fills in the path. Leave that path as supplied.
3. Where a label is available, describe the download, for example **Lecture notes, week 3 (PDF)**. Save the entry.
4. Check the [deployment for your change](https://github.com/arith-geom/ag-comp-arith-geom/actions/workflows/pages.yml). Open the affected page on the [live website](https://arith-geom.github.io/ag-comp-arith-geom/) and follow the link. Check the actual document or photo, including its version.

## Replace a file without breaking other links

Upload the replacement under a new name such as `lecture-03-v2.pdf`. Select it in the intended entry, save and verify the result. Other entries and bookmarks can still use the original address. If readers need the same download address, ask a maintainer to check where the file is used before replacing it in place.

**A rejected upload can keep blocking publication.** The validator checks every file in `assets/uploads/`, even files no longer selected in an entry. If the error still names the old upload, send its path to a maintainer so they can check references and correct or remove that specific file.

[Troubleshooting](6-troubleshooting.md) · [Recovering changes](recovering-changes.md) · [Editor guide](README.md)
