document.addEventListener('DOMContentLoaded', () => {
  const navToggle = document.querySelector('.nav-toggle');
  const sidebarNav = document.querySelector('.sidebar-nav');
  const sidebarClose = document.querySelector('.sidebar-close');
  const searchButton = sidebarNav?.querySelector('[data-site-search-open]');

  if (!navToggle || !sidebarNav || !sidebarClose || !searchButton) {
    return;
  }

  const openLabel = navToggle.getAttribute('aria-label');
  const closeLabel = sidebarClose.getAttribute('aria-label');

  function openSidebar() {
    sidebarNav.classList.add('is-open');
    sidebarNav.setAttribute('aria-hidden', 'false');
    navToggle.setAttribute('aria-expanded', 'true');
    navToggle.setAttribute('aria-label', closeLabel);
    sidebarNav.showModal();
  }

  function closeSidebar() {
    if (!sidebarNav.open) return;
    sidebarNav.close();
    sidebarNav.classList.remove('is-open');
    sidebarNav.setAttribute('aria-hidden', 'true');
    navToggle.setAttribute('aria-expanded', 'false');
    navToggle.setAttribute('aria-label', openLabel);
    const opener = navToggle.getClientRects().length ? navToggle : document.querySelector('.main-nav-desktop a');
    opener?.focus({ preventScroll: true });
  }

  navToggle.addEventListener('click', openSidebar);
  sidebarClose.addEventListener('click', closeSidebar);
  sidebarNav.addEventListener('close-navigation', closeSidebar);
  sidebarNav.addEventListener('cancel', (event) => {
    event.preventDefault();
    closeSidebar();
  });
  sidebarNav.addEventListener('click', (event) => {
    if (event.target === sidebarNav && event.clientX < sidebarNav.getBoundingClientRect().left) closeSidebar();
  });
  sidebarNav.addEventListener('keydown', (event) => {
    if (event.key !== 'Tab') return;
    // The close and search buttons bookend the navigation links.
    if (event.shiftKey && event.target === sidebarClose) {
      event.preventDefault();
      searchButton.focus();
    } else if (!event.shiftKey && event.target === searchButton) {
      event.preventDefault();
      sidebarClose.focus();
    }
  });
  window.matchMedia('(min-width: 1200px)').addEventListener('change', closeSidebar);
});
