/* Shared header/footer behaviour for boramedianetwork.com. */
(function () {
  var header = document.getElementById('bm-header');
  if (!header) return;
  var burger = header.querySelector('.bm-hamburger');
  var mega = header.querySelector('.bm-has-mega');
  var megaToggle = header.querySelector('.bm-dd-toggle');

  function setMenu(open) {
    header.classList.toggle('bm-menu-open', open);
    if (burger) {
      burger.setAttribute('aria-expanded', String(open));
      burger.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    }
  }

  // Capture phase: older page scripts may still bind their own handlers to #hamburger.
  // Handling the click here first keeps the shared menu behaviour consistent on every page.
  window.addEventListener('click', function (e) {
    var t = e.target;
    if (burger && burger.contains(t)) {
      e.stopPropagation();
      setMenu(!header.classList.contains('bm-menu-open'));
      return;
    }
  }, true);

  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    setMenu(false);
    if (document.activeElement && header.contains(document.activeElement)) document.activeElement.blur();
  });

  window.addEventListener('resize', function () { if (window.innerWidth > 900) setMenu(false); });

  // Highlight the current section in the nav.
  var path = location.pathname.replace(/\.html$/, '').replace(/\/$/, '') || '/';
  header.querySelectorAll('.bm-nav > ul > li > a').forEach(function (a) {
    var href = a.getAttribute('href').replace(/^https?:\/\/[^/]+/, '').replace(/\/$/, '') || '/';
    if (href === path || (href !== '/' && path.indexOf(href + '/') === 0)) a.setAttribute('aria-current', 'page');
  });
  if (megaToggle && /^\/services(\/|$)/.test(path)) megaToggle.setAttribute('aria-current', 'page');

  // Footer year.
  document.querySelectorAll('#bm-footer .current-year').forEach(function (el) {
    el.textContent = new Date().getFullYear();
  });
})();
