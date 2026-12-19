# frozen_string_literal: true

require_relative 'generated_content_helpers'
require_relative 'content_routes'
require_relative 'linkify_authors'

module Jekyll
  class MemberPage < Page
    def initialize(site, base, dir, member, section)
      @site = site
      @base = base
      @dir  = dir
      @name = 'index.html'

      self.process(@name)
      
      # Initialize data hash with layout
      self.data = {}
      self.data['layout'] = 'member'
      
      # Set page data from member object
      self.data['title'] = member['name']
      self.data['name'] = member['name']
      self.data['role'] = member['role']
      self.data['photo'] = member['photo']
      self.data['email'] = member['email']
      orcid = member['orcid'].to_s.strip.sub(%r{\Ahttps?://orcid\.org/}i, '').delete_suffix('/')
      self.data['orcid'] = orcid.upcase if orcid.match?(/\A\d{4}-\d{4}-\d{4}-\d{3}[\dX]\z/i)

      # Older profiles used strings. Blank matches would select every publication.
      self.data['aliases'] = Array(member['aliases']).map do |entry|
        (entry.is_a?(Hash) ? entry['name'] : entry).to_s.strip
      end.reject(&:empty?).uniq
      self.data['cv'] = member['cv']
      self.data['files'] = member['files']
      interests = Array(member['research_interests']).map { |value| value.to_s.strip }.reject(&:empty?)
      self.data['research_interests'] = interests unless interests.empty?
      self.data['education'] = member['education']
      self.data['links'] = member['links']
      self.data['group'] = member['group']
      status = member['membership_status'].to_s.strip
      if status.empty?
        former = section['title'] == 'Former Members' || member['role'] == 'Former Member'
        status = former ? 'Former' : 'Current'
      end
      self.data['membership_status'] = status
      self.data['affiliation'] = member['affiliation'].to_s.strip
      self.data['profile_urls'] = profile_urls
      self.data['description'] = profile_description(member, status)
      self.data['phone'] = member['phone']
      self.data['fax'] = member['fax']
      self.data['room'] = member['room']
      self.data['office_hours'] = member['office_hours']
      self.data['selected_publications'] = member['selected_publications']
      self.data['theses'] = member['theses']
      self.data['content_match_name'] = member['content_match_name']
      
      # Set default SEO values if missing (matching .pages.yml defaults)
      seo = member['seo'] || {}
      seo['sitemap_priority'] ||= 0.8
      seo['sitemap_changefreq'] ||= 'monthly'
      self.data['seo'] = seo
      
      # Handle body content (rich text)
      self.content = member['body'] || ""
    end

    private

    # Resource links (papers, code, etc.) are not identity assertions.
    def profile_urls
      urls = []
      urls << "https://orcid.org/#{data['orcid']}" if data['orcid']
      Array(data['links']).each do |link|
        next unless link['text'].to_s.strip.match?(/\A(?:personal )?(?:website|homepage|profile|webpage)\z/i)

        url = link['url'].to_s.strip
        urls << url if url.match?(%r{\Ahttps?://[^/\s]+(?:/\S*)?\z}i)
      end
      urls.uniq
    end

    def profile_description(member, status)
      summary = member['description'].to_s.gsub(%r{<[^>]*>}, ' ').gsub(/\s+/, ' ').strip
      return "#{member['name']}: #{summary}" unless summary.empty?

      role = status == 'Current' ? member['role'].to_s.strip : status
      role = 'Member' if role.empty?
      role = 'Former member' if status == 'Former'
      dates = [member['membership_start'], member['membership_end']].map { |v| v.to_s.strip }
      period = if dates.none?(&:empty?)
                 " (#{dates.join('–')})"
               elsif !dates.last.empty?
                 " (until #{dates.last})"
               elsif !dates.first.empty?
                 " (from #{dates.first})"
               end
      "#{member['name']} — #{role}#{period}, Computational Arithmetic Geometry, Heidelberg University."
    end
  end

  class MemberGenerator < Generator
    safe true

    def generate(site)
      return unless site.data['members'] && site.data['members']['sections']

      site.config['generated_members'] = []
      directory = AuthorDirectory.for(site)
      # Resolve names once, before rendering any profile. Only explicit author
      # identifiers or unambiguous names can establish a relationship.
      by_member = Hash.new { |h, slug| h[slug] = { 'publications' => [], 'software' => [], 'courses' => [] } }
      publications = site.data['publications'] || {}
      Array(publications['publications']).each do |publication|
        directory.publication_slugs(publication).each { |slug| by_member[slug]['publications'] << publication }
      end
      Array(publications['software']).each do |item|
        directory.slugs_for(item['author']).each { |slug| by_member[slug]['software'] << item }
      end
      Array(site.data.dig('teaching', 'courses')).each do |year|
        Array(year['semesters']).each do |term|
          Array(term['courses']).each do |course|
            item = course.merge('year' => year['year'], 'semester' => term['semester'])
            directory.slugs_for(course['instructor']).each { |slug| by_member[slug]['courses'] << item }
          end
        end
      end

      site.data['members']['sections'].each do |section|
        Array(section['members']).each do |source_member|
          member = GeneratedContentHelpers.normalized_copy(
            source_member, collection_keys: %w[pdfs links theses selected_publications files]
          )
          slug = ContentRoutes.member_slug(member)
          page = MemberPage.new(site, site.source, File.join('members', slug), member, section)
          page.data['related'] = by_member[slug]
          site.pages << page
          site.config['generated_members'] << page
        end
      end
    end
  end
end
