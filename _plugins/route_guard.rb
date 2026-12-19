# frozen_string_literal: true

module Jekyll
  module RouteGuard
    module_function

    # Use the same files and destination paths as Site#write. This catches
    # collisions after slugification, truncation and permalink resolution.
    def check(site)
      outputs = {}
      site.each_site_file do |item|
        destination = item.destination(site.dest)
        previous = outputs[destination]
        if previous
          path = destination.delete_prefix(site.dest)
          raise Errors::FatalException,
                "Duplicate output #{path} for #{describe(previous)} and #{describe(item)}. " \
                "Give the entries distinct names, titles or permalinks. " \
                "Punctuation alone may produce the same URL."
        end
        outputs[destination] = item
      end
    end

    def describe(item)
      title = item.data["title"] if item.respond_to?(:data)
      return item.relative_path unless title

      label = case item.data["layout"]
              when "member" then "member"
              when "publication_subpage" then "publication"
              when "teaching_subpage" then "course"
              when "redirect" then "shortlink"
              else "page"
              end
      "#{label} #{title.inspect}"
    end
  end
end

Jekyll::Hooks.register :site, :post_render do |site|
  Jekyll::RouteGuard.check(site)
end
