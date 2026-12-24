/* Generated from portfolio/projects/*.json by .github/portfolio/build.py. Edit those files instead. */
window.PROJECTS_ES = {};
(function (list) {
  var P = window.PORTFOLIO; if (!P || !P.coding) return;
  var have = {}; P.coding.forEach(function (c) { have[c.slug] = 1; });
  P.coding.unshift.apply(P.coding, list.filter(function (c) { return !have[c.slug]; }));
  P.liveApps = P.coding.filter(function (c) { return (c.cats || []).indexOf("Live Apps") >= 0; }).length;
})([]);
