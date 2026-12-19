---
layout: page
permalink: "/research/"
nav: true
nav_order: 2
show_title: false
order: 100
title: Research Areas
mathjax: true
description: "Explore the research areas of the Computational Arithmetic Geometry group at Heidelberg University."
excerpt_separator: ""
---

{% if page.lang == 'de' %}
  {% assign areas = site.data.german.research.areas %}
  {% assign read_more = 'Mehr erfahren' %}
{% else %}
  {% assign areas = site.data.research.research_areas %}
  {% assign read_more = 'Read more' %}
{% endif %}

<div class="research-section">
  <div class="content-grid">

    {% for area in areas %}
    {% if page.lang == 'de' %}
      {% assign detail_url = site.data.german_routes[area.link] | default: area.link %}
    {% else %}
      {% assign detail = site.research | where: "title", area.title | first %}
      {% assign detail_url = detail.url %}
    {% endif %}
    <div class="feature-card">
      <div class="card-header">
        <div class="card-icon">
          <i class="{{ area.icon | default: 'fas fa-book' | escape }}" aria-hidden="true"></i>
        </div>
        <h2>{{ area.title | escape }}</h2>
      </div>
      <div class="card-body">
        {% if page.lang == 'de' %}
          <p>{{ area.text | escape }}</p>
        {% else %}
          {{ area.content | strip_html | markdownify }}
        {% endif %}
      </div>
      {% if detail_url %}
      <div class="card-footer">
        <a class="card-link" href="{{ detail_url | sanitize_url | relative_url | escape }}"
           aria-label="{{ read_more }} – {{ area.title | escape }}">{{ read_more }}</a>
      </div>
      {% endif %}
    </div>
    {% endfor %}

  </div>
</div>
