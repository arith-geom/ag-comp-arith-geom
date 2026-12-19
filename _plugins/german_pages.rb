# frozen_string_literal: true

module Jekyll
  class GermanPageGenerator < Generator
    safe true
    priority :low

    # Change navigation labels independently of existing public addresses.
    ROUTES = {
      "/" => "/de/",
      "/research/" => "/de/forschung/",
      "/publications/" => "/de/publikationen/",
      "/teaching/" => "/de/lehre/",
      "/members/" => "/de/mitglieder/",
      "/links/" => "/de/links/",
      "/contact/" => "/de/kontakt/"
    }.freeze

    def generate(site)
      translations = site.data.fetch("german")
      routes = site.data["german_routes"] = ROUTES.dup
      site.config["german_navigation"] = site.data.fetch("navigation").map do |entry|
        english_url = entry.fetch("url")
        url = ROUTES.fetch(english_url)
        copy = translations.fetch(section(english_url))
        entry.merge("url" => url, "english_url" => english_url, "title" => copy.fetch("title"))
      end

      # Reuse the source template, converter and CMS data. Only UI strings and
      # explicitly translated research text vary between language versions.
      (site.pages + site.documents).each do |source|
        path = source.url
        next unless path.end_with?("/") && source.data["layout"] != "redirect"

        prefix = ROUTES.keys.find { |key| key != "/" && path.start_with?(key) }
        next unless prefix || path == "/" || source.data["german_title"]

        url = routes[path] = prefix ? path.sub(prefix, ROUTES.fetch(prefix)) : "/de#{path}"
        page = PageWithoutAFile.new(site, site.source, url.delete_prefix("/"), "index#{source.extname}")
        page.data = source.data.merge("lang" => "de", "locale" => "de_DE",
                                      "english_url" => path, "permalink" => url)
        page.content = source.content.to_s.dup
        if ROUTES.key?(path)
          copy = translations.fetch(section(path))
          page.data.merge!("section" => section(path), "title" => copy.fetch("title"),
                           "description" => copy.fetch("description"))
        elsif source.data["german_title"]
          page.data.merge!("title" => source.data["german_title"],
                           "description" => source.data.fetch("german_description"))
          if prefix == "/research/"
            page.content = "{% include german/research-#{File.basename(path)}.html %}"
          end
        end
        if path == "/"
          image = site.data.dig("home", "hero", "image").to_s.strip
          default_image = "/assets/img/heidelberg-4963800_1920.jpg"
          image = default_image if image.empty?
          source.data["title"] = "AG Computational Arithmetic Geometry – Heidelberg University"
          page.data["title"] = "Arithmetische Geometrie – Universität Heidelberg"
          english_alt = site.data.dig("home", "hero", "image_alt").to_s.strip
          german_alt = translations.dig("home", "image_alt").to_s.strip
          if image == default_image
            english_alt = "View of Heidelberg and its castle" if english_alt.empty?
            german_alt = "Blick auf Heidelberg und das Schloss" if german_alt.empty?
          end
          source.data["image"] = { "path" => image, "alt" => english_alt }
          page.data["image"] = { "path" => image, "alt" => german_alt }
        end
        site.pages << page
      end
    end

    private

    def section(path)
      path == "/" ? "home" : path.delete("/")
    end
  end
end
