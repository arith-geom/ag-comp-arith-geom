# Managing shortlinks

A shortlink gives readers a stable address that sends them to a page or document. For example, a shortlink named `seminar-notes` would create `https://arith-geom.github.io/ag-comp-arith-geom/seminar-notes/`.

## Add a redirect

1. Open **Shortlinks** in Pages CMS. In the **Redirects** list, add an item.
2. In **Short Slug**, enter one unused name, such as `seminar-notes`. Lowercase letters, numbers and hyphens work well. Leave out slashes, spaces and the website address. Avoid existing pages such as `members` or `teaching`.
3. Set **Target URL** to the final destination. For a page on this site, use a path such as `/teaching/` and leave out the project prefix `/ag-comp-arith-geom`. For another site, enter the complete address, such as `https://www.uni-heidelberg.de/en`.
4. Use **Editor Note** if you need to explain where the link is used. The redirect page omits this note, but the public repository stores it. Keep confidential information, access codes and private invitations out of every field.
5. Save the form. After [deployment](6-troubleshooting.md), open the full shortlink in a new tab and check that it reaches the intended destination.

## Change a destination

When a document moves, edit the existing **Target URL** and keep the **Short Slug** unchanged. Anyone using the printed or bookmarked address will still reach the document. Point directly to the final page to avoid redirect loops.

[Editor guide](README.md) · [Recovering changes](recovering-changes.md)
