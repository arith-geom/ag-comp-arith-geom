# frozen_string_literal: true

require 'uri'
require 'addressable/uri'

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
      index.html favicon.ico robots.txt feed.xml sitemap.xml sitemap.txt search-index.json 404.html
    ].freeze

    def generate(site)
      redirects = {}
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
        if redirects.key?(key)
          raise Errors::FatalException, "#{location}: duplicate slug #{slug.inspect}"
        end
        unless safe_target?(target)
          raise Errors::FatalException, "#{location}: expected a root-relative path or HTTP(S) URL"
        end

        redirects[key] = local_destination(site, target)
        site.pages << ShortlinkPage.new(site, slug, target)
      end
      reject_cycles!(redirects)
    end

    private

    # The layout applies relative_url to root-relative paths only. An absolute
    # URL on the same host may point to a different GitHub Pages project.
    def local_destination(site, target)
      base = site.config['baseurl'].to_s.delete_suffix('/')
      if target.start_with?('/')
        url = Addressable::URI.parse(base + target)
      else
        return if site.config['url'].to_s.empty?

        origin = Addressable::URI.parse(site.config['url'])
        url = Addressable::URI.parse(target)
        return unless url.normalized_host == origin.normalized_host && url.normalized_port == origin.normalized_port
      end

      path = url.normalized_path
      return unless path.start_with?("#{base}/")

      path.delete_prefix("#{base}/").delete_suffix('/index.html').delete_suffix('/').downcase
    end

    def reject_cycles!(redirects)
      checked = {}
      redirects.each_key do |slug|
        chain = {}
        while redirects.key?(slug) && !checked[slug]
          if chain.key?(slug)
            cycle = chain.keys.drop(chain.fetch(slug)) << slug
            raise Errors::FatalException, "_data/shortlinks.yml: redirect cycle #{cycle.join(' -> ')}"
          end
          chain[slug] = chain.length
          slug = redirects[slug]
        end
        checked.merge!(chain)
      end
    end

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
