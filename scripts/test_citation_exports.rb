#!/usr/bin/env ruby
# frozen_string_literal: true

require 'minitest/autorun'
require 'jekyll'
require 'bibtex'
require 'tmpdir'
require_relative '../_plugins/citation_exports'

class CitationExportsTest < Minitest::Test
  URL = 'https://example.org/group/publications/test-paper/'

  def test_article_round_trips_and_preserves_math_and_utf8_names
    citation = Jekyll::Citation.new({
      'title' => 'On $\mathrm{GL}_3$ & $U$',
      'year' => 2025, 'journal_name' => 'Math Journal', 'doi' => '10.1234/test',
      'author_names' => ['G. Böckle', 'Peter Gräf'], 'schema_type' => 'ScholarlyArticle'
    }, URL)
    entry = BibTeX.parse(citation.bibtex)['ag-test-paper']
    assert_equal :article, entry.type
    assert_equal %w[Böckle Gräf], entry.author.map { |name| name.last.to_s }
    assert_includes citation.bibtex, 'On $\mathrm{GL}_3$ \& $U$'
    assert_equal URL, entry.url.to_s
    assert_equal [
      'TY  - JOUR', 'TI  - On $\mathrm{GL}_3$ & $U$', 'AU  - G. Böckle', 'AU  - Peter Gräf',
      'PY  - 2025', 'JO  - Math Journal', 'DO  - 10.1234/test', "UR  - #{URL}", 'ER  - ', ''
    ].join("\r\n"), citation.ris
  end

  def test_ambiguous_prose_and_empty_metadata_are_not_exported_as_authors_or_journals
    citation = Jekyll::Citation.new({
      'title' => "Notes } & 50%\nAU  - not an author", 'authors' => 'Joint with X, 2021, pp. 3-4',
      'journal_name' => ' ', 'schema_type' => 'ScholarlyArticle'
    }, URL)
    assert_equal :misc, BibTeX.parse(citation.bibtex)['ag-test-paper'].type
    assert_includes citation.bibtex, 'Notes {\textbraceright} \& 50\%'
    refute_match(/^  (author|journal) =/, citation.bibtex)
    refute_match(/^(AU|JO)  -/, citation.ris)
  end

  def test_paths_follow_the_publication_permalink_and_exclude_the_project_prefix
    Dir.mktmpdir do |dir|
      site = Jekyll::Site.new(Jekyll.configuration(
        'source' => dir, 'destination' => File.join(dir, '_site'), 'disable_disk_cache' => true,
        'url' => 'https://example.org', 'baseurl' => '/group', 'quiet' => true
      ))
      page = Struct.new(:url, :data).new('/publications/stable/', {
        'title' => 'Changed title', 'schema_type' => 'Book', 'isbn' => '978-3-319-03847-6'
      })
      site.config['generated_publications'] = [page]
      Jekyll::CitationExports.new.generate(site)
      assert_equal '/publications/stable/citation.bib', page.data['bibtex_url']
      assert_equal '/publications/stable/citation.ris', page.data['ris_url']
      assert_equal 2, site.pages.size
      site.pages.each do |file|
        assert_equal false, file.data['sitemap']
        assert_equal false, file.data['render_with_liquid']
        assert_equal File.join(site.dest, file.url), file.destination(site.dest)
        assert_includes file.content, "https://example.org/group#{page.url}"
      end
      assert_includes site.pages.first.content, '@book{ag-stable'
      assert_includes site.pages.last.content, 'SN  - 978-3-319-03847-6'
    end
  end
end
