/* "What I can do" and "What I build with": <skill-board></skill-board> on the Experience page, <skills-link> on the home page.
   Every tool names the projects that use it, checked against their code on 24 Dec 2026.
   New projects add themselves: .github/portfolio/discover.py reads their files and projects-auto.js carries the list (window.PROJECT_TOOLS).
   To add one by hand: ['Name', 'project-slug project-slug', 'what I use it for', 'para qué lo uso', 1 if only tested]. */
(function () {
  'use strict';
  var NAME = { 'adaptive-funding-engine': 'Adaptive Funding Engine', bookswap: 'BookSwap', 'by-ear': 'By Ear', 'deepbook-market-os': 'DeepBook Market OS', faro: 'FARO', lifeline: 'Lifeline', llegue: 'Llegué', matchmind: 'MatchMind', 'mercado-bruma': 'Mercado Bruma', missionmind: 'MissionMind', 'night-desk': 'Night Desk', opsflow: 'OpsFlow', 'orcen-tax': 'Orcen Tax', 'orcen-valuation-kit': 'Orcen Valuation Kit', outsette: 'Outsette', 'performance-passport': 'Performance Passport', 'perfume-passport': 'Perfume Passport', pitmind: 'PitMind', rebound: 'Rebound', storyforge: 'StoryForge', tallyhound: 'Tallyhound', 'token-station': 'Token Station', 'true-cost-switcher': 'True-Cost Switcher', vuelta: 'Vuelta',
    '@site': ['This website', 'Esta página', '#home'], '@scanner': ['Red-Flag Scanner', 'Red-Flag Scanner', '#finance'], '@aeroshield': ['AeroShield dashboard', 'Tablero de AeroShield', '#client'], '@coachella': ['Coachella study', 'Estudio de Coachella', '#client'], '@client': ['Client work', 'Trabajo con clientes', '#client'], '@certs': ['Certifications', 'Certificaciones', '#certs'], '@swarm': ['M&A Deal Swarm', 'M&A Deal Swarm', ''], '@1525': ['The 1525 internship', 'Prácticas en The 1525', ''] };
  var SKILLS = [
    ['Value a company', 'Valuar una empresa', 'DCF, comparable companies, past deals and LBO, from the filing to a finished Excel model.', 'DCF, empresas comparables, compras pasadas y LBO, del reporte oficial al Excel terminado.', 'orcen-valuation-kit @1525'],
    ['Find trouble in the numbers', 'Encontrar problemas en los números', 'Bankruptcy scores, earnings quality and what changed between two SEC filings.', 'Riesgo de quiebra, calidad de las ganancias y qué cambió entre dos reportes a la SEC.', '@scanner night-desk'],
    ['Audit and controls', 'Auditoría y controles', 'Duplicate payments, split orders, approval limits, and a trail of who decided what.', 'Pagos dobles, compras partidas, límites de aprobación y un registro de quién decidió qué.', 'tallyhound opsflow'],
    ['Build AI that asks first', 'Hacer IA que pregunta antes', 'The agent does the work and explains it. A person says yes.', 'El agente hace el trabajo y lo explica. Una persona dice que sí.', 'lifeline faro opsflow'],
    ['Test AI before trusting it', 'Probar la IA antes de confiar', 'Exams, trick messages and stress tests, with the mistakes published too.', 'Exámenes, mensajes tramposos y pruebas de estrés, con los errores también publicados.', 'vuelta by-ear faro rebound'],
    ['Take a product to live', 'Llevar un producto hasta que funciona', 'Design, code, database, sign-in and hosting, working on a real address.', 'Diseño, código, base de datos, cuentas y servidor, funcionando en una dirección real.', 'bookswap outsette token-station'],
    ['Market and brand strategy', 'Estrategia de mercado y marca', 'Market entry, pricing, loyalty programs and social media analysis for real clients.', 'Entrada a mercados, precios, programas de lealtad y análisis de redes para clientes reales.', '@client @coachella'],
    ['Work in two languages', 'Trabajar en dos idiomas', 'Spanish and English, with clients and inside the products.', 'Español e inglés, con clientes y dentro de los productos.', 'vuelta llegue rebound orcen-tax']
  ];
  var GROUPS = [
    ['AI inside the product', 'IA dentro del producto', [
      ['IBM Granite', 'pitmind matchmind missionmind storyforge', 'Explains races, matches and missions, and drafts stories, through IBM watsonx.ai.', 'Explica carreras, partidos y misiones, y escribe borradores, con IBM watsonx.ai.'],
      ['Claude', 'opsflow token-station', 'Turns a plain request into a payment proposal, and picks the evidence for an answer.', 'Convierte un pedido normal en una propuesta de pago y escoge la evidencia de una respuesta.'],
      ['Ollama', 'tallyhound matchmind lifeline', 'Runs open models on my own computer, so private data never leaves it.', 'Corre modelos abiertos en mi computadora, así los datos privados no salen de ahí.'],
      ['LangGraph', '@swarm', 'Several agents that review a merger and argue with each other.', 'Varios agentes que revisan una fusión y discuten entre ellos.'],
      ['OpenClaw', 'lifeline', 'Runs the rescue agent inside a locked box, NVIDIA OpenShell.', 'Corre el agente de rescate dentro de una caja cerrada, NVIDIA OpenShell.'],
      ['AssemblyAI', 'vuelta', 'Hears the patient and gives Alma her voice.', 'Escucha al paciente y le da su voz a Alma.'],
      ['Workers AI', 'rebound', 'Runs Llama 3.3 on Cloudflare to word the explanations.', 'Corre Llama 3.3 en Cloudflare para redactar las explicaciones.'],
      ['MediaPipe', 'by-ear', 'Follows a fingertip on the device, many times a second.', 'Sigue la punta del dedo en el aparato, muchas veces por segundo.'],
      ['scikit-learn', 'pitmind performance-passport faro', 'Trains the small models behind the predictions.', 'Entrena los modelos pequeños detrás de las predicciones.'],
      ['XGBoost', 'pitmind', 'Predicts the race.', 'Predice la carrera.'],
      ['ONNX Runtime', 'faro', 'Runs our own trained reader inside the app.', 'Corre nuestro propio lector entrenado dentro de la app.'],
      ['Docling', 'matchmind', 'Reads the rule book PDF.', 'Lee el PDF del reglamento.'],
      ['Tesseract', 'llegue', 'Reads text from a photo in the browser.', 'Lee texto de una foto en el navegador.'],
      ['NVIDIA FLARE', 'rebound', 'Trains across clinics without moving patient data. Run on my computer with invented people.', 'Entrena entre clínicas sin mover datos de pacientes. Corrido en mi computadora con personas inventadas.', 1],
      ['Nebius', 'by-ear', 'By Ear is written to call NVIDIA Nemotron on Nebius Token Factory. The public demo runs without it.', 'By Ear está escrito para llamar a NVIDIA Nemotron en Nebius Token Factory. La demo pública corre sin eso.', 1],
      ['Tavily', 'by-ear', 'Looks for the manual of a machine By Ear has never seen.', 'Busca el manual de una máquina que By Ear nunca ha visto.', 1],
      ['Composio', 'by-ear', 'Emails one trusted person, only after a clear yes.', 'Le escribe a una persona de confianza, solo después de un sí claro.', 1],
      ['Adaption', 'faro', 'Trained a bigger reader once. Ours scored better, so we kept ours.', 'Entrenó un lector más grande una vez. El nuestro salió mejor, así que nos quedamos con el nuestro.', 1]
    ]],
    ['AI that helps me build', 'IA que me ayuda a construir', [
      ['Claude Code', 'vuelta token-station matchmind @site', 'Writes and tests code with me. I decide what gets built and check it.', 'Escribe y prueba código conmigo. Yo decido qué se construye y lo reviso.'],
      ['OpenAI Codex', 'token-station night-desk', 'A second builder, and a second opinion.', 'Un segundo constructor y una segunda opinión.'],
      ['IBM Bob', 'missionmind storyforge', 'Built MissionMind and two rounds of StoryForge with me.', 'Construyó MissionMind y dos etapas de StoryForge conmigo.']
    ]],
    ['Where it runs', 'Dónde corre', [
      ['GitHub', 'tallyhound bookswap by-ear faro llegue night-desk opsflow rebound storyforge token-station vuelta @site', 'All my code, with its full history.', 'Todo mi código, con su historia completa.'],
      ['GitHub Actions', 'tallyhound by-ear faro llegue night-desk opsflow performance-passport rebound token-station vuelta @site', 'Runs the tests on every change, and publishes this site by itself.', 'Corre las pruebas en cada cambio y publica esta página solo.'],
      ['GitHub Pages', 'by-ear deepbook-market-os mercado-bruma night-desk orcen-tax performance-passport @site', 'Free hosting for sites with no server.', 'Hospedaje gratis para páginas sin servidor.'],
      ['Vercel', 'bookswap faro llegue storyforge adaptive-funding-engine', 'Hosts the web app.', 'Hospeda la app web.'],
      ['Cloudflare', 'perfume-passport rebound token-station true-cost-switcher', 'Pages for the site, Workers for the server code and daily jobs.', 'Pages para el sitio, Workers para el código del servidor y tareas diarias.'],
      ['Render', 'opsflow storyforge', 'Hosts the server side.', 'Hospeda la parte del servidor.'],
      ['Streamlit', 'tallyhound pitmind matchmind', 'Turns Python into an app people can open.', 'Convierte Python en una app que cualquiera puede abrir.'],
      ['Docker', 'tallyhound faro opsflow storyforge', 'Packs the app so it runs the same everywhere.', 'Empaca la app para que corra igual en todos lados.'],
      ['AWS Amplify', 'llegue', 'Llegué is set up for it. The live version runs on Vercel today.', 'Llegué está preparado para eso. La versión en vivo hoy corre en Vercel.', 1]
    ]],
    ['Where the data lives', 'Dónde viven los datos', [
      ['Supabase', 'bookswap perfume-passport deepbook-market-os', 'Database and sign-in, with rules so each person sees only their own rows.', 'Base de datos y cuentas, con reglas para que cada quien vea solo lo suyo.'],
      ['Convex', 'vuelta', 'Database, server and live updates in one. Tested with 256 phones at once.', 'Base de datos, servidor y cambios en vivo juntos. Probado con 256 teléfonos a la vez.'],
      ['Cloudflare D1', 'token-station true-cost-switcher', 'A small database next to the app, with a source on every fact.', 'Una base de datos pequeña junto a la app, con la fuente de cada dato.'],
      ['SQLite', 'storyforge', 'Keeps the signed record of every draft.', 'Guarda el registro firmado de cada borrador.'],
      ['Relate', 'token-station', 'A graph that connects facts, sources and reviewed decisions.', 'Un grafo que conecta datos, fuentes y decisiones revisadas.'],
      ['Archil', 'night-desk', 'A shared disk that remembers the research between nights.', 'Un disco compartido que recuerda la investigación entre noches.'],
      ['SEC EDGAR', 'night-desk orcen-valuation-kit @scanner', 'Company filings straight from the source.', 'Reportes de empresas directo de la fuente.'],
      ['FastF1 + OpenF1', 'pitmind', 'Formula 1 timing and telemetry.', 'Tiempos y telemetría de Fórmula 1.'],
      ['OpenStreetMap', 'bookswap', 'The map behind every book nearby.', 'El mapa detrás de cada libro cercano.'],
      ['PostHog', 'bookswap', 'Shows where people get stuck.', 'Muestra dónde se atora la gente.'],
      ['Agentboxd', 'faro', 'Gives the agent its own email address.', 'Le da al agente su propio correo.'],
      ['Telegram', 'lifeline matchmind', 'Where the agent asks and a person answers.', 'Donde el agente pregunta y una persona contesta.'],
      ['SSOJet', 'faro', 'Team sign-in for the emails that need a signature. Tested on my computer.', 'Entrada del equipo para los correos que piden firma. Probado en mi computadora.', 1]
    ]],
    ['What I write it in', 'En qué lo escribo', [
      ['Python', 'orcen-valuation-kit tallyhound faro matchmind night-desk performance-passport pitmind token-station @1525', 'Models, agents and anything with a lot of numbers.', 'Modelos, agentes y todo lo que lleva muchos números.'],
      ['React', 'bookswap vuelta rebound llegue perfume-passport token-station true-cost-switcher storyforge missionmind opsflow performance-passport deepbook-market-os adaptive-funding-engine', 'Most of the screens you can click.', 'Casi todas las pantallas que puedes tocar.'],
      ['TypeScript', 'vuelta llegue perfume-passport token-station true-cost-switcher opsflow deepbook-market-os adaptive-funding-engine', 'JavaScript that catches mistakes early.', 'JavaScript que avisa de los errores antes.'],
      ['JavaScript', 'by-ear bookswap rebound mercado-bruma missionmind orcen-tax storyforge @site', 'Games, tools and this site.', 'Juegos, herramientas y esta página.'],
      ['Next.js', 'outsette', 'The student platform on its own domain.', 'La plataforma para estudiantes, en su propio dominio.'],
      ['Tailwind CSS', 'bookswap perfume-passport token-station true-cost-switcher storyforge missionmind performance-passport', 'Colors, spacing and layout.', 'Colores, espacios y acomodo.'],
      ['Vite', 'vuelta rebound llegue bookswap storyforge missionmind token-station', 'Builds the web app.', 'Arma la app web.'],
      ['FastAPI', 'faro', 'The server that receives the emails.', 'El servidor que recibe los correos.'],
      ['Express', 'opsflow storyforge', 'The server behind the app.', 'El servidor detrás de la app.'],
      ['SQL', 'bookswap perfume-passport token-station true-cost-switcher', 'Tables, rules and history.', 'Tablas, reglas e historial.'],
      ['R', '@coachella', 'Three regression models on 1,351 videos.', 'Tres modelos de regresión con 1,351 videos.']
    ]],
    ['Finance desk', 'Escritorio de finanzas', [
      ['Excel', '@scanner @aeroshield orcen-valuation-kit orcen-tax', 'Models by hand, and workbooks written by code.', 'Modelos a mano y libros escritos por código.'],
      ['Power BI', '@aeroshield @certs', 'Dashboards for people who decide.', 'Tableros para quienes deciden.'],
      ['Bloomberg Terminal', '@certs', 'Certified in Bloomberg Essentials.', 'Certificado en Bloomberg Essentials.'],
      ['Google OR-Tools', 'lifeline', 'Plans the routes of three rescue teams.', 'Planea las rutas de tres equipos de rescate.']
    ]],
    ['Blockchain', 'Blockchain', [
      ['Sui', 'opsflow adaptive-funding-engine deepbook-market-os', 'Payments and markets with rules nobody can skip.', 'Pagos y mercados con reglas que nadie se puede saltar.'],
      ['Move', 'opsflow adaptive-funding-engine deepbook-market-os', 'The language of those contracts.', 'El lenguaje de esos contratos.'],
      ['DeepBook', 'deepbook-market-os', 'Reads a live order book on the chain.', 'Lee un libro de órdenes en vivo en la cadena.']
    ]],
    ['3D and motion', '3D y movimiento', [
      ['Blender', 'vuelta rebound llegue by-ear faro @site', 'Characters, rooms, and every moving box on this site.', 'Personajes, cuartos y cada caja que se mueve en esta página.'],
      ['Three.js', 'llegue rebound faro', '3D you can turn in the browser.', '3D que puedes girar en el navegador.'],
      ['GSAP', 'performance-passport @site', 'Movement as you scroll.', 'Movimiento mientras bajas.'],
      ['Manim', '@site', 'Animated math.', 'Matemáticas animadas.']
    ]],
    ['How I check it', 'Cómo lo reviso', [
      ['pytest', 'tallyhound faro matchmind night-desk performance-passport', 'Tests for Python.', 'Pruebas para Python.'],
      ['Vitest', 'vuelta llegue rebound storyforge missionmind opsflow perfume-passport token-station true-cost-switcher', 'Tests for the web apps.', 'Pruebas para las apps web.'],
      ['Playwright', 'night-desk @site', 'Opens the page like a person would, and records the video tours here.', 'Abre la página como una persona y graba los recorridos de aquí.'],
      ['axe', 'vuelta llegue perfume-passport', 'Checks that people with disabilities can use it.', 'Revisa que personas con discapacidad la puedan usar.']
    ]]
  ];
  var T = [
    { can: 'What I can do', build: 'What I build with', say: 'Pick a tool and see where I used it. The bigger the name, the more projects.', test: 'Dotted names are tested or being set up, not in a live product yet.', in1: 'Used in 1 place', inN: 'Used in # places', t1: 'Tested in 1 place', link: 'See every tool and where I used it' },
    { can: 'Lo que sé hacer', build: 'Con qué construyo', say: 'Escoge una herramienta y mira dónde la usé. Mientras más grande el nombre, más proyectos.', test: 'Las que tienen puntos están probadas o en preparación, todavía no en un producto en vivo.', in1: 'Usada en 1 lugar', inN: 'Usada en # lugares', t1: 'Probada en 1 lugar', link: 'Ver todas las herramientas y dónde las usé' }
  ];
  var flat = {}, extra = window.PROJECT_TOOLS || {};
  GROUPS.forEach(function (g) { g[2].forEach(function (t) { t[1] = t[1].split(' '); flat[t[0].toLowerCase()] = t; }); });
  ((window.PORTFOLIO || {}).coding || []).forEach(function (c) { if (c.slug && !NAME[c.slug]) NAME[c.slug] = c.title; });
  Object.keys(extra).forEach(function (s) { extra[s].forEach(function (n) { var t = flat[n.toLowerCase()]; if (t && NAME[s] && t[1].indexOf(s) < 0) t[1].unshift(s); }); });
  var css = 'skill-board{display:block;color:var(--paper)}skill-board *{box-sizing:border-box}skill-board h2{font-size:clamp(40px,5vw,68px);line-height:1;margin:0;color:inherit}' +
    '.sk-list{list-style:none;margin:28px 0 clamp(64px,8vw,104px);padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr));column-gap:clamp(28px,5vw,72px)}.sk-list li{padding:20px 0;border-top:1px solid color-mix(in srgb,var(--paper) 22%,transparent)}.sk-list b{display:block;font:400 clamp(23px,2.1vw,29px)/1.15 var(--font-heading);margin-bottom:6px}.sk-list p{margin:0 0 8px;font-size:16px;line-height:1.5;max-width:46ch;opacity:.86}' +
    '.sk-refs{display:flex;flex-wrap:wrap;gap:2px 16px}.sk-refs a,.sk-refs span{display:inline-block;padding:5px 0;font-size:14px;color:var(--butter);text-underline-offset:3px}' +
    '.sk-say{margin:12px 0 28px;font-size:16px;line-height:1.5;max-width:60ch;opacity:.86}' +
    '.sk-board{display:grid;gap:0 clamp(28px,4vw,56px)}.sk-g{padding:18px 0 20px;border-top:1px solid color-mix(in srgb,var(--paper) 22%,transparent)}.sk-g h3{margin:0 0 8px;font:500 14px/1.3 var(--font-body,inherit);opacity:.75;letter-spacing:0;text-transform:none}.sk-ws{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 22px}' +
    '.sk-w{all:unset;cursor:pointer;font-family:var(--font-heading);line-height:1.15;padding:6px 0;color:var(--paper);background:linear-gradient(var(--coral),var(--coral)) 0 calc(100% - 5px)/0 2px no-repeat;transition:background-size .25s,color .2s,opacity .2s}.sk-w:hover,.sk-w[aria-pressed=true]{background-size:100% 2px;color:var(--butter)}.sk-w:focus-visible{outline:2px solid var(--butter);outline-offset:3px}.sk-w.is-try{text-decoration:underline dotted 1.5px;text-underline-offset:6px;text-decoration-color:color-mix(in srgb,var(--paper) 55%,transparent)}.sk-board.is-lit .sk-w:not(.is-on){opacity:.3}' +
    '.sk-p{background:var(--paper);color:var(--ink);padding:22px 22px 24px}.sk-p strong{display:block;font:400 34px/1.05 var(--font-heading)}.sk-p p{margin:8px 0 14px;font-size:16px;line-height:1.45}.sk-p small{display:block;font-size:14px;margin-bottom:10px;opacity:.75}.sk-ps{display:grid;grid-template-columns:repeat(auto-fill,minmax(118px,1fr));gap:14px 12px}.sk-ps a{color:inherit;font-size:14px;line-height:1.25;text-decoration:none}.sk-ps a:hover,.sk-ps a:focus-visible{text-decoration:underline}.sk-ps img{display:block;width:100%;aspect-ratio:16/10;object-fit:cover;object-position:top;margin-bottom:6px;background:color-mix(in srgb,var(--ink) 12%,transparent)}.sk-o{display:flex;flex-wrap:wrap;gap:4px 18px;margin-top:12px;font-size:15px}.sk-o a{color:inherit;text-underline-offset:3px;padding:4px 0}' +
    '@media(min-width:1180px){.sk-board{grid-template-columns:minmax(0,1fr) 392px;align-items:start}.sk-side{position:sticky;top:56px;max-height:calc(100vh - 76px);overflow:auto}.sk-ps.is-many{grid-template-columns:repeat(3,1fr)}}@media(max-width:1179px){.sk-side:empty{display:none}.sk-g .sk-p{margin-top:12px}}' +
    'skills-link a{display:inline-block;padding:10px 0;color:var(--butter);font-size:16px;text-underline-offset:4px}@media(prefers-reduced-motion:reduce){.sk-w{transition:none}}';
  function style() { if (!document.getElementById('sk-css')) { var s = document.createElement('style'); s.id = 'sk-css'; s.textContent = css; document.head.appendChild(s); } }
  function lang() { return document.documentElement.lang === 'es' ? 1 : 0; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); }
  function ref(s, L) { var n = NAME[s] || s; return Array.isArray(n) ? { t: n[L], h: n[2] } : { t: n, h: '/projects/' + s + '/', img: s === 'lifeline' ? 0 : 'assets/videos/projects/' + s + '-poster.jpg' }; }
  function link(r) { return r.h ? '<a href="' + r.h + '">' + esc(r.t) + '</a>' : '<span>' + esc(r.t) + '</span>'; }
  function el(name, up, down) {
    if (customElements.get(name)) return; function E() { return Reflect.construct(HTMLElement, [], E); }
    E.prototype = Object.create(HTMLElement.prototype); E.prototype.constructor = E; Object.setPrototypeOf(E, HTMLElement);
    E.prototype.connectedCallback = function () { var me = this; style(); up.call(me); me.mo = new MutationObserver(function () { up.call(me); }); me.mo.observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] }); };
    E.prototype.disconnectedCallback = function () { if (this.mo) this.mo.disconnect(); if (down) down.call(this); }; customElements.define(name, E);
  }
  function show(me, name, L) {
    var t = flat[name], w = T[L], rs = t[1].map(function (s) { var r = ref(s, L); r.s = s; return r; }), pics = rs.filter(function (r) { return r.img; }), rest = rs.filter(function (r) { return !r.img; }), n = rs.length, on;
    me.pick = name;
    [].forEach.call(me.querySelectorAll('.sk-w'), function (x) { var y = x.dataset.n === name; x.setAttribute('aria-pressed', y); if (y) on = x; });
    var p = me.querySelector('.sk-p') || document.createElement('div'); p.className = 'sk-p'; p.setAttribute('aria-live', 'polite');
    (me.wide.matches ? me.querySelector('.sk-side') : on.closest('.sk-g')).appendChild(p);
    p.innerHTML = '<strong>' + esc(t[0]) + '</strong><p>' + esc(t[2 + L]) + '</p><small>' + (t[4] ? w.t1 : n === 1 ? w.in1 : w.inN.replace('#', n)) + '</small>' + (pics.length ? '<div class="sk-ps' + (pics.length > 6 ? ' is-many' : '') + '">' + pics.map(function (r) { return '<a data-s="' + r.s + '" href="' + r.h + '"><img src="' + r.img + '" alt="">' + esc(r.t) + '</a>'; }).join('') + '</div>' : '') + (rest.length ? '<div class="sk-o">' + rest.map(link).join('') + '</div>' : '');
  }
  el('skill-board', function () {
    var me = this, L = lang(), w = T[L];
    if (!me.wide) {
      me.wide = matchMedia('(min-width:1180px)'); me.re = function () { show(me, me.pick, lang()); };
      me.addEventListener('click', function (e) { var b = e.target.closest('.sk-w'); if (b) show(me, b.dataset.n, lang()); });
      // point at a project and the tools behind it light up
      var lit = function (a) { var s = a && a.dataset.s; me.querySelector('.sk-board').classList.toggle('is-lit', !!s); [].forEach.call(me.querySelectorAll('.sk-w'), function (x) { x.classList.toggle('is-on', !!s && flat[x.dataset.n][1].indexOf(s) >= 0); }); };
      me.addEventListener('mouseover', function (e) { lit(e.target.closest('.sk-ps a')); }); me.addEventListener('mouseleave', function () { lit(); });
      me.addEventListener('focusin', function (e) { lit(e.target.closest('.sk-ps a')); });
    }
    me.wide.removeEventListener('change', me.re); me.wide.addEventListener('change', me.re);
    me.innerHTML = '<h2>' + w.can + '</h2><ul class="sk-list">' + SKILLS.map(function (s) { return '<li><b>' + s[L] + '</b><p>' + s[2 + L] + '</p><div class="sk-refs">' + s[4].split(' ').map(function (x) { return link(ref(x, L)); }).join('') + '</div></li>'; }).join('') + '</ul>' +
      '<h2>' + w.build + '</h2><p class="sk-say">' + w.say + ' ' + w.test + '</p><div class="sk-board"><div class="sk-gs">' + GROUPS.map(function (g) {
        return '<div class="sk-g"><h3>' + g[L] + '</h3><div class="sk-ws">' + g[2].map(function (t) { var k = t[1].length, z = k > 8 ? 42 : k > 5 ? 36 : k > 2 ? 30 : k > 1 ? 26 : 22; return '<button type="button" class="sk-w' + (t[4] ? ' is-try' : '') + '" data-n="' + esc(t[0].toLowerCase()) + '" aria-pressed="false" style="font-size:clamp(20px,calc(' + (z * 0.7).toFixed(0) + 'px + ' + (z * 0.025).toFixed(2) + 'vw),' + z + 'px)">' + esc(t[0]) + '</button>'; }).join('') + '</div></div>';
      }).join('') + '</div><div class="sk-side"></div></div>';
    show(me, me.pick || 'blender', L);
  }, function () { if (this.wide) this.wide.removeEventListener('change', this.re); });
  el('skills-link', function () {
    this.innerHTML = '<a href="#experience">' + T[lang()].link + ' →</a>';
    this.onclick = function (e) {
      e.preventDefault(); location.hash = 'experience'; var k = 0;
      (function go() {
        var b = document.querySelectorAll('skill-board h2')[1]; if (!b) { if (k++ < 40) setTimeout(go, 100); return; }
        var f = function () { scrollTo({ top: b.getBoundingClientRect().top + scrollY - 60, behavior: 'instant' }); }; f(); setTimeout(f, 500);
      })();
    };
  });
})();
