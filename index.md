---
layout: page
title: "Computational Arithmetic Geometry"
description: "Official website of the Computational Arithmetic Geometry research group at Heidelberg University, led by Prof. Dr. Gebhard Böckle. Discover our research, publications, and team."
permalink: /
nav_order: 1
has_content_h1: true
---

{% assign default_image = '/assets/img/heidelberg-4963800_1920.jpg' %}
{% assign hero_image = site.data.home.hero.image | strip | default: default_image %}
{% assign hero_alt = site.data.home.hero.image_alt | strip %}
{% assign hero_description = site.data.home.hero.description %}
{% assign cards = site.data.home.feature_cards %}
{% if page.lang == 'de' %}
  {% assign hero_alt = site.data.german.home.image_alt | strip %}
  {% assign hero_description = site.data.german.home.description %}
  {% assign cards = site.data.german.home.cards | default: cards %}
  {% if hero_image == default_image %}
    {% assign hero_alt = hero_alt | default: 'Blick auf Heidelberg und das Schloss' %}
  {% endif %}
{% endif %}
<div class="hero-header">
  <picture>
    {% if hero_image == default_image %}
    {% assign hero_alt = hero_alt | default: 'Panoramic view of Heidelberg, home to the Computational Arithmetic Geometry research group at Heidelberg University.' %}
    <source
      type="image/webp"
      srcset="{{ '/assets/img/heidelberg-480.webp' | relative_url }} 480w, {{ '/assets/img/heidelberg-960.webp' | relative_url }} 960w, {{ '/assets/img/heidelberg-1440.webp' | relative_url }} 1440w"
      sizes="calc(100vw - 40px)"
    >
    {% endif %}
    <img src="{{ hero_image | relative_url | escape }}" alt="{{ hero_alt | escape }}" class="hero-image"
         {% if hero_image == default_image %}width="1920" height="1280"{% endif %}
         fetchpriority="high" decoding="async">
  </picture>
  <div class="hero-overlay">
    <div class="hero-content">
      <h1 class="hero-title" lang="en">{{ site.data.home.hero.title | escape }}</h1>
      <p class="hero-subtitle">{{ site.data.home.hero.subtitle | escape }}</p>
      <div class="hero-description">{{ hero_description | strip_html | markdownify }}</div>
    </div>
  </div>
</div>




<!-- Main Feature Cards -->
<div class="content-grid">
  {% for card in cards %}
  {% assign shared = site.data.home.feature_cards | where: 'link', card.link | first %}
  <div class="feature-card">
    <div class="card-header">
      <div class="card-icon">
        <i class="{{ card.icon | default: shared.icon | escape }}" aria-hidden="true"></i>
      </div>
      <h2>{{ card.title | escape }}</h2>
    </div>
    <div class="card-body">
      <div>{{ card.content | default: card.text | strip_html | markdownify }}</div>
    </div>
    <div class="card-footer">
      <a href="{{ card.link | sanitize_url | relative_url | escape }}" class="card-link">
        <i class="{{ card.link_icon | default: shared.link_icon | escape }}" aria-hidden="true"></i>{{ card.link_text | default: card.button | escape }}
      </a>
    </div>
  </div>
  {% endfor %}
</div>
