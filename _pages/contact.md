---
layout: page
title: Contact
description: "Contact information for the Computational Arithmetic Geometry group at Heidelberg University, including address, email, and phone."
permalink: /contact/
nav: true
excerpt_separator: ""
de_labels:
  IWR (Interdisciplinary Center for Scientific Computing): IWR (Interdisziplinäres Zentrum für Wissenschaftliches Rechnen)
  Heidelberg University: Universität Heidelberg
  Germany: Deutschland
  "Office hours: Mon-Fri, 9:00-17:00 CET": "Bürozeiten: Mo–Fr, 9:00–17:00 Uhr MEZ"
  For official correspondence: Für den offiziellen Schriftverkehr
  ? >-
    Located in the Neuenheimer Feld campus area, our research group is
    part of Heidelberg University's prestigious Interdisciplinary Center for
    Scientific Computing (IWR).
  : Unsere Arbeitsgruppe gehört zum Interdisziplinären Zentrum für Wissenschaftliches Rechnen (IWR) der Universität Heidelberg auf dem Campus Im Neuenheimer Feld.
  ? >-
    For general inquiries about our research group, collaborations, or
    administrative matters, please use the contact information above.
  : Bei Fragen zur Arbeitsgruppe, zu Kooperationen oder zur Verwaltung erreichen Sie uns unter den oben genannten Nummern.
  ? >-
    We welcome inquiries about our research, potential collaborations, and
    academic opportunities.
  : Wir freuen uns über Anfragen zu unserer Forschung, zu Kooperationen und zu wissenschaftlichen Perspektiven.
  ? >-
    Whether you're interested in our research areas, considering graduate
    studies, or exploring collaboration opportunities, we'd be happy to hear
    from you.
  : Sie interessieren sich für unsere Forschungsgebiete, eine Promotion oder eine Zusammenarbeit? Schreiben Sie uns gerne.
---
{% if page.lang == 'de' %}{% assign labels = page.de_labels %}{% endif %}
<div class="contact-grid">
  {% for location in site.data.contact.address %}
  <div class="feature-card location-card">
    <div class="card-header">
      <div class="card-icon">
        <i class="fas fa-map-marker-alt" aria-hidden="true"></i>
      </div>
      <h2>{{ location.title | escape }}</h2>
    </div>
    <div class="card-body">
      <div class="address-block">
        <p><strong>{{ labels[location.institution] | default: location.institution | escape }}</strong></p>
        <p>{{ labels[location.university] | default: location.university | escape }}</p>
        {% if location.building and location.building != empty %}<p>{{ location.building | escape }}</p>{% endif %}
        <p>{{ location.street | escape }}</p>
        <p>{{ location.city | escape }}, {{ labels[location.country] | default: location.country | escape }}</p>
      </div>
      <div class="location-description">
        <div>{{ labels[location.description] | default: location.description | markdownify }}</div>
      </div>
      <div class="map-wrapper">
        <iframe
          width="100%"
          height="300"
          class="contact-map"
          loading="lazy"
          allowfullscreen
          title="{% if page.lang == 'de' %}Standort von {{ location.title | escape }}{% else %}Map showing location{% endif %}"
          src="{{ location.map_url | escape }}">
        </iframe>
      </div>
    </div>
  </div>
  {% endfor %}

  {% for detail in site.data.contact.contact_details %}
  <div class="feature-card">
    <div class="card-header">
      <div class="card-icon">
        <i class="fas fa-address-book" aria-hidden="true"></i>
      </div>
      <h2>{% if page.lang == 'de' %}Telefon und Fax{% else %}Contact Details{% endif %}</h2>
    </div>
    <div class="card-body">
      <div class="contact-info">
        {% assign phone = detail.phone | strip %}
        {% assign assistant_phone = detail.assistant_phone | strip %}
        {% if phone != empty or assistant_phone != empty %}
        <div class="info-item">
          <div class="info-icon">
            <i class="fas fa-phone" aria-hidden="true"></i>
          </div>
          <div class="info-content">
            {% if phone != empty %}
            <strong class="info-label">{% if page.lang == 'de' %}Gruppenleitung{% else %}Group leader{% endif %}</strong>
            <a class="info-value" href="tel:{{ phone | remove: ' ' | escape }}">{{ phone | escape }}</a>
            {% endif %}
            {% if assistant_phone != empty %}
            <strong class="info-label">{% if page.lang == 'de' %}Assistenz{% else %}Assistant{% endif %}</strong>
            <a class="info-value" href="tel:{{ assistant_phone | remove: ' ' | escape }}">{{ assistant_phone | escape }}</a>
            {% endif %}
            {% if detail.phone_hours and detail.phone_hours != empty %}<small class="info-description">{{ labels[detail.phone_hours] | default: detail.phone_hours | escape }}</small>{% endif %}
          </div>
        </div>
        {% endif %}
        {% if detail.fax and detail.fax != empty %}
        <div class="info-item">
          <div class="info-icon">
            <i class="fas fa-fax" aria-hidden="true"></i>
          </div>
          <div class="info-content">
            <strong class="info-label">Fax</strong>
            <span class="info-value">{{ detail.fax | escape }}</span>
            {% if detail.fax_note and detail.fax_note != empty %}<small class="info-description">{{ labels[detail.fax_note] | default: detail.fax_note | escape }}</small>{% endif %}
          </div>
        </div>
        {% endif %}
      </div>
      <div class="contact-description">
        <div>{{ labels[detail.general_info] | default: detail.general_info | markdownify }}</div>
      </div>
    </div>
  </div>
  {% endfor %}

  {% for email in site.data.contact.email %}
  <div class="feature-card">
    <div class="card-header">
      <div class="card-icon">
        <i class="fas fa-envelope" aria-hidden="true"></i>
      </div>
      <h2>{% if page.lang == 'de' %}E-Mail{% else %}Get in Touch{% endif %}</h2>
    </div>
    <div class="card-body">
      <div class="email-info">
        <div>{{ labels[email.intro] | default: email.intro | markdownify }}</div>
        {% assign group_email = site.data.contact.contact_details.first.group_email %}
        {% if group_email and group_email != empty and group_email != email.address %}
        <div class="email-address">
          <span class="info-label">{% if page.lang == 'de' %}Arbeitsgruppe{% else %}Research group{% endif %}</span>
          <a href="mailto:{{ group_email | escape }}"><strong>{{ group_email | escape }}</strong></a>
        </div>
        {% endif %}
        <div class="email-address">
          <span class="info-label">{% if page.lang == 'de' %}Sekretariat{% else %}Secretariat{% endif %}</span>
          <a href="mailto:{{ email.address | escape }}"><strong>{{ email.address | escape }}</strong></a>
        </div>
      </div>
      <div class="contact-description">
        <div>{{ labels[email.outro] | default: email.outro | markdownify }}</div>
      </div>
    </div>
  </div>
  {% endfor %}
</div>
