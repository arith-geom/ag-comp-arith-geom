# frozen_string_literal: true

require "minitest/autorun"
require "json"
require "tmpdir"
require "jekyll"
require_relative "../_plugins/member_generator"

class MemberFieldsTest < Minitest::Test
  def profile(fields, section = "Members", publications = [])
    Dir.mktmpdir do |source|
      site = Jekyll::Site.new(Jekyll.configuration(
        "source" => source, "destination" => File.join(source, "_site"), "quiet" => true
      ))
      member = { "name" => "Example Researcher" }.merge(fields)
      site.data["members"] = { "sections" => [{ "title" => section, "members" => [member] }] }
      site.data["publications"] = { "publications" => publications }
      Jekyll::MemberGenerator.new.generate(site)
      site.pages.fetch(0).data
    end
  end

  def person(data)
    source = File.read(File.expand_path("../_layouts/member.html", __dir__))
    template = Liquid::Template.parse(source[source.index("{% capture profile_json %}")..])
    config = { "url" => "https://example.org", "baseurl" => "/group", "title" => "Example group" }
    site = Struct.new(:config, :filter_cache).new(config, {})
    html = template.render!({ "site" => config, "page" => data.merge("url" => "/members/test/") },
                            filters: [Jekyll::Filters], registers: { site: site })
    JSON.parse(html[/<script type="application\/ld\+json">(.*?)<\/script>/m, 1]).fetch("mainEntity")
  end

  def test_former_and_visiting_members_do_not_claim_employment
    data = profile({ "role" => "Former Member", "membership_end" => "2021" }, "Former Members")
    former = person(data)
    refute former.key?("worksFor")
    refute former.key?("jobTitle")
    refute former.key?("sameAs")
    assert_includes former["description"], "Example Researcher"
    assert_includes former["description"], "until 2021"
    assert_equal "Former", profile({}, "Former Members")["membership_status"]
    assert_equal "Former", profile("role" => "Former Member")["membership_status"]
    visitor = person(profile("membership_status" => "Visitor", "affiliation" => "Other institution"))
    refute visitor.key?("worksFor")
    assert_equal "Other institution", visitor.dig("affiliation", "name")
  end

  def test_profile_urls_include_orcid_without_resource_links
    links = [{ "url" => "https://example.org/me", "text" => "Website" },
             { "url" => "https://example.org/course", "text" => "Teaching" }]
    researcher = person(profile("links" => links, "orcid" => "0000-0002-1825-0097"))
    assert_equal "Example group", researcher.dig("worksFor", "name")
    assert_equal ["https://orcid.org/0000-0002-1825-0097", "https://example.org/me"], researcher["sameAs"]
  end

  def test_publications_use_stable_ids_before_legacy_author_text
    by_id = { "author_list" => [{ "name" => "Previous name", "member_id" => "peter" }] }
    unrelated = { "authors" => "P. Gräf", "author_list" => [{ "name" => "A. Other" }] }
    spelling = { "authors" => "Joint with P. Graef" }
    data = profile({ "name" => "Dr. Peter Gräf", "slug" => "peter" }, "Former Members",
                   [by_id, unrelated, spelling, { "authors" => "Gräfson" }])
    assert_equal [by_id, spelling], data.dig("related", "publications")
    legacy = { "authors" => "Oğuz Gezmis" }
    assert_equal [legacy], profile({ "name" => "Dr. Oguz Gezmiş" }, "Former Members",
                                  [legacy]).dig("related", "publications")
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
