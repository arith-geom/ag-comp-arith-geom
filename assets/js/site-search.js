(() => {
  const dialog = document.querySelector('#site-search-dialog');
  const input = document.querySelector('#site-search-input');
  const results = document.querySelector('#site-search-results');
  const status = document.querySelector('#site-search-status');
  const close = document.querySelector('.site-search-close');
  const openers = Array.from(document.querySelectorAll('[data-site-search-open]'));
  if (!dialog || !input || !results || !status || !close || !openers.length) return;

  let indexPromise;
  let queryVersion = 0;
  let lastOpener;
  const german = document.documentElement.lang.startsWith('de');
  const germanTypes = {
    Page: 'Seite', Member: 'Mitglied', Publication: 'Publikation',
    Teaching: 'Lehre', Research: 'Forschung', Links: 'Links',
  };
  const typeIcons = {
    Page: 'fa-compass',
    Member: 'fa-user',
    Publication: 'fa-book-open',
    Teaching: 'fa-chalkboard-teacher',
    Research: 'fa-flask',
    Links: 'fa-link',
  };
  const normalize = (value) => String(value || '')
    .toLowerCase().replaceAll('ß', 'ss')
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/\s+/g, ' ')
    .trim();
  const variants = (value) => {
    const germanSpelling = value.toLowerCase().replaceAll('ä', 'ae').replaceAll('ö', 'oe').replaceAll('ü', 'ue');
    return normalize(`${value} ${germanSpelling}`);
  };
  const identifier = (value) => normalize(value)
    .replace(/^(?:https?:\/\/(?:dx\.)?(?:doi|orcid)\.org\/|(?:doi|orcid):\s*)/, '')
    .replace(/\/$/, '');

  const prepare = (entry) => {
    const local = german ? { ...entry, ...entry.de } : entry;
    const titles = [entry.title, entry.de?.title].filter(Boolean);
    const names = variants([...titles, entry.aliases].join(' '));
    const ids = (entry.identifiers || []).map(identifier);
    return {
      ...local, names, ids, titles: titles.map(normalize),
      searchable: [names, ...ids, variants([entry.type, germanTypes[entry.type], entry.text, entry.de?.text].join(' '))].join(' '),
    };
  };

  // Preserve the original order within a tier, including semester order.
  const rank = (entry, query, terms) => {
    if (entry.ids.includes(query) || entry.titles.includes(query)) return 0;
    if (entry.titles.some((title) => title.startsWith(query))) return 1;
    if (entry.names.includes(query)) return 2;
    if (terms.every((term) => entry.names.includes(term))) return 3;
    return 4;
  };

  const indexUrl = window.prefixBase ? window.prefixBase('/search-index.json') : '/search-index.json';
  const fetchIndex = async () => {
    const response = await fetch(indexUrl, { credentials: 'same-origin' });
    if (!response.ok) throw new Error(`Search index returned ${response.status}`);
    const entries = await response.json();
    return entries.map(prepare);
  };

  const loadIndex = () => {
    // Share the request started on open, but let the next query retry a failure.
    indexPromise ??= fetchIndex().catch((error) => {
      indexPromise = undefined;
      throw error;
    });
    return indexPromise;
  };

  const resultLink = (entry) => {
    const item = document.createElement('li');
    const link = document.createElement('a');
    const icon = document.createElement('span');
    const content = document.createElement('span');
    const headingRow = document.createElement('span');
    const heading = document.createElement('span');
    const type = document.createElement('span');
    const excerpt = document.createElement('span');

    item.className = 'site-search-result';
    link.href = window.prefixBase ? window.prefixBase(entry.url) : entry.url;
    icon.className = 'site-search-result-icon';
    icon.setAttribute('aria-hidden', 'true');
    const iconGlyph = document.createElement('i');
    iconGlyph.className = `fas ${typeIcons[entry.type] || 'fa-file'}`;
    icon.append(iconGlyph);
    content.className = 'site-search-result-content';
    headingRow.className = 'site-search-result-heading';
    heading.className = 'site-search-result-title';
    heading.textContent = entry.title;
    type.className = 'site-search-result-type';
    type.textContent = german ? germanTypes[entry.type] || entry.type : entry.type;
    excerpt.className = 'site-search-result-excerpt';
    excerpt.textContent = entry.text.length > 150 ? `${entry.text.slice(0, 147)}…` : entry.text;
    headingRow.append(heading, type);
    content.append(headingRow);
    if (entry.text) content.append(excerpt);
    link.append(icon, content);
    item.append(link);
    return item;
  };

  const renderEmptyState = () => {
    const item = document.createElement('li');
    item.className = 'site-search-empty';
    item.innerHTML = german
      ? '<i class="fas fa-search" aria-hidden="true"></i><strong>Keine Treffer</strong><span>Versuchen Sie es mit weniger Wörtern, einem Nachnamen oder einem Teil des Titels.</span>'
      : '<i class="fas fa-search" aria-hidden="true"></i><strong>No matching pages</strong><span>Try fewer words, a surname, or part of a course or publication title.</span>';
    results.append(item);
  };

  const appendPage = (matches, offset = 0) => {
    const batch = matches.slice(offset, offset + 12).map(resultLink);
    results.append(...batch);
    const shown = offset + batch.length;
    const total = matches.length;
    const count = german ? `${total} Treffer` : `${total} ${total === 1 ? 'result' : 'results'}`;
    status.textContent = count;
    if (shown < total) {
      status.textContent = german ? `${shown} von ${total} Treffern` : `${shown} of ${count}`;
      const item = document.createElement('li');
      const more = document.createElement('button');
      more.type = 'button';
      more.className = 'btn-custom btn-custom-outline';
      more.textContent = german ? 'Weitere Treffer anzeigen' : 'Show more results';
      more.addEventListener('click', () => {
        item.remove();
        appendPage(matches, shown);
      });
      item.append(more);
      results.append(item);
    }
    if (offset) batch[0].querySelector('a').focus();
  };

  const search = async () => {
    const version = ++queryVersion;
    const query = identifier(input.value);
    results.replaceChildren();
    if (!query) {
      status.textContent = german ? 'Geben Sie einen Suchbegriff ein.' : 'Start typing to search the site.';
      return;
    }

    const terms = query.split(' ');
    status.textContent = german ? 'Suche läuft…' : 'Searching…';
    try {
      const entries = await loadIndex();
      if (version !== queryVersion) return;
      const matches = entries
        .filter((entry) => terms.every((term) => entry.searchable.includes(term)))
        .map((entry) => ({ entry, score: rank(entry, query, terms) }))
        .sort((a, b) => a.score - b.score)
        .map(({ entry }) => entry);
      if (matches.length) appendPage(matches);
      else {
        renderEmptyState();
        status.textContent = german ? 'Keine Treffer gefunden.' : 'No results found.';
      }
    } catch (_error) {
      if (version !== queryVersion) return;
      status.textContent = german ? 'Suche derzeit nicht verfügbar. Bitte versuchen Sie es erneut.' : 'Search is temporarily unavailable. Please try again.';
    }
  };

  const openSearch = (opener) => {
    if (dialog.open) {
      input.focus();
      return;
    }
    const sidebar = document.querySelector('.sidebar-nav.is-open');
    sidebar?.dispatchEvent(new Event('close-navigation'));
    lastOpener = sidebar ? document.querySelector('.nav-toggle') : opener;
    if (typeof dialog.showModal === 'function') dialog.showModal();
    else dialog.setAttribute('open', '');
    input.focus();
    if (input.value) search();
    else loadIndex().catch(() => {});
  };

  openers.forEach((opener) => opener.addEventListener('click', () => openSearch(opener)));
  close.addEventListener('click', () => dialog.close());
  input.addEventListener('input', search);
  dialog.addEventListener('keydown', (event) => {
    if (event.key !== 'ArrowDown' && event.key !== 'ArrowUp') return;
    if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey || event.isComposing) return;
    const targets = [input, ...results.querySelectorAll('a, button')];
    const current = targets.indexOf(event.target);
    if (current < 0) return;
    const next = targets[current + (event.key === 'ArrowDown' ? 1 : -1)];
    if (next) {
      event.preventDefault();
      next.focus();
    }
  });
  dialog.addEventListener('click', (event) => {
    if (event.target === dialog) dialog.close();
  });
  dialog.addEventListener('close', () => lastOpener?.focus());
  document.addEventListener('keydown', (event) => {
    const target = event.target;
    const isTyping = target instanceof HTMLInputElement || target instanceof HTMLTextAreaElement || target?.isContentEditable;
    if (event.key === 'Escape' && dialog.open) {
      event.preventDefault();
      dialog.close();
      return;
    }
    if ((event.key === '/' && !isTyping) || (event.key.toLocaleLowerCase() === 'k' && (event.ctrlKey || event.metaKey))) {
      event.preventDefault();
      openSearch(document.activeElement);
    }
  });
})();
