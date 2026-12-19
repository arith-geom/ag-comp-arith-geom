# frozen_string_literal: true

require 'cgi'
require 'json'
require_relative 'content_routes'

module Jekyll
  module SiteSearchIndex
    module_function

    def plain_text(value)
      flattened = case value
                  when Array then value.map { |item| plain_text(item) }.join(' ')
                  when Hash then value.values.map { |item| plain_text(item) }.join(' ')
                  else value.to_s
                  end
      CGI.unescapeHTML(flattened.gsub(%r{<[^>]*>}, ' ').gsub(/\s+/, ' ').strip)
    end

    def add(entries, title:, url:, type:, text: nil, aliases: nil, identifiers: [])
      return if title.to_s.strip.empty? || url.to_s.strip.empty?

      entry = {
        'title' => plain_text(title),
        'url' => url,
        'type' => type,
        'text' => plain_text(text)
      }
      names = plain_text(aliases)
      entry['aliases'] = names unless names.empty?
      ids = identifiers.map { |id| id.to_s.strip }.reject(&:empty?)
      entry['identifiers'] = ids unless ids.empty?
      entries << entry
    end
  end

  class SiteSearchPage < PageWithoutAFile
    def initialize(site, entries)
      super(site, site.source, '', 'search-index.json')
      self.content = JSON.generate(entries)
      self.data = { 'layout' => nil, 'sitemap' => false, 'render_with_liquid' => false }
    end
  end

  class SiteSearchGenerator < Generator
    safe true
    priority :lowest

    def generate(site)
      entries = []
      add_navigation(entries, site)
      add_members(entries, site)
      add_publications(entries, site)
      add_teaching(entries, site)
      add_research(entries, site)
      add_links(entries, site)
      add_translations(entries, site)
      site.pages << SiteSearchPage.new(site, entries)
    end

    private

    # Keep one result per item with a destination in each language.
    def add_translations(entries, site)
      routes = site.data['german_routes'] || {}
      pages = site.pages.to_h { |page| [page.url, page] }
      entries.each do |entry|
        page = pages[routes[entry['url']]]
        next unless page

        entry['de'] = { 'url' => page.url }
        next unless entry['type'] == 'Page' || page.data['german_title']

        entry['de']['title'] = SiteSearchIndex.plain_text(page.data['title'])
        entry['de']['text'] = SiteSearchIndex.plain_text(page.data['description'])
        # Translated topics can be rearranged independently of the English cards.
        section = site.data.dig('german', page.data['section'])
        cards = Array(section&.fetch('areas', nil)) + Array(section&.fetch('cards', nil))
        unless cards.empty?
          entry['aliases'] = SiteSearchIndex.plain_text(cards.map { |card| [card['title'], card['text']] })
        end
      end
    end

    def add_navigation(entries, site)
      pages_by_url = (site.pages + site.documents).to_h { |page| [page.url, page] }
      gallery = pages_by_url['/docs/cms-gallery/']
      if gallery
        SiteSearchIndex.add(entries, title: gallery.data['title'], url: gallery.url,
                            type: 'Page', text: gallery.data['description'])
      end
      Array(site.data['navigation']).each do |item|
        page = pages_by_url[item['url']]
        SiteSearchIndex.add(
          entries,
          title: item['title'],
          url: item['url'],
          type: 'Page',
          text: page&.data&.fetch('description', nil)
        )
      end
    end

    def add_members(entries, site)
      Array(site.data.dig('members', 'sections')).each do |section|
        Array(section['members']).each do |member|
          slug = ContentRoutes.member_slug(member)
          SiteSearchIndex.add(
            entries,
            title: member['name'],
            url: "/members/#{slug}/",
            type: 'Member',
            text: [member['role'], member['research_interests'], member['body']],
            aliases: [member['aliases'], member['publication_name']],
            identifiers: [member['orcid']]
          )
        end
      end
    end

    def add_publications(entries, site)
      Array(site.data.dig('publications', 'publications')).each do |publication|
        slug = ContentRoutes.publication_slug(publication)
        authors = Array(publication['author_list']).map { |author| author['name'] }.compact
        SiteSearchIndex.add(
          entries,
          title: publication['title'],
          url: "/publications/#{slug}/",
          type: 'Publication',
          text: [authors.empty? ? publication['authors'] : authors.join(', '), publication['journal_name'],
                 publication['journal_details'], publication['year'], publication['status']],
          identifiers: publication.values_at('doi', 'isbn', 'mr_number')
        )
      end
    end

    def add_teaching(entries, site)
      Array(site.data.dig('teaching', 'courses')).each do |year_data|
        year = year_data['year']
        Array(year_data['semesters']).each do |semester_data|
          semester = semester_data['semester']
          semester_slug = ContentRoutes.semester_slug(year, semester)
          Array(semester_data['courses']).each do |course|
            course_slug = ContentRoutes.course_slug(course)
            SiteSearchIndex.add(
              entries,
              title: course['title'],
              url: "/teaching/#{year}/#{semester_slug}/#{course_slug}/",
              type: 'Teaching',
              text: [course['instructor'], year, semester, course['description']]
            )
          end
        end
      end
    end

    def add_research(entries, site)
      site.collections.fetch('research').docs.each do |doc|
        SiteSearchIndex.add(entries, title: doc.data['title'], url: doc.url,
                            type: 'Research', text: doc.data['description'])
      end
      Array(site.data.dig('research', 'research_areas')).each do |area|
        SiteSearchIndex.add(
          entries,
          title: area['title'],
          url: '/research/',
          type: 'Research',
          text: area['content']
        )
      end
    end

    def add_links(entries, site)
      Array(site.data.dig('links', 'groups')).each do |group|
        link_summaries = Array(group['links']).map do |link|
          [link['title'], link['description']]
        end
        SiteSearchIndex.add(
          entries,
          title: group['title'],
          url: '/links/',
          type: 'Links',
          text: link_summaries
        )
      end
    end
  end
end
