#!/usr/bin/env ruby
# frozen_string_literal: true

require "fileutils"
require "minitest/autorun"
require "jekyll"
require "nokogiri"
require "tmpdir"
require "yaml"
require_relative "../_plugins/shortlink_generator"

class CmsBuildTest < Minitest::Test
  ROOT = File.expand_path("..", __dir__)

  # Exercise Jekyll's YAML reader, generator, Liquid layouts and output paths
  # without rebuilding the repository or modifying its real CMS content.
  def build(links: [], hero: {})
    Dir.mktmpdir("cms-build") do |tmp|
      source = File.join(tmp, "source")
      output = File.join(tmp, "output")
      FileUtils.mkdir_p(File.join(source, "_data"))
      FileUtils.mkdir_p(File.join(source, "_layouts"))
      FileUtils.cp(File.join(ROOT, "index.md"), source)
      FileUtils.cp(File.join(ROOT, "_layouts/redirect.html"), File.join(source, "_layouts"))
      File.write(File.join(source, "_layouts/page.html"), "{{ content }}")
      File.write(File.join(source, "_data/home.yml"), YAML.dump("hero" => hero))
      File.write(File.join(source, "_data/shortlinks.yml"), links.nil? ? "" : YAML.dump("shortlinks" => links))

      config = Jekyll.configuration(
        "source" => source, "destination" => output, "baseurl" => "/group",
        "url" => "https://example.org",
        "quiet" => true, "disable_disk_cache" => true
      )
      Jekyll::Site.new(config).process
      yield output if block_given?
    end
  end

  def test_empty_shortlink_file_still_builds
    build(links: nil) { |output| assert File.file?(File.join(output, "index.html")) }
  end

  def test_redirect_destinations_metadata_and_private_notes
    links = [
      { "slug" => "/papers/", "target" => "/publications/", "title" => "Private editor memo" },
      { "slug" => "conference", "target" => "https://example.org/event?a=1&b=2" }
    ]
    build(links: links) do |output|
      { "papers" => "/group/publications/", "conference" => links.last["target"] }.each do |slug, url|
        html = File.read(File.join(output, slug, "index.html"))
        refute_includes html, "Private editor memo"
        page = Nokogiri::HTML(html)
        assert_equal "0; url=#{url}", page.at_css('meta[http-equiv="refresh"]')["content"]
        assert_equal url, page.at_css("a")["href"]
        assert_includes page.at_css('meta[name="robots"]')["content"], "noindex"
        refute_empty page.at_css('meta[name="referrer"]')["content"]
      end
    end
  end

  def test_reserved_and_duplicate_routes_abort_the_build
    [%w[members], %w[paper /Paper/]].each do |slugs|
      links = slugs.map { |slug| { "slug" => slug, "target" => "/research/" } }
      error = assert_raises(Jekyll::Errors::FatalException) { build(links: links) }
      assert_includes error.message, "shortlinks.yml"
    end
  end

  def test_shortlink_cycles_abort_before_writing_redirects
    [
      { "intro" => "/intro/?source=menu#top" },
      { "intro" => "https://example.org/group/intro/index.html" },
      { "intro" => "/start", "start" => "/finish/", "finish" => "https://example.org/group/intro/" }
    ].each do |routes|
      links = routes.map { |slug, target| { "slug" => slug, "target" => target } }
      error = assert_raises(Jekyll::Errors::FatalException) { build(links: links) }
      assert_includes error.message, "redirect cycle"
      assert_includes error.message, "intro"
    end
  end

  def test_shortlink_chains_may_end_at_other_projects_or_hosts
    links = [
      { "slug" => "intro", "target" => "/start/" },
      { "slug" => "start", "target" => "https://example.org/other/intro/" },
      { "slug" => "external", "target" => "https://other.example.org/group/external/" }
    ]
    build(links: links) do |output|
      links.each { |link| assert File.file?(File.join(output, link["slug"], "index.html")) }
    end
  end

  def test_custom_hero_replaces_all_default_image_candidates
    hero = { "image" => "/assets/uploads/group.jpg", "image_alt" => 'Group at "Math & Science"' }
    build(hero: hero) do |output|
      page = Nokogiri::HTML(File.read(File.join(output, "index.html")))
      image = page.at_css(".hero-header img.hero-image")
      assert_equal "/group/assets/uploads/group.jpg", image["src"]
      assert_equal hero["image_alt"], image["alt"]
      assert_equal "high", image["fetchpriority"]
      assert_empty page.css(".hero-header source, .hero-header img[srcset]")
    end
  end

  def test_custom_hero_does_not_inherit_the_default_description
    build(hero: { "image" => "/assets/uploads/group.jpg" }) do |output|
      page = Nokogiri::HTML(File.read(File.join(output, "index.html")))
      assert_equal "", page.at_css(".hero-header img.hero-image")["alt"]
    end
  end
end
