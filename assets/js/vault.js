/* The Vault: a wall of safe-deposit boxes on the home page. Each box opens to a small object from one project.
   Objects were modelled and rendered in Blender (blender/vault.py). 
   <slug>.webp is the closed door, <slug>-open.webp is 4 by 4 frames of it opening, <slug>-loop.webp is 6 by 4 frames of the object moving. */
(function () {
  'use strict';
  var DIR = 'assets/images/vault/', N = 16, still = matchMedia('(prefers-reduced-motion: reduce)');
  // slug, label, one line in English, one line in Spanish, live link
  var B = [
    ['lifeline', 'Lifeline', 'Ranks collapsed buildings after an earthquake and plans the rescue routes. First of 40 teams.', 'Ordena los edificios caídos tras un terremoto y planea las rutas de rescate. Primer lugar entre 40 equipos.'],
    ['pitmind', 'PitMind', 'Stop now or stay out? Formula 1 strategy from real 2025 telemetry.', '¿Parar ya o seguir? Estrategia de Fórmula 1 con telemetría real de 2025.', 'https://pitmind-bvihgej8qmkzrergphk4xb.streamlit.app/'],
    ['vuelta', 'Vuelta', 'A wool nurse checks that you understood your care before you go home.', 'Una enfermera de lana comprueba que entendiste tus cuidados antes de irte a casa.', 'https://rare-lion-544.convex.site'],
    ['faro', 'FARO', 'After a disaster, one email looks for your family. It asks them before it tells you.', 'Después de un desastre, un correo busca a tu familia. Les pregunta a ellos antes de avisarte.', 'https://faro-six-drab.vercel.app'],
    ['llegue', 'LLEGUÉ', 'A family’s first 90 days in Massachusetts. One late errand knocks over the next.', 'Los primeros 90 días de una familia en Massachusetts. Un trámite tarde tumba al siguiente.', 'https://llegue-ten.vercel.app'],
    ['night-desk', 'Night Desk', 'Reads company filings while you sleep and leaves a brief with sources on your desk.', 'Lee los reportes de las empresas mientras duermes y te deja un informe con fuentes.', 'https://aleksarriola-max.github.io/night-desk/'],
    ['performance-passport', 'Performance Passport', 'A passport page for every football player in every match: score, replay and verdict.', 'Una página de pasaporte por jugador y partido de fútbol: nota, repetición y veredicto.', 'https://aleksarriola-max.github.io/performance-passport/'],
    ['perfume-passport', 'Perfume Passport', 'Every perfume gets a passport: its notes, its maker and what else smells like it.', 'Cada perfume tiene su pasaporte: sus notas, quién lo hizo y a qué otros se parece.', 'https://perfume-passport.pages.dev'],
    ['token-station', 'Token Station', 'Follow one dollar into a tokenized Treasury fund and see who really holds it.', 'Sigue un dólar hasta un fondo del Tesoro tokenizado y mira quién lo tiene de verdad.', 'https://token-station.aleksarriola.workers.dev'],
    ['mercado-bruma', 'Mercado', 'A trading game on a foggy coast, where everything you buy or sell moves the price.', 'Un juego de comercio en una costa con bruma, donde cada compra y venta mueve el precio.', 'https://aleksarriola-max.github.io/mercado-bruma/'],
    ['tallyhound', 'Tallyhound', 'Sniffs out invoices paid twice, then a second agent tries to prove it wrong.', 'Olfatea facturas pagadas dos veces, y otro agente intenta demostrar que se equivoca.', 'https://tallyhound-kfzkutbxmxdsrynlmppoll.streamlit.app/'],
    ['opsflow', 'OpsFlow', 'The AI asks to pay. Code decides if the gate opens.', 'La IA pide pagar. El código decide si se abre la barrera.', 'https://opsflow-hso3.onrender.com/'],
    ['true-cost-switcher', 'True-Cost Switcher', 'What it really costs to swap one investment for another, line by line.', 'Lo que de verdad cuesta cambiar una inversión por otra, línea por línea.', 'https://true-cost-switcher.aleksarriola.workers.dev'],
    ['bookswap', 'BookSwap', 'Swap or sell books with neighbors, and hand them over with a QR code.', 'Cambia o vende libros con tus vecinos y entrégalos con un código QR.', 'https://bookswap-beige.vercel.app'],
    ['orcen-valuation-kit', 'Orcen Kit', 'One settings file in, a full company valuation out: Excel, report and slides.', 'Entra un archivo de ajustes y sale la valuación completa: Excel, informe y presentación.'],
    ['rebound', 'Rebound', 'A skincare bottle that says “not yet” until your skin is ready. In progress for L’Oréal Brandstorm 2027.', 'Un frasco que dice “todavía no” hasta que tu piel esté lista. En construcción para L’Oréal Brandstorm 2027.', 'https://rebound-8xg.pages.dev'],
    ['by-ear', 'By Ear', 'Camera glasses that guide a blind person’s finger to the right button, out loud.', 'Lentes con cámara que guían en voz alta el dedo de una persona ciega hasta el botón correcto.', 'https://aleksarriola-max.github.io/by-ear/'],
    ['storyforge', 'StoryForge', 'Signed proof of what you wrote and what the AI wrote.', 'Una prueba firmada de qué escribiste tú y qué escribió la IA.', 'https://storyforge-client-smoky.vercel.app/'],
    ['missionmind', 'MissionMind', 'Mission control that explains every choice an autonomous spacecraft makes.', 'Un centro de control que explica cada decisión de una nave autónoma.', 'https://aleksarriola-max.github.io/missionmind/'],
    ['orcen-tax', 'Orcen Tax', 'One month of figures in, a tax report for Guatemala or the US out.', 'Entra un mes de cifras y sale el informe fiscal, para Guatemala o Estados Unidos.', 'https://aleksarriola-max.github.io/orcen-tax/'],
    ['outsette', 'Outsette', 'Every day at four, a student gets a brief with news, internships and events.', 'Todos los días a las cuatro, el estudiante recibe un resumen con noticias, prácticas y eventos.', 'https://www.outsette.com/'],
    ['matchmind', 'MatchMind', 'Explains football decisions, then checks its own words and labels them Verified or Unverified.', 'Explica decisiones de fútbol, revisa sus propias palabras y las marca como verificadas o no.', 'https://mainpy-hpdupmoyakddvxo348e4yn.streamlit.app/'],
    ['adaptive-funding-engine', 'Adaptive Funding', 'A scholarship that pays more as you reach each milestone.', 'Una beca que paga más conforme llegas a cada meta.', 'https://adaptive-funding-deepsurge.vercel.app/'],
    ['deepbook-market-os', 'DeepBook', 'Spot, margin and prediction markets in one console, straight from the blockchain.', 'Mercados al contado, de margen y de predicción en una sola consola, directo de la blockchain.', 'https://aleksarriola-max.github.io/deepbook-market-os/']
  ];
  var T = {
    en: { h: 'Open a box.', p: 'Every box holds something from a project I built.', all: 'Open every box', shut: 'Close them all', tour: 'Watch the tour', live: 'Try it live', page: 'Read more', more: 'See every project' },
    es: { h: 'Abre una caja.', p: 'Cada caja guarda algo de un proyecto que construí.', all: 'Abrir todas', shut: 'Cerrar todas', tour: 'Ver el recorrido', live: 'Probarlo en vivo', page: 'Leer más', more: 'Ver todos los proyectos' }
  };
  var css = '#constellation-cue{display:none!important}' +
    'project-vault{display:block;margin:56px 0 0;position:relative;z-index:1;color:#eef4e7}' +
    '.vt-top{display:flex;flex-wrap:wrap;align-items:end;justify-content:space-between;gap:14px 28px;margin-bottom:22px}' +
    '.vt-top h2{font:400 clamp(38px,4.6vw,64px)/1 var(--font-heading,Georgia,serif);margin:0;letter-spacing:-.02em;color:#eef4e7}' +
    '.vt-top p{margin:8px 0 0;font-size:17px;color:#cfdad0}' +
    '.vt-btn{font:inherit;font-size:16px;min-height:44px;padding:10px 16px;background:none;color:#eef4e7;border:1px solid #92ac9b;cursor:pointer;text-decoration:none;display:inline-flex;align-items:center;transition:background .2s,color .2s}' +
    '.vt-btn:hover,.vt-btn.is-main{background:#92ac9b;color:#0e1211}.vt-btn.is-main:hover{background:#b7ccbf}' +
    '.vt-wall{display:grid;grid-template-columns:repeat(5,1fr);background:#141d19;box-shadow:0 0 0 1px #2f4238,0 40px 80px -30px #000}' +
    '.vt-box{all:unset;box-sizing:border-box;position:relative;display:block;aspect-ratio:480/566;cursor:pointer;background-size:cover;-webkit-tap-highlight-color:transparent}' +
    '.vt-box i,.vt-box b{position:absolute;inset:0;background-size:400% 400%;opacity:0}.vt-box b{background-size:600% 400%}.vt-box.is-ready i,.vt-box.is-alive b{opacity:1}' +
    '.vt-box video{position:absolute;left:25.6%;top:32.2%;width:55.4%;height:26.8%;object-fit:cover;background:#0e1211;opacity:0;pointer-events:none}.vt-box.is-ready video{opacity:1}' +
    '.vt-box span{position:absolute;left:4%;right:4%;bottom:0;height:18.5%;display:grid;place-items:center;text-align:center;font:400 clamp(11px,1.45vw,19px)/1.05 var(--font-heading,Georgia,serif);color:#cbd8ce;text-wrap:balance;transition:color .25s}' +
    '.vt-box:hover span,.vt-box.is-on span{color:#f0c566}' +
    '.vt-box:focus-visible{outline:3px solid #f0c566;outline-offset:-3px;z-index:1}' +
    '.is-near .vt-card{position:sticky;bottom:0}.vt-card{position:relative;z-index:2;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:14px 28px;padding:18px 22px;background:#1b2822;border-top:2px solid #d2a24a;min-height:96px}' +
    '.vt-card h3{font:400 28px/1.1 var(--font-heading,Georgia,serif);margin:0;color:#eef4e7}.vt-card p{margin:5px 0 0;font-size:17px;line-height:1.45;max-width:62ch;color:#dbe5dc}' +
    '.vt-go{display:flex;flex-wrap:wrap;gap:10px}.vt-end{margin:18px 0 0}.vt-end a{color:#cfdad0;text-underline-offset:.25em}' +
    '.vt-rest{grid-column:span var(--w,1);display:grid;place-items:center;text-align:center;padding:12px;color:#cbd8ce;font:400 clamp(18px,1.9vw,26px)/1.15 var(--font-heading,Georgia,serif);text-underline-offset:.2em}.vt-rest:hover{color:#f0c566}.vt-end,.is-full .vt-rest{display:none}.is-full .vt-end{display:block}@media(max-width:760px){.vt-rest,.is-full .vt-rest{grid-column:span var(--p,1);display:grid;font-size:17px}.vt-end,.is-full .vt-end{display:none}.is-full-phone .vt-rest{display:none}.is-full-phone .vt-end{display:block}.vt-wall{grid-template-columns:repeat(3,1fr)}.vt-box span{font-size:clamp(11px,3.3vw,17px)}.vt-card{padding:14px 16px;gap:12px}.vt-card h3{font-size:24px}.vt-card p{font-size:16px}}';
  // Projects nobody has modelled yet share one box: a small screen that plays the project's own video.
  var MADE = {}; B.forEach(function (b) { MADE[b[0]] = 1; });
  function first(t) { return (String(t || '').match(/^.*?[.!?](?=\s|$)/) || [t || ''])[0]; }
  function fresh() {
    var P = window.PORTFOLIO, es = window.PROJECTS_ES || {};
    ((P && P.coding) || []).filter(function (c) { return !MADE[c.slug]; }).reverse().forEach(function (c) {
      MADE[c.slug] = 1; var live = (c.links || []).filter(function (l) { return /live|deploy/i.test(l.label); })[0], e = es[c.t] || c.t;
      B.unshift([c.slug, c.title, first(c.t), first(e), live && live.href, c.video, c.poster]);
    });
  }
  function lang() { return document.documentElement.lang === 'es' ? 'es' : 'en'; }
  function Vault() { return Reflect.construct(HTMLElement, [], Vault); }
  Vault.prototype = Object.create(HTMLElement.prototype); Vault.prototype.constructor = Vault; Object.setPrototypeOf(Vault, HTMLElement);
  Vault.prototype.connectedCallback = function () {
    if (this.built) return; this.built = true;
    var me = this; this.setAttribute('data-i18n-skip', '');
    if (!document.getElementById('vault-css')) { var s = document.createElement('style'); s.id = 'vault-css'; s.textContent = css; document.head.appendChild(s); }
    this.innerHTML = '<div class="vt-top"><div><h2></h2><p></p></div><button class="vt-btn vt-all" type="button"></button></div><div class="vt-all-boxes"><div class="vt-wall"></div>' +
      '<div class="vt-card" aria-live="polite"><div><h3></h3><p></p></div><div class="vt-go"><a class="vt-btn is-main"></a><a class="vt-btn vt-live" target="_blank" rel="noopener"></a></div></div></div><p class="vt-end"><a href="#coding"></a></p>';
    this.on = -1; this.every = false; fresh();
    this.boxes = B.map(function (b, i) {
      var el = document.createElement('button'); el.type = 'button'; el.className = 'vt-box'; var pic = DIR + (b[5] ? 'new-project' : b[0]); el.style.backgroundImage = 'url(' + pic + '.webp)';
      el.innerHTML = (b[5] ? '<video muted loop playsinline preload="none" tabindex="-1"></video>' : '') + '<i></i><b></b><span></span>'; el.lastChild.textContent = b[1]; el.setAttribute('aria-expanded', 'false'); me.querySelector('.vt-wall').appendChild(el);
      var x = { el: el, art: el.querySelector('i'), toy: el.querySelector('b'), film: el.querySelector('video'), b: b, c: 0, f: 0, want: 0, src: pic + '-open.webp', loop: pic + '-loop.webp' };
      if (x.film) x.film.poster = b[6];
      el.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') { x.hover = true; me.settle(); } });
      el.addEventListener('pointerleave', function () { x.hover = false; me.settle(); });
      el.addEventListener('focus', function () { me.load(x); });
      el.addEventListener('click', function () { me.pick(i); });
      return x;
    });
    this.style.setProperty('--w', (5 - B.length % 5) % 5); this.style.setProperty('--p', (3 - B.length % 3) % 3);
    if (B.length % 5 === 0) this.classList.add('is-full'); if (B.length % 3 === 0) this.classList.add('is-full-phone');
    var rest = document.createElement('a'); rest.className = 'vt-rest'; rest.href = '#coding'; this.querySelector('.vt-wall').appendChild(rest);
    [].forEach.call(this.querySelectorAll('.vt-end a,.vt-rest'), function (a) { a.addEventListener('click', function (e) { var n = document.querySelector('aside nav button:nth-of-type(3)'); if (n) { e.preventDefault(); n.click(); } }); });
    this.querySelector('.vt-all').addEventListener('click', function () { me.every = !me.every; me.words(); me.boxes.forEach(function (x, i) { setTimeout(function () { me.settle(); }, i * 70); x.wave = i * 70 + performance.now(); }); me.settle();
      // On a computer, opening everything wakes everything. Phones skip it to save data.
      if (me.every && innerWidth > 760 && !(navigator.connection || {}).saveData) setTimeout(function () { me.boxes.forEach(function (x) { me.wake(x); }); }, 1500); });
    this.words(); this.pick(0, true);
    this.mo = new MutationObserver(function () { me.words(); }); this.mo.observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
    // When the wall comes into view, fetch the rest so every door is ready.
    this.io = new IntersectionObserver(function (e) { if (!e[0].isIntersecting) return; me.io.disconnect(); me.seen = true; me.settle(); setTimeout(function () { me.boxes.forEach(function (x) { me.load(x); }); }, 900); }, { rootMargin: '-120px' });
    this.io.observe(this.querySelector('.vt-wall'));
    // The info bar follows you only once the wall fills half the screen.
    this.near = new IntersectionObserver(function (e) { me.classList.toggle('is-near', e[0].isIntersecting); }, { rootMargin: '0px 0px -45% 0px' }); this.near.observe(this.querySelector('.vt-wall'));
    // Nothing moves while the wall is off screen.
    this.eye = new IntersectionObserver(function (e) { me.vis = e[0].isIntersecting; if (me.vis) me.run(); }); this.eye.observe(this.querySelector('.vt-wall'));
  };
  Vault.prototype.disconnectedCallback = function () { var me = this; setTimeout(function () { if (me.isConnected) return; if (me.mo) me.mo.disconnect(); if (me.io) me.io.disconnect(); if (me.near) me.near.disconnect(); if (me.eye) me.eye.disconnect(); cancelAnimationFrame(me.raf); me.raf = 0; me.built = false; }, 0); };
  Vault.prototype.load = function (x) {
    if (x.img) return; var me = this, im = x.img = new Image();
    im.onload = function () { x.ready = true; x.art.style.backgroundImage = 'url(' + x.src + ')'; x.el.classList.add('is-ready'); me.run(); };
    im.onerror = function () { x.img = null; }; im.src = x.src;
  };
  // The moving object is a second, larger picture. It is fetched only for boxes someone opens.
  Vault.prototype.wake = function (x) {
    if (x.big || still.matches) return; var me = this, im = x.big = new Image();
    im.onload = function () { x.toy.style.backgroundImage = 'url(' + x.loop + ')'; x.alive = true; me.run(); }; im.onerror = function () { x.big = null; }; im.src = x.loop;
  };
  Vault.prototype.pick = function (i, quiet) {
    var b = B[i]; this.on = i; if (!quiet) this.seen = true;
    this.boxes.forEach(function (x, k) { x.el.classList.toggle('is-on', k === i); x.el.setAttribute('aria-expanded', k === i ? 'true' : 'false'); });
    this.words(); this.settle();
  };
  Vault.prototype.words = function () {
    var L = lang(), t = T[L], b = B[this.on < 0 ? 0 : this.on], q = this.querySelector.bind(this);
    q('.vt-top h2').textContent = t.h; q('.vt-top p').textContent = t.p; q('.vt-all').textContent = this.every ? t.shut : t.all; q('.vt-end a').textContent = t.more; q('.vt-rest').textContent = t.more;
    q('.vt-card h3').textContent = b[1]; q('.vt-card p').textContent = b[L === 'es' ? 3 : 2];
    var a = q('.vt-go a'); a.href = 'projects/' + b[0] + '/'; a.textContent = b[0] === 'orcen-valuation-kit' ? t.page : t.tour;
    var l = q('.vt-live'); l.hidden = !b[4]; l.style.display = b[4] ? '' : 'none'; if (b[4]) l.href = b[4]; l.textContent = t.live;
  };
  Vault.prototype.settle = function () {
    var me = this, now = performance.now();
    this.boxes.forEach(function (x, i) { if (x.wave && now < x.wave) return; x.want = (me.seen && i === me.on) || x.hover || me.every ? N - 1 : 0; if (x.want) { me.load(x); if (x.hover || i === me.on) me.wake(x); } });
    this.run();
  };
  Vault.prototype.run = function () {
    if (this.raf) return; var me = this, last = performance.now();
    var tick = function (t) {
      var dt = Math.min(300, t - last), busy = false; last = t;
      me.boxes.forEach(function (x) {
        if (!x.ready) return;
        if (x.f !== x.want) {
          x.f = still.matches ? x.want : x.want > x.f ? Math.min(x.want, x.f + dt / 42) : Math.max(x.want, x.f - dt / 26);
          var k = Math.round(x.f); x.art.style.backgroundPosition = (k % 4) / 3 * 100 + '% ' + Math.floor(k / 4) / 3 * 100 + '%'; if (x.f !== x.want) busy = true;
        }
        // Once the door is fully open, the object comes to life. The loop starts and ends in the pose the door reveals.
        if (x.film) { var on = x.want && me.vis !== false && !still.matches; if (on && x.film.paused) { if (!x.film.src) x.film.src = x.b[5]; var pl = x.film.play(); if (pl) pl.catch(function () {}); } else if (!on && !x.film.paused && x.f === 0) x.film.pause(); }
        var live = x.alive && x.f === N - 1 && me.vis !== false; x.el.classList.toggle('is-alive', live);
        if (live) { x.c = (x.c + dt / 90) % 24; var c = Math.floor(x.c); x.toy.style.backgroundPosition = (c % 6) / 5 * 100 + '% ' + Math.floor(c / 6) / 3 * 100 + '%'; busy = true; } else x.c = 0;
      });
      me.raf = busy ? requestAnimationFrame(tick) : 0;
    };
    this.raf = requestAnimationFrame(tick);
  };
  if (!customElements.get('project-vault')) customElements.define('project-vault', Vault);
})();
