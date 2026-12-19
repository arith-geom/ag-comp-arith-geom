# frozen_string_literal: true

require 'minitest/autorun'
require 'jekyll'
require_relative '../_plugins/linkify_authors'

class AuthorDirectoryTest < Minitest::Test
  def setup
    @members = [
      { 'name' => 'Prof. Dr. Gebhard Böckle', 'slug' => 'group-leader' },
      { 'name' => 'Dr. Peter Gräf' },
      { 'name' => 'Dr. Oguz Gezmiş' },
      { 'name' => 'Sriram Chinthalagiri Venkata', 'aliases' => [{ 'name' => 'C.V. Sriram' }] }
    ]
    @directory = Jekyll::AuthorDirectory.new(@members)
  end

  def test_transliterations_and_initials_match_without_changing_the_spelling
    assert_equal %w[group-leader dr-peter-graf dr-oguz-gezmis],
                 @directory.slugs_for('Joint with G. Boeckle, P. Graef and Oğuz Gezmis')
    assert_equal %w[dr-peter-graf sriram-chinthalagiri-venkata],
                 @directory.slugs_for('P. M. Gräf, C. V. Sriram')
    assert_equal 'Joint with <a href="/members/dr-peter-graf/">P. Graef</a>, &lt;Anonymous&gt;',
                 @directory.linkify('Joint with P. Graef, <Anonymous>')
  end

  def test_rejects_substrings_mismatched_initials_and_ambiguous_surnames
    ambiguous = Jekyll::AuthorDirectory.new(@members + [{ 'name' => 'Julia Gräf' }])
    assert_empty ambiguous.slugs_for('Gräf, Dr. Graef, Gräf-Schmidt, A. Gräf, Another Gräf')
    assert_equal %w[dr-peter-graf], ambiguous.slugs_for('P. Gräf')
    assert_equal 'Gräf &amp; <a href="/members/group-leader/">Prof. Dr. Böckle</a>',
                 ambiguous.linkify('Gräf & Prof. Dr. Böckle')
  end

  def test_structured_ids_are_authoritative
    authors = [{ 'name' => 'G. B.', 'member_id' => 'group-leader' },
               { 'name' => 'Gräf', 'member_id' => 'unresolved' }]
    assert_equal ['group-leader'], @directory.publication_slugs('author_list' => authors, 'authors' => 'Peter Gräf')
    assert_equal '<a href="/members/group-leader/">G. B.</a>, Gräf', @directory.linkify(authors)
    assert_equal ['dr-peter-graf'], @directory.publication_slugs('author_list' => [], 'authors' => 'P. Graef')
  end

  def test_reuses_only_the_same_site_and_dataset
    site = Struct.new(:data).new({ 'members' => { 'sections' => [{ 'members' => @members }] } })
    directory = Jekyll::AuthorDirectory.for(site)
    assert_same directory, Jekyll::AuthorDirectory.for(site)
    assert_equal ['group-leader'], directory.slugs_for('Böckle')
    site.data['members'] = []
    assert_empty Jekyll::AuthorDirectory.for(site).slugs_for('Böckle')
  end
end
