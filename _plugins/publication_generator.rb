# frozen_string_literal: true

require_relative 'generated_content_helpers'
require_relative 'content_routes'

module Jekyll
  class PublicationPage < Page
    SCHEMA_TYPES = {
      'Article' => 'ScholarlyArticle',
      'Book' => 'Book',
      'Chapter' => 'Chapter',
      'Thesis' => 'Thesis',
      'Slides' => 'PresentationDigitalDocument',
      'Poster' => 'Poster',
      'Software' => 'SoftwareSourceCode'
    }.freeze

    def initialize(site, base, dir, publication)
      @site = site
      @base = base
      @dir  = dir
      @name = 'index.html'

      self.process(@name)
      
      # Initialize data hash with layout
      self.data = {}
      self.data['layout'] = 'publication_subpage'
      
      # Set page data from publication object
      self.data['title'] = publication['title']
      # Free-text credits can include collaborators, venues and page ranges.
      # Only structured names can be exported as separate people.
      authors = Array(publication['author_list']).reject { |author| author['name'].to_s.strip.empty? }
      names = authors.map { |author| author['name'].strip }
      self.data['author_list'] = authors
      self.data['author_names'] = names
      self.data['authors'] = names.empty? ? publication['authors'] : names.join(', ')
      journal = publication['journal_name'].to_s.strip
      self.data['journal_name'] = journal unless journal.empty?
      details = publication['journal_details'].to_s.strip
      self.data['journal_details'] = details.empty? ? self.data['journal_name'] : details
      self.data['status'] = publication['status']
      self.data['type'] = publication['type']
      self.data['schema_type'] = SCHEMA_TYPES.fetch(publication['type'], 'CreativeWork')
      self.data['mr_number'] = publication['mr_number']
      self.data['year'] = publication['year']
      description_parts = [self.data['authors'], self.data['journal_details']]
                          .compact
                          .map { |part| part.to_s.gsub(%r{<[^>]*>}, ' ').gsub(/\s+/, ' ').strip }
                          .reject(&:empty?)
      self.data['description'] = description_parts.empty? ? publication['title'] : description_parts.join('. ')

      self.data['reviewer'] = publication['reviewer']
      self.data['citation_count'] = publication['citation_count']
      self.data['publisher_details'] = publication['publisher_details']
      self.data['isbn'] = publication['isbn']
      # Older CMS entries include the resolver URL instead of a bare identifier.
      doi = publication['doi'].to_s.strip.sub(%r{\A(?:https?://(?:dx\.)?doi\.org/|doi:\s*)}i, '')
      self.data['doi'] = doi unless doi.empty?
      self.data['publication_identifiers'] = {
        'DOI' => self.data['doi'],
        'MathSciNet' => publication['mr_number'],
        'ISBN' => publication['isbn']
      }.filter_map do |name, value|
        next if value.to_s.strip.empty?

        { '@type' => 'PropertyValue', 'propertyID' => name, 'value' => value }
      end
      self.data['appendix'] = publication['appendix']
      self.data['links'] = publication['links']
      self.data['pdfs'] = publication['pdfs']

      
      # Handle body content (rich text)
      self.content = publication['body'] || ""
    end
  end

  class PublicationGenerator < Generator
    safe true

    def generate(site)
      if site.data['publications'] && site.data['publications']['publications']
        site.config['generated_publications'] = []
        site.data['publications']['publications'].each do |source_publication|
          publication = GeneratedContentHelpers.normalized_copy(
            source_publication,
            collection_keys: %w[pdfs links]
          )

          slug = ContentRoutes.publication_slug(publication)

          # Create page at /publications/:slug/
          page = PublicationPage.new(site, site.source, File.join('publications', slug), publication)
          site.pages << page
          site.config['generated_publications'] << page
        end
      end
    end
  end
end
