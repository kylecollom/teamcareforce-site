/* TEAM CareForce motion. Adds nothing to the layout: every effect ends on the
   page exactly as styles.css draws it. styles.css ("motion" section) holds the
   looks and timings; this file only says when.
   Skipped for visitors who ask for reduced motion (see the <head> script in build.py). */
(function () {
  var root = document.documentElement;
  if (!root.classList.contains('fx')) return;
  if (!('IntersectionObserver' in window)) { root.classList.remove('fx'); return; }

  var all = function (sel) { return Array.prototype.slice.call(document.querySelectorAll(sel)); };

  // Wrap each word in a span, leaving nested tags and the spaces between words alone.
  function splitWords(el) {
    var walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT), nodes = [], words = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach(function (node) {
      if (node.parentElement.closest('.hand')) return; // handwriting is revealed as one stroke
      var frag = document.createDocumentFragment();
      node.textContent.split(/(\s+)/).forEach(function (part) {
        if (!part.trim()) { frag.appendChild(document.createTextNode(part)); return; }
        var span = document.createElement('span');
        span.className = 'w';
        span.textContent = part;
        words.push(span);
        frag.appendChild(span);
      });
      node.replaceWith(frag);
    });
    return words;
  }

  all('.hero h1, .page-hero h1').forEach(function (h) {
    var words = splitWords(h);
    words.forEach(function (w, i) { w.style.setProperty('--i', i); });
    h.style.setProperty('--n', words.length);
  });

  // Number siblings so CSS can stagger them.
  all('.arches, .hero-strip, .mosaic, .polaroids, .team-row, .seal-row, .path').forEach(function (group) {
    Array.prototype.forEach.call(group.children, function (child, i) { child.style.setProperty('--i', i); });
  });

  // Play once when a block comes into view. Blocks already scrolled past (a jump to #faq) play too.
  var targets = new Map(); // watched element -> elements that get .in
  function watch(el, reveal) { targets.set(el, (targets.get(el) || []).concat(reveal || el)); }
  all('.script').forEach(function (s) { watch(s.parentElement, s); });
  all('.hero h1, .page-hero h1, .mosaic, .polaroid, .team-row, .seal-row, .path, .closer-card, .quote .mark')
    .forEach(function (el) { watch(el); });
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (!e.isIntersecting && e.boundingClientRect.top > 0) return;
      targets.get(e.target).forEach(function (el) { el.classList.add('in'); });
      io.unobserve(e.target);
    });
  }, { rootMargin: '0px 0px -12% 0px', threshold: 0.15 });
  targets.forEach(function (_, el) { io.observe(el); });
  // Top-of-page photos play on load, so the first screen never looks empty.
  requestAnimationFrame(function () {
    all('.arches, .hero-strip').forEach(function (el) { el.getBoundingClientRect(); el.classList.add('in'); });
  });

  // Scroll-linked: arch photos drift a little inside their frames, the quote lights up word by word.
  var drift = all('.arches .arch img, .hero-strip img, .story .arch .ph img');
  var quotes = all('.quote blockquote').map(function (q) { return { el: q, words: splitWords(q), lit: 0 }; });
  var queued = false;
  function update() {
    queued = false;
    var vh = window.innerHeight;
    var spots = drift.map(function (img) { return img.parentElement.getBoundingClientRect(); });
    var tops = quotes.map(function (q) { return q.el.getBoundingClientRect().top; });
    drift.forEach(function (img, i) {
      var r = spots[i];
      if (r.bottom < 0 || r.top > vh) return;
      var p = Math.max(-1, Math.min(1, ((r.top + r.height / 2) / vh - 0.5) * 2)); // -1 top of screen, 1 bottom
      img.style.translate = '0 ' + (p * -3).toFixed(2) + '%';
    });
    quotes.forEach(function (q, i) {
      var p = (vh * 0.85 - tops[i]) / (vh * 0.35);
      var lit = Math.ceil(Math.max(0, Math.min(1, p)) * q.words.length);
      for (; q.lit < lit; q.lit++) q.words[q.lit].classList.add('lit');
    });
  }
  function queue() { if (!queued) { queued = true; requestAnimationFrame(update); } }
  window.addEventListener('scroll', queue, { passive: true });
  window.addEventListener('resize', queue);
  update();
})();
