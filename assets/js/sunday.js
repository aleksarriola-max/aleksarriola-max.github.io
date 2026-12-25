/* The Sunday essay on the Writing page: <sunday-essay></sunday-essay>. The list comes from big-essays.js (written by publish_essay.py). */
(function () {
  'use strict';
  var css = 'sunday-essay{display:block;margin:0 0 clamp(40px,5vw,64px)}sunday-essay *{box-sizing:border-box}' +
    '.sn-a{position:relative;display:block;color:#eef4e7!important;text-decoration:none!important;background:#070a09;overflow:hidden;aspect-ratio:2.17}.sn-a img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:transform .7s cubic-bezier(.16,1,.3,1)}.sn-a:hover img{transform:scale(1.025)}.sn-a::after{content:"";position:absolute;inset:0;background:linear-gradient(to top,rgba(7,10,9,.9) 0,rgba(7,10,9,.35) 45%,transparent 70%)}.sn-a:focus-visible{outline:3px solid #e9b45c;outline-offset:4px}' +
    '.sn-t{position:absolute;inset:auto 0 0;z-index:1;padding:clamp(18px,3vw,36px);max-width:760px}.sn-t b{display:block;font:400 clamp(42px,6.4vw,88px)/.95 var(--font-heading)}.sn-t span{display:block;margin-top:10px;font-size:17px;line-height:1.45}.sn-t u{display:inline-block;margin-top:12px;font-size:16px;text-underline-offset:4px}' +
    '.sn-l{list-style:none;margin:0;padding:0}.sn-l a{display:grid;grid-template-columns:112px 1fr;gap:18px;align-items:center;padding:14px 0;border-bottom:1px solid var(--color-divider);color:inherit;text-decoration:none}.sn-l a:hover b{text-decoration:underline;text-underline-offset:4px}.sn-l img{width:112px;aspect-ratio:1.6;object-fit:cover}.sn-l b{display:block;font:400 24px/1.1 var(--font-heading)}.sn-l span{font-size:15px;opacity:.8}' +
    '@media(max-width:700px){.sn-a{aspect-ratio:auto;min-height:430px}.sn-a img{height:64%}.sn-a::after{background:linear-gradient(to top,#070a09 38%,transparent 66%)}}@media(prefers-reduced-motion:reduce){.sn-a img{transition:none}}';
  var ES = { 'The cheaper fund': ['Mover $50,000 a un fondo que cobra ocho veces menos puede tardar casi cinco años en valer la pena. O 22 días. Imprime los dos recibos.'], 'One day late': ['Una familia puede planear todo bien y aun así perder la renta por un permiso de manejo. Empuja las puertas y encuentra el día en que pasa.'], 'Two emails': ['Después de un desastre, dos personas buscan a la misma mujer. Una la quiere. La otra es la razón por la que se fue. ¿Qué correo contestas?'], 'The average got better': ['Seguí sumando clínicas a un modelo compartido. El número principal mejoró casi cuatro veces. Un grupo pequeño lo pagó.'], 'Right answer, wrong plan': ['Ocho pacientes te dicen qué harán en casa. Decide quién entendió. Mi primera versión lo hizo muy mal.'] };
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); }
  function E() { return Reflect.construct(HTMLElement, [], E); }
  E.prototype = Object.create(HTMLElement.prototype); E.prototype.constructor = E; Object.setPrototypeOf(E, HTMLElement);
  E.prototype.draw = function () {
    var all = window.BIG_ESSAYS || [], es = document.documentElement.lang === 'es', e = all[0]; if (!e) { this.innerHTML = ''; return; }
    var sum = function (x) { return esc(es && ES[x.title] ? ES[x.title][0] : x.summary); };
    this.innerHTML = '<a class="sn-a" href="/essays/' + e.slug + '/"><img src="/essays/' + e.slug + '/cover.webp" alt=""><div class="sn-t"><b>' + esc(e.title) + '</b><span>' + sum(e) + '</span><u>' + (es ? 'Léelo y muévelo (en inglés)' : 'Read it and move it') + '</u></div></a>' +
      (all.length > 1 ? '<ul class="sn-l">' + all.slice(1).map(function (x) { return '<li><a href="/essays/' + x.slug + '/"><img src="/essays/' + x.slug + '/cover.webp" alt="" loading="lazy"><div><b>' + esc(x.title) + '</b><span>' + sum(x) + '</span></div></a></li>'; }).join('') + '</ul>' : '');
  };
  E.prototype.connectedCallback = function () {
    if (!document.getElementById('sn-css')) { var s = document.createElement('style'); s.id = 'sn-css'; s.textContent = css; document.head.appendChild(s); }
    var me = this; me.draw(); me.mo = new MutationObserver(function () { me.draw(); }); me.mo.observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
  };
  E.prototype.disconnectedCallback = function () { if (this.mo) this.mo.disconnect(); };
  if (!customElements.get('sunday-essay')) customElements.define('sunday-essay', E);
})();
