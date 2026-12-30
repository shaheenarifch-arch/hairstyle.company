/* Home page runway: seven models queue down the avenue; picking a lock of hair brings hers to the front,
   recolours the page and shows that shade's wigs. Without JavaScript every shade and tab is simply listed.
   Help: colours are in assets/runway.css (body[data-look=…]), models and wigs in index.html. */
(function () {
  'use strict';
  var d = document, body = d.body;
  d.documentElement.classList.add('js');
  var show = d.querySelector('.show'), cast = d.querySelector('.cast');
  var models = [].slice.call(cast.children), keys = models.map(function (li) { return li.dataset.k; });
  var ring = [].slice.call(d.querySelectorAll('[data-shade]')), panels = [].slice.call(d.querySelectorAll('[data-panel]'));
  var front = 0, SCALE = [1, .72, .55, .43, .345, .285, .24], GAP = [0, .47, .35, .27, .215, .17, .14];

  function place(walkOn) {
    var W = cast.clientWidth, H = cast.clientHeight, phone = window.innerWidth <= 760;
    var w = phone ? Math.min(W * .6, H * .64) : Math.min(H * .8 / 1.5, W * .31);
    var left = phone ? W - w - 14 : Math.min(W * .66, W - w - W * .03);
    var run = GAP.reduce(function (a, b) { return a + b; }, 0), room = left - W * (phone ? .02 : .3);
    var unit = Math.min(w * 1.05, room / run), rise = H * (phone ? .3 : .33);
    models.forEach(function (li, i) {
      var p = (i - front + models.length) % models.length, x = left, k;
      for (k = 1; k <= p; k++) x -= GAP[k] * unit;
      var s = SCALE[p], y = -rise * (1 - s) / (1 - SCALE[6]);
      if (walkOn) { s = .1; x = W * .5; y = -H * .4; }
      li.style.setProperty('--p', p); li.classList.toggle('wait', p > 0);
      li.firstElementChild.style.setProperty('--w', w + 'px');
      li.style.transform = 'translate(' + x + 'px,' + y + 'px) scale(' + s + ')';
    });
  }
  function choose(k, jump) {
    var i = keys.indexOf(k); if (i < 0) return;
    front = i; body.dataset.look = k; place();
    ring.forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.shade === k)); });
    panels.forEach(function (p) {
      var on = p.dataset.panel === k; p.hidden = !on;
      if (on) { d.getElementById('now').textContent = p.querySelector('h2').textContent; d.getElementById('go').textContent = p.dataset.cta; }
    });
    window.dispatchEvent(new Event('resize'));
    if (jump) d.getElementById('shades').scrollIntoView();
  }
  ring.forEach(function (b) { b.addEventListener('click', function () { choose(b.dataset.shade); }); });
  models.forEach(function (li) { li.addEventListener('click', function () { choose(li.dataset.k, keys.indexOf(li.dataset.k) === front); }); });
  window.addEventListener('resize', function () { place(); });

  var tabs = [].slice.call(d.querySelectorAll('[data-tab]')), tp = [].slice.call(d.querySelectorAll('[data-tabpanel]'));
  function tab(k) {
    tabs.forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.tab === k)); });
    tp.forEach(function (p) { p.hidden = p.dataset.tabpanel !== k; });
    window.dispatchEvent(new Event('resize'));
  }
  tabs.forEach(function (b) { b.addEventListener('click', function () { tab(b.dataset.tab); }); });
  tab('smooth');
  var h = location.hash.slice(1), t = { 'amazon-picks': 'extra', 'hair-tools': 'tools' }[h];
  if (t) { tab(t); d.getElementById(h).scrollIntoView(); }

  var calm = window.matchMedia && window.matchMedia('(prefers-reduced-motion:reduce)').matches;
  choose(keys[0]);
  if (!calm) {
    models.forEach(function (li) { li.style.transition = 'none'; }); place(true);
    void show.offsetWidth;
    requestAnimationFrame(function () { models.forEach(function (li, i) { li.style.transition = ''; li.style.transitionDelay = (i * 60) + 'ms'; }); place(); setTimeout(function () { models.forEach(function (li) { li.style.transitionDelay = ''; }); }, 1500); });
  }
})();
