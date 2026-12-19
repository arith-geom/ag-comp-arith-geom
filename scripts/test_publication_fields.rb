# frozen_string_literal: true

require 'minitest/autorun'
require 'jekyll'
require_relative '../_plugins/publication_generator'

class PublicationFieldsTest < Minitest::Test
  def publication(fields)
    Jekyll::PublicationPage.new(nil, '.', 'publications/test', fields).data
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
