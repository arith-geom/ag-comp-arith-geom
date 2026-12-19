# frozen_string_literal: true

module Jekyll
  class CitationExports < Generator
    safe true
    priority :low # Use the same normalized records as the publication pages.

    def generate(site)
      origin = %w[url baseurl].map { |key| site.config[key].to_s.delete_suffix('/') }.join
      Array(site.config['generated_publications']).each do |page|
        citation = Citation.new(page.data, origin + page.url)
        { 'bibtex' => ['bib', citation.bibtex], 'ris' => ['ris', citation.ris] }.each do |format, (ext, body)|
          filename = "citation.#{ext}"
          path = "#{page.url.delete_suffix('/')}/#{filename}"
          # Jekyll Scholar converts .bib sources to HTML. Use a plain-text
          # source and set the public download extension via the permalink.
          export = PageWithoutAFile.new(site, site.source, page.url, "#{filename}.txt")
          export.content = body
          export.data = { 'layout' => nil, 'permalink' => path, 'sitemap' => false, 'render_with_liquid' => false }
          site.pages << export
          page.data["#{format}_url"] = path
        end
      end
    end
  end

  class Citation
    TYPES = {
      'Book' => %w[book BOOK],
      'Chapter' => %w[misc CHAP],
      'Poster' => %w[misc ADVS],
      'Thesis' => %w[misc THES],
      'PresentationDigitalDocument' => %w[misc SLIDE],
      'SoftwareSourceCode' => %w[misc COMP]
    }.freeze

    def initialize(data, url)
      @url = url
      @key = "ag-#{File.basename(url)}"
      # Legacy author prose may include venue, year and page numbers.
      @authors = Array(data['author_names']).map { |name| clean(name) }.reject(&:empty?)
      @fields = {
        title: clean(data['title']), year: clean(data['year']), journal: clean(data['journal_name']),
        publisher: clean(data['publisher_details']), doi: clean(data['doi']), isbn: clean(data['isbn'])
      }.reject { |_, value| value.empty? }
      @bib_type, @ris_type = if data['schema_type'] == 'ScholarlyArticle' && @fields[:journal]
                               %w[article JOUR]
                             else
                               TYPES.fetch(data['schema_type'], %w[misc GEN])
                             end
    end

    def bibtex
      values = @fields.transform_values { |value| tex(value) }
      values[:title] = "{#{values[:title]}}" # Preserve case in mathematical titles.
      values[:author] = @authors.map { |name| tex(name) }.join(' and ') unless @authors.empty?
      values[:url] = @url
      lines = values.map { |field, value| "  #{field} = {#{value}}" }
      "@#{@bib_type}{#{@key},\n#{lines.join(",\n")}\n}\n"
    end

    def ris
      lines = ["TY  - #{@ris_type}", "TI  - #{@fields[:title]}"]
      @authors.each { |name| lines << "AU  - #{name}" }
      { year: 'PY', journal: 'JO', publisher: 'PB', doi: 'DO', isbn: 'SN' }.each do |field, tag|
        lines << "#{tag}  - #{@fields[field]}" if @fields[field]
      end
      (lines + ["UR  - #{@url}", 'ER  - ', '']).join("\r\n")
    end

    private

    def clean(value)
      value.to_s.gsub(/[[:space:][:cntrl:]]+/, ' ').strip
    end

    # Keep the inline math used in publication titles. Encode other input as
    # literal text, including unmatched braces and backslashes in CMS values.
    MATH = /\$(?:[\w .,+()=^-]|\\(?:hat|mathrm)\b|\{\w+\})+\$/
    ESCAPES = {
      '\\' => '{\textbackslash}', '{' => '{\textbraceleft}', '}' => '{\textbraceright}',
      '^' => '{\textasciicircum}', '~' => '{\textasciitilde}'
    }.freeze

    def tex(value)
      value.gsub(/#{MATH}|[\\{}~^$%#&_]/) do |token|
        token.length > 1 ? token : ESCAPES.fetch(token) { "\\#{token}" }
      end
    end
  end
end
