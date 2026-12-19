#!/usr/bin/env ruby
# frozen_string_literal: true

require "minitest/autorun"
require "tmpdir"
require "jekyll"
require_relative "../_plugins/member_generator"
require_relative "../_plugins/publication_generator"
require_relative "../_plugins/teaching_generator"
require_relative "../_plugins/route_guard"

class RouteGuardTest < Minitest::Test
  def setup
    @source = Dir.mktmpdir
    @site = Jekyll::Site.new(Jekyll.configuration(
      "source" => @source, "destination" => File.join(@source, "_site"), "quiet" => true
    ))
  end

  def teardown
    FileUtils.remove_entry(@source)
  end

  def test_different_titles_that_produce_the_same_publication_url
    @site.data["publications"] = {
      "publications" => [{ "title" => "Sample theorem" }, { "title" => "Sample theorem!" }]
    }
    Jekyll::PublicationGenerator.new.generate(@site)
    error = assert_raises(Jekyll::Errors::FatalException) do
      Jekyll::Hooks.trigger :site, :post_render, @site
    end
    assert_includes error.message, "/publications/sample-theorem/index.html"
    assert_includes error.message, '"Sample theorem"'
    assert_includes error.message, '"Sample theorem!"'
  end

  def test_member_names_collide_after_truncation
    prefix = "a" * 101
    members = [{ "name" => "#{prefix}b" }, { "name" => "#{prefix}c" }]
    @site.data["members"] = { "sections" => [{ "members" => members }] }
    Jekyll::MemberGenerator.new.generate(@site)
    assert_raises(Jekyll::Errors::FatalException) { Jekyll::RouteGuard.check(@site) }
  end

  def test_course_titles_may_repeat_in_different_semesters_only
    semesters = %w[Summer Winter].map do |semester|
      { "semester" => semester, "courses" => [{ "title" => "Geometry" }] }
    end
    @site.data["teaching"] = { "courses" => [{ "year" => 2026, "semesters" => semesters }] }
    Jekyll::TeachingGenerator.new.generate(@site)
    assert_equal 2, @site.pages.size
    Jekyll::RouteGuard.check(@site)

    @site.pages.clear
    semesters.first["courses"] << { "title" => "Geometry!" }
    Jekyll::TeachingGenerator.new.generate(@site)
    assert_raises(Jekyll::Errors::FatalException) { Jekyll::RouteGuard.check(@site) }
  end
end
