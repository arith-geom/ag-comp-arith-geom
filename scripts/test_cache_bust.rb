# frozen_string_literal: true

require "fileutils"
require "jekyll"
require "minitest/autorun"
require "tmpdir"
require_relative "../_plugins/cache_bust_filters"

class AssetVersionTest < Minitest::Test
  def render_checkout(timestamp:, color: "red", script: "example()")
    Dir.mktmpdir do |dir|
      src = File.join(dir, "src")
      dest = File.join(dir, "out")
      FileUtils.mkdir_p(["assets/css", "_sass"].map { |path| File.join(src, path) })
      File.write(File.join(src, "assets/site.js"), script)
      File.write(File.join(src, "_sass/_palette.scss"), "$color: #{color};")
      File.write(File.join(src, "assets/css/main.scss"), <<~SCSS)
        ---
        ---
        @use 'palette';
        body { color: palette.$color; }
      SCSS
      %w[first second].each do |name|
        File.write(File.join(src, "#{name}.html"), <<~LIQUID)
          ---
          ---
          {{ '/assets/css/main.css' | relative_url | bust_css_cache }}
          {{ '/group/assets/site.js?lang=en#example' | bust_file_cache }}
          {{ 'https://example.org/site.js' | bust_file_cache }}
          {{ '/missing.js' | bust_file_cache }}
        LIQUID
      end
      File.utime(timestamp, timestamp, *Dir.glob("#{src}/**/*").select { |file| File.file?(file) })
      config = Jekyll.configuration("source" => src, "destination" => dest,
                                    "baseurl" => "/group", "quiet" => true, "disable_disk_cache" => true)
      Jekyll::Site.new(config).process
      first = File.read(File.join(dest, "first.html"))
      assert_equal first, File.read(File.join(dest, "second.html"))
      fingerprint = Digest::SHA256.file(File.join(dest, "assets/css/main.css")).hexdigest[0, 16]
      assert_includes first, "/group/assets/css/main.css?v=#{fingerprint}"
      first.lines.map(&:strip)
    end
  end

  def test_only_changed_assets_get_new_urls
    first = render_checkout(timestamp: 100_000)
    assert_equal first, render_checkout(timestamp: 200_000)
    assert_match %r{\A/group/assets/css/main\.css\?v=[a-f0-9]{16}\z}, first[0]
    assert_match %r{\A/group/assets/site\.js\?lang=en&v=[a-f0-9]{16}#example\z}, first[1]
    assert_equal ["https://example.org/site.js", "/missing.js"], first.last(2)

    css = render_checkout(timestamp: 100_000, color: "blue")
    refute_equal first[0], css[0]
    assert_equal first[1], css[1]
    js = render_checkout(timestamp: 100_000, script: "changed()")
    assert_equal first[0], js[0]
    refute_equal first[1], js[1]
  end
end
