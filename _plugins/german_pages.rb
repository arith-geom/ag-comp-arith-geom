# frozen_string_literal: true

module Jekyll
  class GermanPageGenerator < Generator
    safe true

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
      site.data["german_routes"] = ROUTES
      site.config["german_navigation"] = site.data.fetch("navigation").map do |entry|
        english_url = entry.fetch("url")
        url = ROUTES.fetch(english_url)
        section = english_url == "/" ? "home" : english_url.delete("/")
        copy = translations.fetch(section)

        page = PageWithoutAFile.new(site, site.source, url.delete_prefix("/"), "index.html")
        page.data = {
          "layout" => "german", "lang" => "de", "locale" => "de_DE",
          "english_url" => english_url, "section" => section,
          "title" => copy.fetch("title"), "description" => copy.fetch("description"),
          "mathjax" => %w[research publications teaching].include?(section)
        }
        page.data["scripts"] = ["/assets/js/publication-search.js"] if section == "publications"
        page.content = "{% include german/#{section}.html %}"
        site.pages << page
        entry.merge("url" => url, "english_url" => english_url, "title" => copy.fetch("title"))
      end
    end
  end
end
