# frozen_string_literal: true

module Jekyll
  # Keep the same URL rules in Liquid, page generation, and the search index.
  module ContentRoutes
    extend self

    def member_slug(member)
      record_slug(member, 'name', limit: 101)
    end

    def publication_slug(publication)
      record_slug(publication, 'title')
    end

    def course_slug(course)
      record_slug(course, 'title')
    end

    def semester_title(year, semester)
      unless year.to_s.match?(/\A[0-9]{4}\z/) && %w[Summer Winter].include?(semester)
        raise Errors::FatalException, "Invalid teaching term #{semester.inspect} in year #{year.inspect}"
      end

      return "Summer Semester #{year}" if semester == 'Summer'

      format('Winter Semester %s/%02d', year, (year.to_i + 1) % 100)
    end

    def semester_slug(year, semester)
      Utils.slugify(semester_title(year, semester), mode: 'latin')
    end

    # Historical imports sometimes split one semester across multiple records.
    # Group without mutating the source so the detail generators see every course.
    def semester_archive(years)
      Array(years).group_by { |row| row['year'].to_i }.sort.reverse.filter_map do |year, rows|
        terms = rows.flat_map { |row| Array(row['semesters']) }.group_by { |term| term['semester'] }
        next if terms.empty?

        semesters = %w[Winter Summer].filter_map do |name|
          next unless terms.key?(name)

          { 'semester' => name, 'courses' => terms[name].flat_map { |term| Array(term['courses']) } }
        end
        rows.first.merge('year' => year, 'semesters' => semesters)
      end
    end

    private

    def record_slug(record, field, limit: nil)
      slug = record['slug']
      if slug.nil? || slug == ''
        slug = Utils.slugify(record[field].to_s, mode: 'latin')
        slug = slug[0, limit] if limit
      end
      unless slug.is_a?(String) && slug.length <= 255 && slug.match?(/\A[a-z0-9]+(?:-[a-z0-9]+)*\z/)
        raise Errors::FatalException,
              "Invalid slug #{slug.inspect} for #{record[field].inspect}. " \
              'Use up to 255 lowercase letters and digits separated by single hyphens.'
      end

      slug
    end
  end
end

Liquid::Template.register_filter(Jekyll::ContentRoutes)
