---
layout: page
title: Contact
description: "Contact information for the Computational Arithmetic Geometry group at Heidelberg University, including address, email, and phone."
permalink: /contact/
nav: true
excerpt_separator: ""
---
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
        <p><strong>{{ location.institution | escape }}</strong></p>
        <p>{{ location.university | escape }}</p>
        {% if location.building and location.building != empty %}<p>{{ location.building | escape }}</p>{% endif %}
        <p>{{ location.street | escape }}</p>
        <p>{{ location.city | escape }}, {{ location.country | escape }}</p>
      </div>
      <div class="location-description">
        <div>{{ location.description | markdownify }}</div>
      </div>
      <div class="map-wrapper">
        <iframe
          width="100%"
          height="300"
          class="contact-map"
          loading="lazy"
          allowfullscreen
          title="Map showing location"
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
      <h2>Contact Details</h2>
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
            <strong class="info-label">Group leader</strong>
            <a class="info-value" href="tel:{{ phone | remove: ' ' | escape }}">{{ phone | escape }}</a>
            {% endif %}
            {% if assistant_phone != empty %}
            <strong class="info-label">Assistant</strong>
            <a class="info-value" href="tel:{{ assistant_phone | remove: ' ' | escape }}">{{ assistant_phone | escape }}</a>
            {% endif %}
            {% if detail.phone_hours and detail.phone_hours != empty %}<small class="info-description">{{ detail.phone_hours | escape }}</small>{% endif %}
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
            {% if detail.fax_note and detail.fax_note != empty %}<small class="info-description">{{ detail.fax_note | escape }}</small>{% endif %}
          </div>
        </div>
        {% endif %}
      </div>
      <div class="contact-description">
        <div>{{ detail.general_info | markdownify }}</div>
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
      <h2>Get in Touch</h2>
    </div>
    <div class="card-body">
      <div class="email-info">
        <div>{{ email.intro | markdownify }}</div>
        {% assign group_email = site.data.contact.contact_details.first.group_email %}
        {% if group_email and group_email != empty and group_email != email.address %}
        <div class="email-address">
          <span class="info-label">Research group</span>
          <a href="mailto:{{ group_email | escape }}"><strong>{{ group_email | escape }}</strong></a>
        </div>
        {% endif %}
        <div class="email-address">
          <span class="info-label">Secretariat</span>
          <a href="mailto:{{ email.address | escape }}"><strong>{{ email.address | escape }}</strong></a>
        </div>
      </div>
      <div class="contact-description">
        <div>{{ email.outro | markdownify }}</div>
      </div>
    </div>
  </div>
  {% endfor %}
</div>
