# frozen_string_literal: true

require "digest/sha2"

module Jekyll
  module CacheBustFilters
    MAIN_CSS = "/assets/css/main.css"
    CSS_TOKEN = "__JEKYLL_MAIN_CSS_DIGEST__"

    def bust_file_cache(input)
      return input if input.to_s.empty?

      site = @context.registers[:site]
      url, fragment, anchor = input.to_s.partition("#")
      path, _, query = url.partition("?")
      return input if query.match?(/(?:\A|&)v=/)

      base = site.config["baseurl"].to_s.delete_suffix("/")
      path = path.delete_prefix(base) if path.start_with?("#{base}/")
      path = "/#{path}" unless path.start_with?("/")
      version = site.filter_cache[:asset_versions][path]
      return input unless version

      "#{url}#{url.include?('?') ? '&' : '?'}v=#{version}#{fragment}#{anchor}"
    end
    alias bust_css_cache bust_file_cache
  end
end

# Hash requested static assets once per render, including during watched rebuilds.
Jekyll::Hooks.register :site, :pre_render do |site|
  files = site.static_files.to_h { |file| [file.url, file.path] }
  versions = Hash.new do |cache, path|
    cache[path] = Digest::SHA256.file(files[path]).hexdigest[0, 16] if files.key?(path)
  end
  css = Jekyll::CacheBustFilters::MAIN_CSS
  versions[css] = Jekyll::CacheBustFilters::CSS_TOKEN if site.pages.any? { |page| page.url == css }
  site.filter_cache[:asset_versions] = versions
end

# Jekyll can render HTML before compiling Sass. Resolve the token only once
# the final CSS is available, without depending on an earlier _site build.
Jekyll::Hooks.register :site, :post_render do |site|
  css = site.pages.find { |page| page.url == Jekyll::CacheBustFilters::MAIN_CSS }
  next unless css&.output

  version = Digest::SHA256.hexdigest(css.output)[0, 16]
  site.each_site_file do |file|
    next unless file.respond_to?(:output_ext) && file.output_ext == ".html"

    token = "v=#{Jekyll::CacheBustFilters::CSS_TOKEN}"
    file.output = file.output.gsub(token, "v=#{version}") if file.output&.include?(token)
  end
end

Liquid::Template.register_filter(Jekyll::CacheBustFilters)


