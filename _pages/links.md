---
layout: page
permalink: /links/
nav: true
nav_order: 4
title: Links
description: "Useful links to external resources, number theory tools, and related research groups."
excerpt_separator: ""
de_labels:
  Heidelberg University: Universität Heidelberg
  DFG Research Projects: DFG-Forschungsprojekte
  Academic Resources: Wissenschaftliche Ressourcen
  Interdisciplinary Center for Scientific Computing (IWR): Interdisziplinäres Zentrum für Wissenschaftliches Rechnen (IWR)
  Institute of Mathematics Heidelberg: Mathematisches Institut Heidelberg
  Faculty of Mathematics and Computer Sciences: Fakultät für Mathematik und Informatik
---

{% if page.lang == 'de' %}{% assign labels = page.de_labels %}{% endif %}
<div class="content-grid">
  {% for group in site.data.links.groups %}
  <div class="feature-card">
    <div class="card-header">
      <div class="card-icon">
        <i class="{{ group.icon | escape }}" aria-hidden="true"></i>
      </div>
      <h3>{{ labels[group.title] | default: group.title | escape }}</h3>
    </div>
    <div class="card-body">
      <div class="links-container">
        {% for link in group.links %}
        <a href="{{ link.url | sanitize_url | escape }}" target="_blank" rel="noopener" class="link-item">
          <div class="link-title">{{ labels[link.title] | default: link.title | escape | markdownify }}</div>
          <span class="link-url">{{ link.url | escape }}</span>
        </a>
        {% endfor %}
      </div>
    </div>
  </div>
  {% endfor %}
</div>
