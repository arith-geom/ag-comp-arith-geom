# frozen_string_literal: true

require "rexml/document"

# Keep both crawler formats on exactly the same set of canonical pages.
# Run before the post-render route guard so it also checks sitemap.txt.
Jekyll::Hooks.register :site, :post_render, priority: :high do |site|
  xml = site.pages.find { |page| page.url == "/sitemap.xml" }
  next unless xml

  document = REXML::Document.new(xml.output)
  urls = document.root.get_elements("url/loc").map(&:text)
  raise Jekyll::Errors::FatalException, "Empty sitemap.xml" if urls.empty?

  text = Jekyll::PageWithoutAFile.new(site, site.source, "", "sitemap.txt")
  text.data = { "layout" => nil, "sitemap" => false }
  text.output = urls.join("\n") + "\n"
  site.pages << text
end
