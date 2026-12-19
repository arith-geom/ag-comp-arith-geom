# frozen_string_literal: true

require "minitest/autorun"
require "tmpdir"
require "jekyll"
require_relative "../_plugins/member_generator"

class MemberFieldsTest < Minitest::Test
  def profile(fields)
    Dir.mktmpdir do |source|
      site = Jekyll::Site.new(Jekyll.configuration(
        "source" => source, "destination" => File.join(source, "_site"), "quiet" => true
      ))
      member = { "name" => "Example Researcher" }.merge(fields)
      site.data["members"] = { "sections" => [{ "members" => [member] }] }
      Jekyll::MemberGenerator.new.generate(site)
      site.pages.fetch(0).data
    end
  end

  def test_cms_fields_and_legacy_aliases
    aliases = [{ "name" => " Smith " }, "Former Name", { "name" => "" }, nil, "Smith"]
    data = profile("aliases" => aliases, "orcid" => "0000-0002-6443-564X",
                   "research_interests" => ["Number theory", "Arithmetic geometry"])
    assert_equal ["Smith", "Former Name"], data["aliases"]
    assert_equal " Smith ", aliases.first["name"]
    assert_equal "0000-0002-6443-564X", data["orcid"]
    assert_equal ["Number theory", "Arithmetic geometry"], data["research_interests"]
  end

  def test_legacy_research_text_and_full_orcid_url
    data = profile("research_interests" => "Arithmetic, geometry and algebra",
                   "orcid" => "https://orcid.org/0000-0002-1825-0097/")
    assert_equal ["Arithmetic, geometry and algebra"], data["research_interests"]
    assert_equal "0000-0002-1825-0097", data["orcid"]
  end

  def test_empty_fields_and_invalid_identifiers_are_omitted
    data = profile("orcid" => "invalid", "research_interests" => [" "])
    assert_nil data["orcid"]
    assert_nil data["research_interests"]
    assert_empty data["aliases"]
  end
end
