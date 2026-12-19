---
layout: page
permalink: "/teaching/"
title: "Teaching"
show_title: false
has_content_h1: true
mathjax: true
description: "An overview of our courses, seminars, and lectures, organized by semester."
---

{% assign current_year = site.time | date: "%Y" | plus: 0 %}
{% assign current_month = site.time | date: "%m" | plus: 0 %}

{% assign current_semester = "Winter" %}
{% if current_month < 4 %}
  {% assign current_year = current_year | minus: 1 %}
{% elsif current_month < 10 %}
  {% assign current_semester = "Summer" %}
{% endif %}

{% assign more_info = "More Info" %}
{% if page.lang == 'de' %}
  {% assign more_info = "Weitere Informationen" %}
{% endif %}
<h1 class="visually-hidden">{{ page.title | escape }}</h1>

<div class="teaching-by-semester-container">
  {% if page.lang == 'de' %}
    <p>Aktuelle Lehrveranstaltungen und Hinweise zur Anmeldung finden Sie im <a href="https://www.uni-heidelberg.de/de/studium/vorlesungsverzeichnisse">Vorlesungsverzeichnis der Universität Heidelberg</a>. Das Archiv zeigt ausgewählte Veranstaltungen nach Semester.</p>
  {% else %}
    <p>For current courses and registration, see <a href="https://www.uni-heidelberg.de/en/study/course-catalogues">Heidelberg University’s course catalogue</a>. The archive below lists selected courses by semester.</p>
  {% endif %}
    {% assign sorted_years = site.data.teaching.courses | semester_archive %}
    {% assign previous_university = "" %}

    {% for year_data in sorted_years %}
      {% if year_data.university and year_data.university != previous_university %}
        {% if previous_university != "" %}
          <div class="university-separator my-5">
            <hr class="my-4">
            <h3 class="text-center text-muted mb-4">
              <i class="fas fa-university me-2"></i>{{ year_data.university | escape }}
            </h3>
            <hr class="my-4">
          </div>
        {% endif %}
        {% assign previous_university = year_data.university %}
      {% endif %}


      {% for semester in year_data.semesters %}
        {% assign semester_title = year_data.year | semester_title: semester.semester %}
        {% if page.lang == 'de' %}
          {% assign semester_title = semester_title | replace: 'Winter Semester', 'Wintersemester' | replace: 'Summer Semester', 'Sommersemester' %}
        {% endif %}
        {% assign semester_slug = year_data.year | semester_slug: semester.semester %}

        {% assign highlight_class = "" %}
        {% assign semester_year = year_data.year | plus: 0 %}
        {% if semester.semester == current_semester and semester_year == current_year %}
          {% assign highlight_class = "highlight-current" %}
        {% endif %}
        <div class="semester-section {{ highlight_class | strip }}">
          <h2 class="semester-title">{{ semester_title | escape }}</h2>
          {% for course in semester.courses %}
            <div class="course-card position-relative">
              <h3 class="course-title">
                {% assign course_slug = course | course_slug %}
                {% assign course_url = '/teaching/' | append: year_data.year | append: '/' | append: semester_slug | append: '/' | append: course_slug | append: '/' %}
                {% if page.lang == 'de' %}{% assign course_url = site.data.german_routes[course_url] %}{% endif %}
                <a href="{{ course_url | relative_url }}" class="text-decoration-none text-dark stretched-link">{{ course.title | escape }}</a>
              </h3>
              {% if course.instructor %}
                <p class="course-instructor"><i class="fas fa-user-tie"></i> {{ course.instructor | escape }}</p>
              {% endif %}
              <div class="course-body">
                {% if course.description and course.description != "" %}
                  <div>{{ course.description | strip_html | markdownify }}</div>
                {% endif %}

                {% if course.links or course.pdfs %}
                <div class="course-resources mt-2 position-relative" style="z-index: 2;">
                  {% for link in course.links %}
                    {% assign safe_link_url = link.url | sanitize_url %}
                    {% if link.url and link.url != empty and safe_link_url != "#" %}
                    <a href="{{ safe_link_url | escape }}" class="btn btn-sm btn-outline-primary me-1 mb-1" target="_blank" rel="noopener">
                      <i class="fas fa-external-link-alt"></i> {{ link.label | default: more_info | escape }}
                    </a>
                    {% else %}
                    <span class="btn btn-sm btn-outline-primary me-1 mb-1" aria-disabled="true">
                      <i class="fas fa-external-link-alt"></i> {{ link.label | default: more_info | escape }}
                    </span>
                    {% endif %}
                  {% endfor %}
                  {% for pdf in course.pdfs %}
                    {% if pdf.file and pdf.file != empty %}
                    <a href="{{ pdf.file | relative_url | escape }}" class="btn btn-sm btn-outline-danger me-1 mb-1" target="_blank" rel="noopener">
                      <i class="fas fa-file-pdf"></i> {{ pdf.label | default: "PDF" | escape }}
                    </a>
                    {% else %}
                    <span class="btn btn-sm btn-outline-danger me-1 mb-1" aria-disabled="true">
                      <i class="fas fa-file-pdf"></i> {{ pdf.label | default: "PDF" | escape }}
                    </span>
                    {% endif %}
                  {% endfor %}
                </div>
                {% endif %}
              </div>
            </div>
          {% endfor %}
        </div>
      {% endfor %}
    {% endfor %}
</div>
