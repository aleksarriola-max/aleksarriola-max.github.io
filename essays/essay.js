/* Shared by the Sunday essays: fills the sliders, prints the date once published, lists the other essays, counts the visit. */
(function () {
  [].forEach.call(document.querySelectorAll('input[type=range]'), function (r) {
    var f = function () { r.style.setProperty('--p', (r.value - r.min) / (r.max - r.min) * 100 + '%'); }; r.addEventListener('input', f); f();
  });
  var me = location.pathname.split('/').filter(Boolean)[1], all = window.BIG_ESSAYS || [], when = document.getElementById('when'), more = document.getElementById('more');
  all.forEach(function (e) { if (e.slug === me && when) when.textContent = e.date + '. ' + when.textContent; });
  var rest = all.filter(function (e) { return e.slug !== me; }).slice(0, 4);
  if (more) more.innerHTML = '<h2>More essays</h2><ul>' + rest.map(function (e) { return '<li><a href="/essays/' + e.slug + '/">' + e.title + '</a></li>'; }).join('') + '<li><a href="/#writing">All of them</a></li></ul>';
  if (/github\.io$/.test(location.hostname)) { var s = document.createElement('script'); s.async = true; s.src = 'https://gc.zgo.at/count.js'; s.dataset.goatcounter = 'https://aleksarriola.goatcounter.com/count'; document.head.appendChild(s); }
})();
