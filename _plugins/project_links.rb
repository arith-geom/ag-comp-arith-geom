# frozen_string_literal: true

module Jekyll
  module ProjectLinks
    # Preserve emitted HTML byte for byte outside anchor hrefs. Skip raw text,
    # comments and quoted attributes that might contain examples of HTML.
    TAG = %r{
      <!--.*?-->
      | <(script|style|textarea|title)\b[^>]*>.*?</\1\s*>
      | <[a-z](?:"[^"]*"|'[^']*'|[^'">])*>
    }imx
    ROOT_HREF = %r{
      \A<a(?=\s)(?:"[^"]*"|'[^']*'|[^'">])*?
      \shref\s*=\s*["']?\K/(?!/)[^\s"'<>]*
    }ix

    def self.prefix(html, baseurl, routes = {})
      base = baseurl.to_s.delete_suffix("/")
      return html if base.empty? && routes.empty?

      html.gsub(TAG) do |tag|
        next tag unless tag.match?(/\A<a\s/i)

        tag.sub(ROOT_HREF) do |href|
          path, suffix = href.split(/(?=[?#])/, 2)
          local = path == base || path.start_with?("#{base}/") ? path.delete_prefix(base) : path
          target = unless tag.match?(/\shreflang=["']en["']/i)
                     routes[local] || routes["#{local}/"]
                   end
          "#{base}#{target || local}#{suffix}"
        end
      end
    end
  end
end

Jekyll::Hooks.register [:pages, :documents], :post_render do |page|
  next unless page.output_ext == ".html"

  routes = page.data["lang"] == "de" ? page.site.data.fetch("german_routes", {}) : {}
  page.output = Jekyll::ProjectLinks.prefix(page.output, page.site.config["baseurl"], routes)
end
