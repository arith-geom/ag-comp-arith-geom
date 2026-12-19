(() => {
  const form = document.querySelector('.publication-search');
  const input = document.querySelector('#publication-search-input');
  const grid = document.querySelector('#publication-grid');
  const count = document.querySelector('#publication-result-count');
  const clear = document.querySelector('.publication-search-clear');
  const empty = document.querySelector('.publication-search-empty');

  if (!form || !input || !grid || !count || !clear || !empty) return;

  const cards = Array.from(grid.querySelectorAll(':scope > .publication-card'));
  const german = document.documentElement.lang.startsWith('de');
  const normalize = (value) => value
    .toLowerCase().replaceAll('ß', 'ss')
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/\s+/g, ' ')
    .trim();
  const searchable = new Map(cards.map((card) => {
    const { doi, isbn, mr } = card.dataset;
    const text = card.textContent || '';
    const spelling = text.toLowerCase().replaceAll('ä', 'ae').replaceAll('ö', 'oe').replaceAll('ü', 'ue');
    return [card, normalize([text, spelling, doi, isbn, mr].join(' '))];
  }));

  const updateUrl = (query) => {
    const url = new URL(window.location.href);
    if (query) url.searchParams.set('q', query);
    else url.searchParams.delete('q');
    window.history.replaceState({}, '', `${url.pathname}${url.search}${url.hash}`);
  };

  const filter = () => {
    const query = input.value.trim();
    const terms = normalize(query).replace(/^(?:https?:\/\/(?:dx\.)?doi\.org\/|doi:\s*)/, '').split(' ').filter(Boolean);
    let visible = 0;

    cards.forEach((card) => {
      const matches = terms.every((term) => searchable.get(card).includes(term));
      card.hidden = !matches;
      if (matches) visible += 1;
    });

    if (german) {
      count.textContent = query
        ? `${visible} von ${cards.length} Publikationen`
        : `${visible} ${visible === 1 ? 'Publikation' : 'Publikationen'}`;
    } else {
      count.textContent = query
        ? `${visible} of ${cards.length} publications`
        : `${visible} ${visible === 1 ? 'publication' : 'publications'}`;
    }
    clear.hidden = !query;
    empty.hidden = visible !== 0;
    updateUrl(query);
  };

  form.addEventListener('submit', (event) => event.preventDefault());
  input.addEventListener('input', filter);
  input.addEventListener('search', filter);
  clear.addEventListener('click', () => {
    input.value = '';
    filter();
    input.focus();
  });

  const initialQuery = new URL(window.location.href).searchParams.get('q');
  if (initialQuery) {
    input.value = initialQuery;
    filter();
  }
})();
