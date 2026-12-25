/* On a project's own page, its safe-deposit box opens at the top and the object inside keeps moving. */
(function () {
  'use strict';
  var slug = location.pathname.split('/').filter(Boolean).pop(), head = document.querySelector('main header');
  var HAVE = 'lifeline pitmind vuelta faro llegue night-desk performance-passport perfume-passport token-station mercado-bruma tallyhound opsflow true-cost-switcher bookswap orcen-valuation-kit rebound by-ear storyforge missionmind orcen-tax outsette matchmind adaptive-funding-engine deepbook-market-os'.split(' ');
  if (!head || HAVE.indexOf(slug) < 0) return;
  var D = '/assets/images/vault/' + slug, still = matchMedia('(prefers-reduced-motion: reduce)').matches, el = document.createElement('div');
  el.className = 'box'; el.setAttribute('aria-hidden', 'true'); el.style.backgroundImage = 'url(' + D + '.webp)'; head.prepend(el);
  function pic(u, f) { var i = new Image(); i.onload = f; i.src = u; }
  function at(k, cols, rows) { el.style.backgroundPosition = (k % cols) / (cols - 1) * 100 + '% ' + Math.floor(k / cols) / (rows - 1) * 100 + '%'; }
  pic(D + '-open.webp', function () {
    el.style.backgroundImage = 'url(' + D + '-open.webp)'; el.style.backgroundSize = '400% 400%'; if (still) return at(15, 4, 4); at(0, 4, 4);
    var t0 = performance.now() + 450;
    requestAnimationFrame(function f(t) { var k = Math.max(0, Math.min(15, Math.round((t - t0) / 46))); at(k, 4, 4); if (k < 15) return requestAnimationFrame(f); live(); });
  });
  function live() {
    pic(D + '-loop.webp', function () {
      el.style.backgroundImage = 'url(' + D + '-loop.webp)'; el.style.backgroundSize = '600% 400%'; at(0, 6, 4); var on = true, c = 0, last = performance.now(), run = false;
      function f(t) { if (!on) { run = false; return; } c = (c + Math.min(300, t - last) / 90) % 24; last = t; at(Math.floor(c), 6, 4); requestAnimationFrame(f); }
      function go() { if (!run) { run = true; last = performance.now(); requestAnimationFrame(f); } }
      new IntersectionObserver(function (e) { on = e[0].isIntersecting; if (on) go(); }).observe(el); go();
    });
  }
})();
