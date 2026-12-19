---
layout: page
permalink: "/members/"
nav: true
nav_order: 3
show_title: false
title: Group Members
description: "Meet the team of the Computational Arithmetic Geometry research group at Heidelberg University, including professors, researchers, and students."
excerpt_separator: ""
---

<div class="members-page">
  {% assign photo_loading = "eager" %}
  {% for section in site.data.members.sections %}
    {% assign photo_size = 45 %}
    {% if section.layout == "big" %}{% assign photo_size = 120 %}{% endif %}
    {% assign section_slug = section.title | slugify: "latin" %}
    {% assign layout_class = section.layout | default: "medium" | prepend: "section-layout-" %}
    <div class="member-section member-section-{{ section_slug }} {{ layout_class }}">
      <h2 class="section-title">
        {% if page.lang == "de" %}
          {% case section.title %}
            {% when "Head" %}Leitung
            {% when "Secretary" %}Sekretariat
            {% when "Members" %}Mitglieder
            {% when "Former Members" %}Ehemalige Mitglieder
            {% else %}{{ section.title | escape }}
          {% endcase %}
        {% else %}
          {{ section.title | escape }}
        {% endif %}
      </h2>
      <div class="content-grid {{ section_slug }}-grid">


        {% for member in section.members %}

          <div class="feature-card member-card" style="position: relative;">
            <div class="card-header {% if member.description %}bordered{% endif %}">
              {% if section.title != "Former Members" %}
              <div class="member-photo-container">
                {% if member.photo %}
                  <img src="{{ member.photo | relative_url | escape }}" alt="{% if page.lang == 'de' %}Foto von{% else %}Photo of{% endif %} {{ member.name | escape }}"
                    class="member-photo" width="{{ photo_size }}" height="{{ photo_size }}"
                    loading="{{ photo_loading }}" decoding="async">
                  {% assign photo_loading = "lazy" %}
                {% else %}
                  <div class="member-photo-placeholder"><i class="fas fa-user"></i></div>
                {% endif %}
              </div>
              {% endif %}
              <div class="member-header-info">
                <h3 class="member-name {% if member.name.size > 25 %}long-name{% endif %}">
                  {% assign member_slug = member | member_slug %}
                  <a href="{{ '/members/' | append: member_slug | append: '/' | relative_url }}" class="text-reset text-decoration-none stretched-link">{{ member.name | escape }}</a>
                </h3>
                <p class="member-role">{% include member-role.html role=member.role %}</p>
              </div>
            </div>
            {% if member.description %}
            <div class="card-body">
              <div class="member-description">{{ member.description | strip_html | markdownify }}</div>
            </div>
            {% endif %}


          </div>
        {% endfor %}
      </div>
    </div>
  {% endfor %}
</div>

<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "CollectionPage",
  "url": {{ page.url | absolute_url | jsonify }},
  "mainEntity": {
    "@type": "ItemList",
    {% assign all_members = site.generated_members | where: "membership_status", "Current" %}
    "numberOfItems": {{ all_members.size }},
    "itemListElement": [
      {% for member in all_members %}
        {% assign profile_url = member.url %}
        {% if page.lang == "de" %}{% assign profile_url = site.data.german_routes[member.url] | default: member.url %}{% endif %}
        {
          "@type": "ListItem",
          "position": {{ forloop.index }},
          "name": {{ member.title | jsonify }},
          "url": {{ profile_url | absolute_url | jsonify }}
        }{% unless forloop.last %},{% endunless %}
      {% endfor %}
    ]
  }
}
</script>

<script>
document.addEventListener('DOMContentLoaded', function() {
  function equalizeCardHeights() {
    const sections = document.querySelectorAll('.member-section');

    sections.forEach(section => {
      const cards = section.querySelectorAll('.member-card');
      if (cards.length === 0) return;

      // Reset heights to auto to get natural height
      cards.forEach(card => card.style.height = 'auto');

      // Find max height
      let maxHeight = 0;
      cards.forEach(card => {
        const height = card.offsetHeight;
        if (height > maxHeight) {
          maxHeight = height;
        }
      });

      // Apply max height to all cards in this section
      cards.forEach(card => card.style.height = maxHeight + 'px');
    });
  }

  // Run on load
  equalizeCardHeights();

  // Run on resize with debounce
  let timeout;
  window.addEventListener('resize', function() {
    clearTimeout(timeout);
    timeout = setTimeout(equalizeCardHeights, 100);
  });
});
</script>
