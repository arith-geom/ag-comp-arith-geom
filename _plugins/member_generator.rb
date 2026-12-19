# frozen_string_literal: true

require_relative 'generated_content_helpers'

module Jekyll
  class MemberPage < Page
    def initialize(site, base, dir, member)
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
      self.data['description'] = member['description'] # Short description for card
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
  end

  class MemberGenerator < Generator
    safe true

    def generate(site)
      if site.data['members'] && site.data['members']['sections']
        site.config['generated_members'] = []
        site.data['members']['sections'].each do |section|
          if section['members']
            section['members'].each do |source_member|
              member = GeneratedContentHelpers.normalized_copy(
                source_member,
                collection_keys: %w[pdfs links theses selected_publications files]
              )

              # Create slug from name using Jekyll's utility to match Liquid filter
              slug = Utils.slugify(member['name'], mode: 'latin')[0..100]

              # Create page at /members/:slug/
              page = MemberPage.new(site, site.source, File.join('members', slug), member)
              site.pages << page
              site.config['generated_members'] << page
            end
          end
        end
      end
    end
  end
end
