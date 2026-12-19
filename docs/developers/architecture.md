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

Member names and publication titles determine their page URLs. A teaching URL also
contains the year and semester. Punctuation and accents can disappear during conversion
to URL segments, so distinct titles can produce the same path. Before renaming a
record, compare the old and new paths, update internal links and check existing public
references. The [shortlink generator](../../_plugins/shortlink_generator.rb) handles
single path segments. A nested old URL needs its own migration plan.

After a routing change, check the overview, detail page and `_site/search-index.json`
for the same destination. Follow the [testing guide](testing.md) before deploying.
