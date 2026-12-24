/* One moving Blender object at the top of each page: <page-toy name="writing"></page-toy>.
   Each picture is 6 by 6 frames on a transparent background (blender/pages.py). It loads and moves only while you can see it. */
(function () {
  'use strict';
  var still = matchMedia('(prefers-reduced-motion: reduce)'), N = 36, MS = 82;
  var css = 'page-toy{display:block;aspect-ratio:5/4;background-size:600% 600%;background-repeat:no-repeat;pointer-events:none;opacity:0;transition:opacity .5s}page-toy.is-in{opacity:1}' +
    '@media(min-width:900px){[data-reveal]:has(>page-toy){position:relative;min-height:clamp(200px,20vw,270px);padding-right:min(38%,430px)}page-toy{position:absolute;right:-12px;bottom:-34px;width:min(38%,420px);z-index:1}}' +
    'section[data-screen-label="Recommendations"] h1{font-size:clamp(42px,5vw,72px)!important}' +
    '@media(max-width:899px){page-toy{width:min(82%,330px);margin:6px auto -14px}}';
  function Toy() { return Reflect.construct(HTMLElement, [], Toy); }
  Toy.prototype = Object.create(HTMLElement.prototype); Toy.prototype.constructor = Toy; Object.setPrototypeOf(Toy, HTMLElement);
  Toy.prototype.connectedCallback = function () {
    if (!document.getElementById('toy-css')) { var s = document.createElement('style'); s.id = 'toy-css'; s.textContent = css; document.head.appendChild(s); }
    this.setAttribute('aria-hidden', 'true'); var me = this;
    this.io = new IntersectionObserver(function (e) { me.seen = e[0].isIntersecting; if (me.seen) me.wake(); }, { rootMargin: '120px' }); this.io.observe(this);
  };
  Toy.prototype.disconnectedCallback = function () { this.io.disconnect(); this.seen = false; };
  Toy.prototype.show = function (k) { this.style.backgroundPosition = (k % 6) * 20 + '% ' + Math.floor(k / 6) * 20 + '%'; };
  Toy.prototype.wake = function () {
    var me = this;
    if (!this.img) {
      var src = 'assets/images/pages/' + this.getAttribute('name') + '.webp', im = this.img = new Image();
      im.onload = function () { me.style.backgroundImage = 'url(' + src + ')'; me.show(still.matches ? 16 : 0); me.classList.add('is-in'); me.ready = true; me.play(); }; im.src = src; return;
    }
    this.play();
  };
  Toy.prototype.play = function () {
    if (!this.ready || this.on || still.matches) return; var me = this, t0 = performance.now() - (this.t || 0), last = -1; this.on = true;
    requestAnimationFrame(function f(t) {
      if (!me.seen) { me.on = false; return; }
      me.t = Math.max(0, t - t0); var k = Math.floor(me.t / MS) % N; if (k !== last) { me.show(k); last = k; } requestAnimationFrame(f);
    });
  };
  if (!customElements.get('page-toy')) customElements.define('page-toy', Toy);
})();
