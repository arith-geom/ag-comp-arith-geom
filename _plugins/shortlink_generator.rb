# frozen_string_literal: true

require 'uri'

module Jekyll
  class ShortlinkPage < PageWithoutAFile
    def initialize(site, slug, target)
      super(site, site.source, slug, 'index.html')
      # The CMS title is an editor note. Keep it out of public page data.
      self.data = { 'layout' => 'redirect', 'target' => target, 'sitemap' => false }
    end
  end

  class ShortlinkGenerator < Generator
    safe true

    # Keep these top-level routes in sync with scripts/validate.py.
    RESERVED = %w[
      . .. assets docs contact home links members publications research teaching
      index.html favicon.ico robots.txt feed.xml sitemap.xml search-index.json 404.html
    ].freeze

    def generate(site)
      seen = {}
      # Jekyll reads an empty CMS file as false.
      data = site.data['shortlinks'] || {}
      Array(data['shortlinks']).each_with_index do |link, index|
        location = "_data/shortlinks.yml entry #{index + 1}"
        slug = link['slug'].to_s.strip.gsub(%r{\A/+|/+\z}, '')
        target = link['target'].to_s.strip
        key = slug.downcase

        unless slug.match?(/\A[A-Za-z0-9._-]+\z/) && !RESERVED.include?(key)
          raise Errors::FatalException, "#{location}: invalid or reserved slug #{slug.inspect}"
        end
        if seen.key?(key)
          raise Errors::FatalException, "#{location}: duplicate slug #{slug.inspect}"
        end
        unless safe_target?(target)
          raise Errors::FatalException, "#{location}: expected a root-relative path or HTTP(S) URL"
        end

        seen[key] = true
        site.pages << ShortlinkPage.new(site, slug, target)
      end
    end

    private

    def safe_target?(target)
      return false if target.match?(/[[:space:][:cntrl:]\\]/)
      return !target.start_with?('//') if target.start_with?('/')

      uri = URI.parse(target)
      uri.is_a?(URI::HTTP) && !uri.host.to_s.empty? && uri.port.between?(1, 65_535)
    rescue URI::Error
      false
    end
  end
end
