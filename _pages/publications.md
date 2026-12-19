---
layout: page
permalink: "/publications/"
nav: true
nav_order: 5
show_title: false
has_content_h1: true
mathjax: true
order: 100
title: Publications
description: "Browse the comprehensive list of publications from the Computational Arithmetic Geometry research group, including journal articles, preprints, and books."
excerpt_separator: ""
scripts:
  - /assets/js/publication-search.js
---

{% if page.lang == 'de' %}
  {% assign publication_search = "Publikationen durchsuchen" %}
{% else %}
  {% assign publication_search = "Search publications" %}
{% endif %}
<div class="publications-container">
  <header class="publication-page-heading">
    <h1 id="publications-heading">{{ page.title | escape }}</h1>
    <p>{% if page.lang == 'de' %}Hier finden Sie Artikel, Preprints, Bücher und Software der Forschungsgruppe.{% else %}Browse articles, preprints, books, and software from the research group.{% endif %}</p>
  </header>
  <section class="publication-search-panel" aria-label="{% if page.lang == 'de' %}Publikationen filtern{% else %}Filter publications{% endif %}">
    <form class="publication-search" role="search" aria-label="{{ publication_search }}" novalidate>
      <label class="visually-hidden" for="publication-search-input">{{ publication_search }}</label>
      <div class="publication-search-control">
        <i class="fas fa-search" aria-hidden="true"></i>
        <input
          id="publication-search-input"
          type="search"
          inputmode="search"
          autocomplete="off"
          placeholder="{{ publication_search }}"
          aria-controls="publication-grid"
          aria-describedby="publication-result-count"
        >
        <button type="button" class="publication-search-clear" aria-label="{% if page.lang == 'de' %}Suche zurücksetzen{% else %}Clear publication search{% endif %}" hidden>{% if page.lang == 'de' %}Löschen{% else %}Clear{% endif %}</button>
      </div>
    </form>
    <div class="search-results-header" aria-live="polite" aria-atomic="true">
      <i class="fas fa-list" aria-hidden="true"></i>
      <span class="results-count" id="publication-result-count">{{ site.data.publications.publications.size }} {% if page.lang == 'de' %}Publikationen{% else %}publications{% endif %}</span>
    </div>
  </section>
  <div class="publication-grid" id="publication-grid">
    {% assign all_pubs = site.data.publications.publications %}
    {% assign pubs_with_year = all_pubs | where_exp: "item", "item.year != nil and item.year != ''" %}
    {% assign pubs_without_year = all_pubs | where_exp: "item", "item.year == nil or item.year == ''" %}

    {% assign sorted_pubs = pubs_with_year | sort: "year" | reverse %}

    {% assign ordered_pubs = sorted_pubs | concat: pubs_without_year %}
    {% for pub in ordered_pubs %}
      {% assign pub_slug = pub | publication_slug %}
      <div class="publication-card"
           {% if pub.doi %}data-doi="{{ pub.doi | escape }}"{% endif %}
           {% if pub.isbn %}data-isbn="{{ pub.isbn | escape }}"{% endif %}
           {% if pub.mr_number %}data-mr="{{ pub.mr_number | escape }}"{% endif %}>
        <div class="publication-main">
          <div class="publication-title">
            <a href="{{ '/publications/' | append: pub_slug | append: '/' | relative_url }}" class="text-decoration-none text-dark">{{ pub.title | escape }}</a>
            {% if pub.year %}
              <span class="text-muted ms-2 small">({{ pub.year | escape }})</span>
            {% endif %}
          </div>
          <div class="publication-details">
            {{ pub.journal_details | default: pub.journal_name | escape }}
          </div>
          <div class="publication-authors">
            {% if pub.author_list and pub.author_list != empty %}
              {{ pub.author_list | map: 'name' | join: ', ' | escape }}
            {% else %}
              {{ pub.authors | escape }}
            {% endif %}
          </div>

        </div>
        <div class="publication-sidebar">
          {% if pub.status %}
            <span class="publication-status text-decoration-none badge-custom badge-custom-{{ pub.status | slugify: 'latin' }}">
              <i class="fas {% case pub.status %}{% when 'Journal Article' %}fa-newspaper{% when 'Book' %}fa-book{% when 'Submitted' %}fa-file-import{% when 'Preprint' %}fa-file-alt{% else %}fa-file{% endcase %}"></i> {% include publication-label.html label=pub.status %}
            </span>
          {% endif %}
          {% if pub.mr_number and pub.mr_number != "" %}
          <a href="https://mathscinet.ams.org/mathscinet/article?mr={{ pub.mr_number | remove: 'MR' | escape }}" target="_blank" rel="noopener noreferrer" class="btn-custom btn-custom-outline btn-custom-sm">
            {{ pub.mr_number | escape }}
          </a>
          {% endif %}
          {% if pub.type == "Article" %}
            <span class="badge-custom badge-custom-danger">
              <i class="fas fa-file-pdf"></i> {% include publication-label.html label=pub.type %}
            </span>
          {% endif %}
        </div>
      </div>
    {% endfor %}
  </div>
  <p class="publication-search-empty" hidden>{% if page.lang == 'de' %}Keine Publikationen gefunden.{% else %}No publications match your search.{% endif %}</p>

  {% if site.data.publications.software %}
  <div class="software-section mt-5">
    <h2>{% if page.lang == 'de' %}Softwarepakete{% else %}Software Packages{% endif %}</h2>
    <div class="publication-grid">
      {% for software in site.data.publications.software %}
        {% assign safe_software_link = software.link | sanitize_url %}
        {% assign safe_thesis_link = software.thesis | sanitize_url %}
        <div class="publication-card">
          <div class="publication-main">
            <div class="publication-title">
              {% if software.link and safe_software_link != "#" %}
                <a href="{{ safe_software_link | escape }}" target="_blank" rel="noopener noreferrer" class="text-decoration-none text-dark">{{ software.title | escape }}</a>
              {% else %}
                {{ software.title | escape }}
              {% endif %}
            </div>
            <div class="publication-details">
              {{ software.description | markdownify }}
            </div>
            <div class="publication-authors">
              {% if page.lang == 'de' %}Von{% else %}By{% endif %} {{ software.author | escape }}
            </div>
            {% if software.thesis and safe_thesis_link != "#" %}
            <div class="publication-links mt-2">
               <a href="{{ safe_thesis_link | escape }}" target="_blank" rel="noopener noreferrer">{% include publication-label.html label="Thesis" %}</a>
            </div>
            {% endif %}
          </div>
          <div class="publication-sidebar">
             {% if software.link and safe_software_link != "#" %}
             <a href="{{ safe_software_link | escape }}" target="_blank" rel="noopener noreferrer" class="btn-custom btn-custom-outline btn-custom-sm">
                <i class="fas fa-code"></i> {% include publication-label.html label=software.link_text %}
             </a>
             {% endif %}
          </div>
        </div>
      {% endfor %}
    </div>
  </div>
  {% endif %}
</div>

{% capture collection_json %}
{
  "@context": "https://schema.org",
  "@type": "CollectionPage",
  "url": {{ page.url | absolute_url | jsonify }},
  "mainEntity": {
    "@type": "ItemList",
    "numberOfItems": {{ site.data.publications.publications.size }},
    "itemListElement": [
    {% for pub in ordered_pubs %}
    {% assign pub_slug = pub | publication_slug %}
    {% assign pub_url = '/publications/' | append: pub_slug | append: '/' %}
    {% if page.lang == 'de' %}{% assign pub_url = site.data.german_routes[pub_url] %}{% endif %}
    {
      "@type": "ListItem",
      "position": {{ forloop.index }},
      "name": {{ pub.title | jsonify }},
      "url": {{ pub_url | absolute_url | jsonify }}
    }{% unless forloop.last %},{% endunless %}
    {% endfor %}
    ]
  }
}
{% endcapture %}
<script type="application/ld+json">{{ collection_json | replace: '<', '\u003c' }}</script>
