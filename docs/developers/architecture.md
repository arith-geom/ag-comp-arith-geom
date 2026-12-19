# How the website is built

Pages CMS writes repository files. Jekyll reads those files at build time and
generates a static site in `_site/`. GitHub Pages serves that output. Make changes
in the source files because the next build replaces the generated pages.

## Follow a change

| If you need to change… | Start here |
| --- | --- |
| The fields an editor sees and where uploads go | [Pages CMS configuration](../../.pages.yml) |
| The homepage | [Home data](../../_data/home.yml) and [root template](../../index.md) |
| A list or overview | [Page templates](../../_pages) and [teaching overview](../../_teaching/index.md) |
| A detail page | [Generators](../../_plugins) and [layouts](../../_layouts) |
| Shared markup, styles or behavior | [Includes](../../_includes), [SCSS](../../_sass) and [JavaScript](../../assets/js) |
| Search results | [Index generator](../../_plugins/search_index_generator.rb) and [search interface](../../assets/js/site-search.js) |

For example, a publication starts in the `publications` list in
[publications.yml](../../_data/publications.yml). The [overview](../../_pages/publications.md)
and [detail generator](../../_plugins/publication_generator.rb) consume the data separately.
When adding a field, decide where it should appear, whether it belongs in search and
what an older record without that field should display. Update the CMS definition,
validator, relevant templates and editor guide together. Test a record with and without
the field before rolling it out.

## Keep URLs stable

The site lives under `/ag-comp-arith-geom`, configured in [`_config.yml`](../../_config.yml).
Use Liquid’s `relative_url` filter for site links and assets, for example
`{{ '/members/' | relative_url }}`. Use `absolute_url` when metadata requires a full URL.
Avoid adding the project prefix twice.

Use the [route helpers](../../_plugins/content_routes.rb) in generators and Liquid.
Member names and titles supply default slugs. Set an explicit `slug` to preserve
the final URL segment before renaming a record. Teaching paths also include the
year and semester. Compare built paths with the [published detail URLs](../../scripts/detail_urls.txt)
and add new paths to that baseline as they ship. Investigate a missing URL before
retiring it. The [shortlink generator](../../_plugins/shortlink_generator.rb) handles
single path segments. A nested old URL needs its own migration plan.

After a routing change, check the overview, detail page and `_site/search-index.json`
for the same destination. Follow the [testing guide](testing.md) before deploying.

## Publication data and downloads

Each `author_list` row has a published `name` and an optional `member_id` equal
to the member's profile slug. Preserve legacy `authors` prose until the full
credit is verified. Use `journal_name` for the journal alone and `journal_details`
for a formatted citation. The [citation generator](../../_plugins/citation_exports.rb)
uses normalized publication data to build `citation.bib` and `citation.ris` under
each publication URL. Check both exports against the original source.

## English and German pages

The [German page generator](../../_plugins/german_pages.rb) maps the seven English
navigation paths to German paths. [German text](../../_data/german.yml) supplies
titles and introductions. Both versions use the same page layouts and records.
Detail pages keep their slugs under the corresponding German section. The
[link helper](../../_plugins/project_links.rb) maps internal links to their
German counterparts while keeping the English switch and download paths intact.
Original academic material is shared. The [research translations](../../_includes/german)
use the same formulae as the English articles. Check both language switches,
search results and download links after changing a template.
