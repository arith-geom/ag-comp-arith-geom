# frozen_string_literal: true

require 'jekyll'
require 'minitest/autorun'
require 'yaml'
require_relative '../_plugins/content_routes'

class ContentRoutesTest < Minitest::Test
  Routes = Jekyll::ContentRoutes

  def test_custom_slugs_survive_title_changes_and_work_in_liquid
    entry = { 'title' => 'New title', 'name' => 'New name', 'slug' => 'keep-this-1' }
    %w[publication_slug course_slug member_slug].each do |filter|
      template = Liquid::Template.parse("{{ entry | #{filter} }}")
      assert_equal entry['slug'], template.render!('entry' => entry)
    end
    assert_equal 'prof-dr-gebhard-bockle', Routes.member_slug('name' => 'Prof. Dr. Gebhard Böckle', 'slug' => '')
    assert_equal 'a' * 101, Routes.member_slug('name' => 'a' * 105)
  end

  def test_invalid_route_components_fail_before_writing
    ['..', '.', '../path', 'a/b', 'a%2Fb', 'a b', 'CamelCase', 'a--b', 'a' * 256, 123].each do |slug|
      assert_raises(Jekyll::Errors::FatalException) { Routes.publication_slug('slug' => slug) }
    end
    assert_raises(Jekyll::Errors::FatalException) { Routes.course_slug('title' => '!!!') }
    assert_raises(Jekyll::Errors::FatalException) { Routes.semester_slug('../2003', 'Winter') }
    assert_raises(Jekyll::Errors::FatalException) { Routes.semester_slug(2003, 'Fall') }
  end

  def test_archive_sorts_numeric_and_text_years_and_combines_duplicate_terms
    summer = { 'semester' => 'Summer', 'courses' => %w[Algebra] }
    winter = { 'semester' => 'Winter', 'courses' => %w[Geometry] }
    years = [
      { 'year' => '2003', 'semesters' => [summer] },
      { 'year' => 9999 },
      { 'year' => '2024', 'semesters' => [summer, winter] },
      { 'year' => 2024, 'semesters' => [winter.merge('courses' => %w[Analysis])] }
    ]
    archive = Routes.semester_archive(years)
    assert_equal [2024, 2003], archive.map { |year| year['year'] }
    assert_equal %w[Winter Summer], archive.first['semesters'].map { |term| term['semester'] }
    assert_equal %w[Geometry Analysis], archive.first['semesters'].first['courses']
    assert_equal %w[Geometry], winter['courses']
    assert_equal 'Winter Semester 1999/00', Routes.semester_title(1999, 'Winter')
    assert_equal 'winter-semester-2003-04', Routes.semester_slug('2003', 'Winter')
    assert_equal 'summer-semester-2024', Routes.semester_slug(2024, 'Summer')
  end

  def test_published_detail_routes_remain_available
    # Baseline from the 4fc59fe build. Add new URLs when publishing a release.
    # Review removals individually so a rename cannot silently break citations.
    published = File.readlines(File.join(__dir__, 'detail_urls.txt'), chomp: true)
    current = data('publications')['publications'].map { |pub| "/publications/#{Routes.publication_slug(pub)}/" }
    data('members')['sections'].each do |section|
      Array(section['members']).each { |member| current << "/members/#{Routes.member_slug(member)}/" }
    end
    data('teaching')['courses'].each do |year|
      Array(year['semesters']).each do |term|
        semester = Routes.semester_slug(year['year'], term['semester'])
        Array(term['courses']).each do |course|
          current << "/teaching/#{year['year']}/#{semester}/#{Routes.course_slug(course)}/"
        end
      end
    end
    assert_empty published - current, 'Preserve the old URL in the CMS slug field or review its retirement.'
  end

  private

  def data(name)
    YAML.safe_load_file(File.expand_path("../_data/#{name}.yml", __dir__))
  end
end
