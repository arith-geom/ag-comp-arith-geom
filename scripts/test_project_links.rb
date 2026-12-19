#!/usr/bin/env ruby
# frozen_string_literal: true

require "minitest/autorun"
require "jekyll"
require_relative "../_plugins/project_links"

class ProjectLinksTest < Minitest::Test
  def test_prefixes_only_anchor_destinations_and_preserves_markup
    html = <<~HTML
      <a title="A > B" data-href="/other" href="/members/one/">Author</a>
      <A class="paper" HREF = '/publications/paper/?n=2&amp;b=3#pdf'>Paper</A>
      <a href=/teaching/>Course</a>
    HTML
    expected = html.sub('href="/members/', 'href="/site/members/')
                   .sub("'/publications/", "'/site/publications/")
                   .sub("href=/teaching/", "href=/site/teaching/")
    assert_equal expected, Jekyll::ProjectLinks.prefix(html, "/site/")
    assert_equal expected, Jekyll::ProjectLinks.prefix(expected, "/site")
    assert_equal html, Jekyll::ProjectLinks.prefix(html, "/")
  end

  def test_ignores_external_relative_and_already_prefixed_links
    %w[https://example.org/ //example.org/ mailto:a@example.org #section ../foo /site /site/ /site?q /site#top].each do |url|
      html = %(<a href="#{url}">Link</a>)
      assert_equal html, Jekyll::ProjectLinks.prefix(html, "/site")
    end
    assert_equal '<a href="/site/site-map">', Jekyll::ProjectLinks.prefix('<a href="/site-map">', "/site")
  end

  def test_leaves_examples_and_non_anchor_attributes_untouched
    html = <<~HTML
      <!-- <a href="/comment"> -->
      <script>const example = '<a href="/example">';</script>
      <textarea><a href="/snippet"></textarea>
      <link href="/style.css">
      <a data-href="/data" title='see href="/example"'>Example</a>
    HTML
    assert_equal html, Jekyll::ProjectLinks.prefix(html, "/site")
  end
end
