# frozen_string_literal: true

require 'minitest/autorun'
require 'json'
require 'jekyll'
require_relative '../_plugins/publication_generator'

class PublicationFieldsTest < Minitest::Test
  def publication(fields)
    Jekyll::PublicationPage.new(nil, '.', 'publications/test', fields).data
  end

  def metadata(fields)
    source = File.read(File.expand_path('../_layouts/publication_subpage.html', __dir__))
    template = Liquid::Template.parse(source[source.index('{% capture publication_json %}')..])
    site = Struct.new(:config, :filter_cache).new({ 'url' => 'https://example.org', 'baseurl' => '/group' }, {})
    page = publication({ 'year' => '2020', 'title' => 'Sample' }.merge(fields))
    html = template.render!({ 'page' => page.merge('url' => '/publications/test/') },
                            filters: [Jekyll::Filters], registers: { site: site })
    JSON.parse(html[/<script type="application\/ld\+json">(.*?)<\/script>/m, 1])
  end

  def test_free_text_credits_are_displayed_but_not_parsed_as_names
    credit = 'Joint with A. Author, Journal, 2021, published version'
    fields = { 'authors' => credit, 'type' => 'Article', 'journal_details' => 'Preprint, 183 pages' }
    assert_equal credit, publication(fields)['authors']
    assert_empty publication(fields)['author_names']
    record = metadata(fields)
    refute record.key?('author')
    refute record.key?('isPartOf')
  end

  def test_structured_authors_keep_order_and_member_identity
    fields = { 'type' => 'Article', 'authors' => 'Old credit', 'journal_name' => 'Example Journal',
               'author_list' => [{ 'name' => 'First Author', 'member_id' => 'first-author' },
                                 { 'name' => 'Last, First' }] }
    assert_equal ['First Author', 'Last, First'], publication(fields)['author_names']
    record = metadata(fields)
    assert_equal 'ScholarlyArticle', record['@type']
    assert_equal 'Example Journal', record.dig('isPartOf', 'name')
    assert_equal 'https://example.org/group/members/first-author/#person', record.dig('author', 0, '@id')
    assert_equal 'Last, First', record.dig('author', 1, 'name')
    refute record['author'].last.key?('@id')
  end

  def test_non_articles_do_not_claim_journal_publication
    { 'Book' => 'Book', 'Chapter' => 'Chapter', 'Thesis' => 'Thesis', 'Slides' => 'PresentationDigitalDocument',
      'Poster' => 'Poster', 'Software' => 'SoftwareSourceCode', 'Other' => 'CreativeWork' }.each do |type, schema|
      record = metadata('type' => type, 'journal_name' => 'Legacy venue', 'title' => 'Example </script>')
      assert_equal schema, record['@type']
      assert_equal 'Example </script>', record['name']
      refute record.key?('isPartOf')
    end
  end

  def test_doi_handles_bare_identifiers_and_legacy_resolver_urls
    %w[10.1007/example https://doi.org/10.1007/example http://dx.doi.org/10.1007/example].each do |value|
      page = publication('doi' => value, 'mr_number' => 'MR123', 'isbn' => '978-3-319-03847-6')
      assert_equal '10.1007/example', page['doi']
      identifiers = page['publication_identifiers'].to_h { |id| [id['propertyID'], id['value']] }
      assert_equal({ 'DOI' => '10.1007/example', 'MathSciNet' => 'MR123', 'ISBN' => '978-3-319-03847-6' }, identifiers)
    end
  end

  def test_blank_doi_does_not_create_an_empty_resolver_link
    page = publication('doi' => '   ')
    assert_nil page['doi']
    assert_empty page['publication_identifiers']
  end
end

class TeachingSemesterTest < Minitest::Test
  def test_highlight_uses_the_starting_year_across_semester_boundaries
    template = Liquid::Template.parse(File.read(File.expand_path('../_teaching/index.md', __dir__)))
    registers = { site: Struct.new(:filter_cache).new({}) }
    years = [2024, 2025].map do |year|
      { 'year' => year, 'semesters' => [{ 'semester' => 'Summer' }, { 'semester' => 'Winter' }] }
    end
    { 3 => 'Winter Semester 2024/25', 4 => 'Summer Semester 2025',
      9 => 'Summer Semester 2025', 10 => 'Winter Semester 2025/26' }.each do |month, title|
      site = { 'time' => Time.new(2025, month, 15), 'data' => { 'teaching' => { 'courses' => years } } }
      html = template.render!({ 'site' => site }, filters: [Jekyll::Filters], registers: registers)
      assert_equal [title], html.scan(/highlight-current">\s*<h2 class="semester-title">([^<]+)/).flatten
    end
  end
end
