(function () {
  var CONFIG = window.GUIDE_CONFIG;
  var root = document.documentElement;
  var bar = document.getElementById('bar');
  var strip = document.getElementById('strip');
  var stripRow = document.getElementById('strip-row');
  var salleBtn = document.getElementById('salle-toggle');
  var langBtn = document.getElementById('lang-toggle');
  var prevBtn = document.getElementById('step-prev');
  var nextBtn = document.getElementById('step-next');
  var nextText = document.getElementById('step-next-text');
  var stepLabel = document.getElementById('step-label');
  var lang = 'fr';
  var lock = null;
  var steps = [], chips = [], current = -1;

  var T = CONFIG.ui;

  function store(k, v) { try { localStorage.setItem(CONFIG.storagePrefix + k, v); } catch (e) {} }
  function read(k) { try { return localStorage.getItem(CONFIG.storagePrefix + k); } catch (e) { return null; } }
  function main() { return document.querySelector('main[data-lang="' + lang + '"]'); }
  function salle() { return root.hasAttribute('data-salle'); }
  function visible(el) { return el && el.offsetParent !== null; }
  /* Ligne de repère fixe sous la barre (bande des mouvements comprise), pour un repérage stable */
  function offset() { return bar.getBoundingClientRect().bottom + 64; }

  /* Étapes du concert définies par la configuration du site. */
  function buildSteps() {
    var m = main(), sfx = lang === 'en' ? '-en' : '';
    steps = [];
    function addExtra(extra) {
      steps.push({ el: document.getElementById(extra.id + sfx), label: extra.label[lang] });
    }
    CONFIG.steps.extrasBefore.forEach(addExtra);
    m.querySelectorAll('article.mvt').forEach(function (a) {
      steps.push({ el: a, label: a.getAttribute('data-nav'), mvt: true });
    });
    CONFIG.steps.extrasAfter.forEach(addExtra);
    stripRow.innerHTML = '';
    chips = [];
    steps.forEach(function (st, i) {
      if (CONFIG.steps.chips === 'movements' && !st.mvt) return;
      var c = document.createElement('button');
      c.type = 'button'; c.className = 'chip'; c.textContent = st.label;
      c.addEventListener('click', function () { go(i); });
      stripRow.appendChild(c);
      chips[i] = c;
    });
    current = -1;
  }

  function go(i) {
    if (i < 0 || i >= steps.length) return;
    steps[i].el.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
  }

  /* Repère la section et le mouvement en cours pendant le défilement */
  function update() {
    var line = offset();
    var i, idx = -1;
    for (i = 0; i < steps.length; i++) {
      if (steps[i].el.getBoundingClientRect().top <= line) idx = i; else break;
    }
    var m = main();
    var inPieces = [].some.call(m.querySelectorAll(CONFIG.tracking.sections), function (s) {
      var r = s.getBoundingClientRect();
      return r.top <= line && r.bottom > line + 40;
    });
    strip.classList.toggle('on', inPieces);

    if (CONFIG.tracking.continuousChipState) {
      var playing = idx >= 0 && steps[idx].el.closest('section').getBoundingClientRect().bottom > line;
      chips.forEach(function (c, j) { if (c) c.setAttribute('aria-current', playing && j === idx ? 'true' : 'false'); });
    }
    if (idx !== current) {
      current = idx;
      if (!CONFIG.tracking.continuousChipState) {
        chips.forEach(function (c, j) { if (c) c.setAttribute('aria-current', j === idx ? 'true' : 'false'); });
      }
      var c = chips[idx];
      if (c) stripRow.scrollTo({ left: c.offsetLeft - stripRow.clientWidth / 2 + c.offsetWidth / 2 });
      stepLabel.textContent = idx < 0 ? T[lang].start : steps[idx].label;
      prevBtn.disabled = idx <= 0;
      nextBtn.disabled = idx >= steps.length - 1;
    }

    /* Onglet actif du sommaire */
    var sections = [].slice.call(m.querySelectorAll(':scope > section')).filter(visible);
    var cur = null;
    sections.forEach(function (sec) { if (sec.getBoundingClientRect().top <= line) cur = sec; });
    document.querySelectorAll('.toc[data-lang="' + lang + '"] a').forEach(function (a) {
      var on = !!cur && a.getAttribute('data-targets').split(' ').indexOf(cur.id) >= 0;
      a.setAttribute('aria-current', on ? 'true' : 'false');
      if (on) a.style.setProperty('--c', getComputedStyle(cur).getPropertyValue('--c'));
    });
  }
  var ticking = false;
  function onScroll() { if (!ticking) { ticking = true; requestAnimationFrame(function () { ticking = false; update(); }); } }

  /* Le sommaire mène à la première section visible. */
  document.querySelectorAll('.toc a').forEach(function (a) {
    a.addEventListener('click', function (e) {
      var ids = a.getAttribute('data-targets').split(' ');
      for (var i = 0; i < ids.length; i++) {
        var el = document.getElementById(ids[i]);
        if (visible(el)) { e.preventDefault(); el.scrollIntoView({ behavior: 'smooth', block: 'start' }); return; }
      }
    });
  });

  function paint() {
    var on = salle(), t = T[lang];
    salleBtn.setAttribute('aria-pressed', on ? 'true' : 'false');
    salleBtn.textContent = on ? t.on : t.off;
    salleBtn.setAttribute('aria-label', on ? t.onLabel : t.offLabel);
    salleBtn.title = on ? t.onLabel : t.offLabel;
    nextText.textContent = t.next;
    nextBtn.setAttribute('aria-label', t.nextLabel);
    prevBtn.setAttribute('aria-label', t.prev);
    strip.setAttribute('aria-label', CONFIG.tracking.stripLabel[lang]);
    current = -1;
    update();
  }

  function setSalle(on) {
    if (on) root.setAttribute('data-salle', ''); else root.removeAttribute('data-salle');
    store('salle', on ? '1' : '0');
    /* En mode salle, les textes sont dépliés d'office. */
    document.querySelectorAll('details.text').forEach(function (d) {
      if (on && !d.open) { d.open = true; d.setAttribute('data-auto', ''); }
      else if (!on && d.hasAttribute('data-auto')) { d.open = false; d.removeAttribute('data-auto'); }
    });
    if (on && navigator.wakeLock) {
      navigator.wakeLock.request('screen').then(function (l) { lock = l; }).catch(function () {});
    } else if (!on && lock) { lock.release().catch(function () {}); lock = null; }
    paint();
  }

  /* L'adresse reflète la langue : ?lang=en pour l'anglais, rien pour le français (par défaut) */
  function syncUrl() {
    try {
      var u = new URL(location.href);
      if (lang === 'en') u.searchParams.set('lang', 'en'); else u.searchParams.delete('lang');
      if (u.hash === '#en' || u.hash === '#fr') u.hash = '';
      if (u.href !== location.href) history.replaceState(history.state, '', u.href);
    } catch (e) {}
  }
  function urlLang() {
    var q = null;
    try { q = new URLSearchParams(location.search).get('lang'); } catch (e) {}
    if (q === 'en' || q === 'fr') return q;
    var h = location.hash;
    if (h === '#en' || h === '#fr') return h.slice(1);
    if (/-en$/.test(h)) return 'en';
    return null;
  }

  function setLang(l) {
    lang = l === 'en' ? 'en' : 'fr';
    root.lang = lang;
    document.querySelectorAll('[data-lang]').forEach(function (el) { el.hidden = el.getAttribute('data-lang') !== lang; });
    langBtn.textContent = lang === 'fr' ? 'EN' : 'FR';
    langBtn.setAttribute('lang', lang === 'fr' ? 'en' : 'fr');
    langBtn.setAttribute('aria-label', lang === 'fr' ? 'Read in English' : 'Lire en français');
    store('lang', lang);
    syncUrl();
    buildSteps();
    paint();
  }


  /* ---------- Mots du lexique : bulles explicatives ---------- */
  var PATTERNS = { fr: {}, en: {} };
  Object.keys(CONFIG.glossary.patterns).forEach(function (l) {
    Object.keys(CONFIG.glossary.patterns[l]).forEach(function (name) {
      var pattern = CONFIG.glossary.patterns[l][name];
      PATTERNS[l][name] = new RegExp(pattern.source, pattern.flags);
    });
  });
  var SKIP = CONFIG.glossary.skip;
  var bubble = document.createElement('div');
  bubble.className = 'bubble'; bubble.id = 'bubble'; bubble.setAttribute('role', 'tooltip');
  document.body.appendChild(bubble);
  var openTerm = null;

  function wrapTerms(m, l) {
    var defs = {};
    m.querySelectorAll('.lex div').forEach(function (d) {
      defs[d.querySelector('dt').textContent.trim()] = d.querySelector('dd').innerHTML;
    });
    /* Certains termes ne sont soulignés qu'une seule fois, selon la configuration. */
    var once = CONFIG.glossary.once, done = {};
    var scopes = m.querySelectorAll('article.mvt, section');
    scopes.forEach(function (scope) {
      if (scope.querySelector('.lex')) return;
      Object.keys(PATTERNS[l]).forEach(function (name) {
        if (!defs[name] || done[name]) return;
        var re = PATTERNS[l][name];
        var walker = document.createTreeWalker(scope, NodeFilter.SHOW_TEXT, {
          acceptNode: function (n) {
            var p = n.parentElement;
            if (!p || p.closest(SKIP)) return NodeFilter.FILTER_REJECT;
            /* une section ne couvre pas les fiches de mouvement qu'elle contient */
            if (scope.tagName === 'SECTION' && p.closest('article.mvt')) return NodeFilter.FILTER_REJECT;
            return re.test(n.nodeValue) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_SKIP;
          }
        });
        var node = walker.nextNode();
        if (!node) return;
        if (once[name]) done[name] = true;
        var match = node.nodeValue.match(re);
        var after = node.splitText(match.index);
        after.splitText(match[0].length);
        var span = document.createElement('span');
        span.className = 'term'; span.tabIndex = 0;
        span.setAttribute('data-term', name);
        span.setAttribute('aria-expanded', 'false');
        span._def = defs[name];
        after.parentNode.replaceChild(span, after);
        span.appendChild(after);
      });
    });
  }

  function place(t) {
    var r = t.getBoundingClientRect(), b = bubble.getBoundingClientRect(), gap = 8, margin = 12;
    var top = r.top - b.height - gap;
    var minTop = bar.getBoundingClientRect().bottom + gap;
    if (top < minTop) top = r.bottom + gap;
    var left = r.left + r.width / 2 - b.width / 2;
    left = Math.max(margin, Math.min(left, window.innerWidth - b.width - margin));
    bubble.style.top = top + 'px'; bubble.style.left = left + 'px';
  }
  function show(t) {
    if (openTerm && openTerm !== t) openTerm.setAttribute('aria-expanded', 'false');
    openTerm = t;
    bubble.innerHTML = '<b></b>';
    bubble.firstChild.textContent = t.getAttribute('data-term').replace(/ \(.*\)$/, '');
    bubble.insertAdjacentHTML('beforeend', t._def);
    t.setAttribute('aria-expanded', 'true');
    t.setAttribute('aria-describedby', 'bubble');
    bubble.style.top = '-999px'; bubble.style.left = '0px';
    bubble.classList.add('on');
    place(t);
  }
  function hide() {
    if (!openTerm) return;
    openTerm.setAttribute('aria-expanded', 'false');
    openTerm.removeAttribute('aria-describedby');
    openTerm = null;
    bubble.classList.remove('on');
  }
  var canHover = matchMedia('(hover: hover)').matches;
  document.addEventListener('mouseover', function (e) {
    if (!canHover) return;
    var t = e.target.closest && e.target.closest('.term');
    if (t) show(t); else if (openTerm) hide();
  });
  document.addEventListener('click', function (e) {
    var t = e.target.closest && e.target.closest('.term');
    if (t) { if (openTerm === t && !canHover) hide(); else show(t); }
    else hide();
  });
  /* Le focus clavier ouvre la bulle ; le focus causé par un toucher est laissé au clic, qui ouvre ou referme */
  var pointer = false;
  document.addEventListener('pointerdown', function () { pointer = true; }, true);
  document.addEventListener('click', function () { pointer = false; }, true);
  document.addEventListener('focusin', function (e) { if (!pointer && e.target.classList && e.target.classList.contains('term')) show(e.target); });
  document.addEventListener('focusout', function (e) { if (e.target === openTerm) hide(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') hide(); });
  /* Au défilement, la bulle suit le mot, et se ferme quand il sort de l'écran */
  window.addEventListener('scroll', function () {
    if (!openTerm) return;
    var r = openTerm.getBoundingClientRect();
    if (r.bottom < bar.getBoundingClientRect().bottom || r.top > window.innerHeight) hide(); else place(openTerm);
  }, { passive: true });
  window.addEventListener('resize', hide);

  wrapTerms(document.querySelector('main[data-lang="fr"]'), 'fr');
  wrapTerms(document.querySelector('main[data-lang="en"]'), 'en');

  var start = urlLang() || read('lang');
  setLang(start || 'fr');
  if (read('salle') === '1') setSalle(true);

  salleBtn.addEventListener('click', function () {
    var anchor = steps[current] ? steps[current].el : null;
    setSalle(!salle());
    if (anchor && visible(anchor)) anchor.scrollIntoView({ behavior: 'instant', block: 'start' });
  });
  langBtn.addEventListener('click', function () {
    try { if (location.hash) history.replaceState(history.state, '', location.pathname + location.search); } catch (e) {}
    setLang(lang === 'fr' ? 'en' : 'fr'); window.scrollTo(0, 0);
  });
  prevBtn.addEventListener('click', function () { go(current - 1); });
  nextBtn.addEventListener('click', function () { go(current + 1); });
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  window.addEventListener('hashchange', function () {
    if (location.hash === '#en' || location.hash === '#fr') setLang(location.hash.slice(1));
  });
})();
