# frozen_string_literal: true

require 'cgi'
require_relative 'content_routes'

module Jekyll
  # Index the member dataset once per build. A Jekyll rebuild replaces site.data,
  # so a local preview also sees changes to names and aliases.
  class AuthorDirectory
    SEPARATOR = /([,;]|\s*&\s*|\b(?:joint with|and|und|mit)\b)/i
    TITLES = /\A(?:(?:Prof|Dr)\.\s*)+/i

    def self.for(site)
      members = site.data['members']
      directory = site.instance_variable_get(:@author_directory)
      return directory if directory && directory.source.equal?(members)

      site.instance_variable_set(:@author_directory, new(members))
    end

    attr_reader :source

    def initialize(members)
      @source = members
      @names = {}
      @slugs = {}
      records = case members
                when Hash
                  members['sections']&.flat_map { |section| Array(section['members']) } || members.values
                else Array(members)
                end
      records.each do |member|
        next unless member.is_a?(Hash) && !member['name'].to_s.strip.empty?

        slug = ContentRoutes.member_slug(member)
        @slugs[slug] = slug
        full = member['name'].sub(TITLES, '')
        parts = full.split
        names = [full, member['publication_name'], member['content_match_name']]
        if parts.length > 1
          names.concat([parts.last, "#{parts.first} #{parts.last}", "#{parts.first[0]}. #{parts.last}"])
        end
        names.concat(Array(member['aliases']).map { |a| a.is_a?(Hash) ? a['name'] : a })
        names.compact.each do |name|
          next if name.strip.length < 3

          keys(name).each do |key|
            # Never let another member silently take ownership of a shared name.
            @names[key] = @names.key?(key) && @names[key] != slug ? nil : slug
          end
        end
      end
    end

    def publication_slugs(publication)
      authors = publication['author_list']
      slugs_for(authors.is_a?(Array) && !authors.empty? ? authors : publication['authors'])
    end

    def slugs_for(input)
      parts(input).filter_map { |_, slug| slug }.uniq
    end

    def linkify(input)
      parts(input).map do |text, slug|
        label = CGI.escapeHTML(text)
        next label unless slug

        label.sub(/\A(\s*)(.*?)(\s*)\z/m) do
          %(#{$1}<a href="/members/#{CGI.escapeHTML(slug)}/">#{$2}</a>#{$3})
        end
      end.join(input.is_a?(Array) ? ', ' : '')
    end

    private

    # Match complete byline components, not arbitrary surname substrings in prose.
    def parts(input)
      if input.is_a?(Array)
        input.map do |author|
          next [author.to_s, lookup(author.to_s)] unless author.is_a?(Hash)

          name = author['name'].to_s
          id = author['member_id'].to_s.strip
          [name, id.empty? ? lookup(name) : @slugs[id]]
        end
      else
        input.to_s.split(SEPARATOR, -1).map.with_index do |text, i|
          [text, i.even? ? lookup(text) : nil]
        end
      end
    end

    def lookup(name)
      matches = keys(name).select { |key| @names.key?(key) }.map { |key| @names[key] }.uniq
      matches.first if matches.size == 1
    end

    def keys(name)
      plain = name.strip.sub(TITLES, '').unicode_normalize(:nfc).downcase.gsub(/\s+/, ' ')
      # P. M. Gräf and A.-K. Juschka use multiple initials in some bylines.
      plain = plain.sub(/\A(\p{L}\.)(?:[\s-]*\p{L}\.)*\s*/, '\1 ')
      plain = plain.tr('ı', 'i').gsub('ß', 'ss')
      german = plain.gsub('ä', 'ae').gsub('ö', 'oe').gsub('ü', 'ue')
      [plain, german].map { |key| key.unicode_normalize(:nfd).gsub(/\p{Mn}/, '') }.uniq
    end
  end

  module LinkifyAuthorsFilter
    def linkify_authors(input)
      return input if input.nil? || input.empty?

      AuthorDirectory.for(@context.registers[:site]).linkify(input)
    end
  end
end

Liquid::Template.register_filter(Jekyll::LinkifyAuthorsFilter)

module Jekyll
  module SanitizeUrlFilter
    def sanitize_url(input)
      return input if input.nil? || input.empty?

      normalized = CGI.unescapeHTML(input.to_s).gsub(/[\u0000-\u0020\u007F]+/, '').downcase
      return '#' if normalized.match?(/\A(?:javascript|vbscript|data):/)

      input
    end
  end
end

Liquid::Template.register_filter(Jekyll::SanitizeUrlFilter)
