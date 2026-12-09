(function () {
  'use strict';
  var cfg = window.ABOUTBUZZ || { links: {} };

  // 1) Povezave na WordPress iz config.js
  document.querySelectorAll('[data-link]').forEach(function (el) {
    var url = cfg.links && cfg.links[el.getAttribute('data-link')];
    if (url) el.setAttribute('href', url);
  });

  // 1b) Video predvajalniki: video se naloži šele ob kliku na Play
  document.addEventListener('click', function (e) {
    var btn = e.target.closest('.player[data-video] .play');
    if (!btn) return;
    var pl = btn.closest('.player');
    document.querySelectorAll('.player video').forEach(function (v) { v.pause(); });
    var v = document.createElement('video');
    v.src = pl.getAttribute('data-video');
    v.controls = true; v.playsInline = true; v.setAttribute('playsinline', '');
    pl.insertBefore(v, pl.querySelector('.badge-img'));
    ['.poster', '.stars', '.lang-chip'].forEach(function (sel) { var el = pl.querySelector(sel); if (el) el.hidden = true; });
    btn.hidden = true;
    v.play().catch(function () {});
    v.focus();
  });

  // 2) Mobilni meni
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('site-nav');
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var open = nav.classList.toggle('is-open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  // 3) Obrazci → Gravity Forms (kontakt in "Check your brand"); oba v obrazec ID 3
  var sendToWordPress = function (data, done, fail) {
    if (!cfg.contactEndpoint) {
      var body = data.message + '\n\n' + data.name + (data.company ? ', ' + data.company : '') + '\n' + data.email;
      window.location.href = 'mailto:' + cfg.contactEmail + '?subject=' + encodeURIComponent(data.subject || 'aboutbuzz inquiry') + '&body=' + encodeURIComponent(body);
      done(true); return;
    }
    var payload = { name: data.name || '', company: data.company || '', email: data.email || '', message: data.message || '' };
    if (cfg.contactFields) { payload = {}; Object.keys(cfg.contactFields).forEach(function (k) { payload[cfg.contactFields[k]] = data[k] || ''; }); }
    fetch(cfg.contactEndpoint, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { return { ok: r.ok, j: j }; }); })
      .then(function (res) { if (!res.ok || res.j.is_valid === false) throw new Error('invalid'); done(false); })
      .catch(fail);
  };
  var wireForm = function (form, build, okText) {
    var status = form.querySelector('.form-status');
    var show = function (msg, ok) {
      status.hidden = false; status.textContent = msg;
      status.className = 'form-status ' + (ok ? 'form-status--ok' : 'form-status--err');
    };
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (form.website && form.website.value) return; // past za robote
      if (!form.checkValidity()) { form.reportValidity(); return; }
      var btn = form.querySelector('button[type="submit"]');
      btn.disabled = true;
      sendToWordPress(build(form),
        function (viaMail) {
          if (viaMail) show('Your email app should open with the message ready. If it does not, write to ' + cfg.contactEmail + '.', true);
          else { form.reset(); show(okText, true); }
          btn.disabled = false;
        },
        function () { show('The message could not be sent. Please try again, or write to ' + cfg.contactEmail + '.', false); btn.disabled = false; });
    });
  };
  var val = function (form, n) { return form[n] ? form[n].value.trim() : ''; };

  var contactForm = document.getElementById('contact-form');
  if (contactForm) wireForm(contactForm, function (f) {
    return { name: val(f, 'name'), company: val(f, 'company'), email: val(f, 'email'), message: val(f, 'message') };
  }, 'Thank you. We received your message and will reply within 24 hours.');

  var brandForm = document.getElementById('brand-check-form');
  if (brandForm) wireForm(brandForm, function (f) {
    return {
      subject: 'Brand check',
      name: val(f, 'name'),
      company: val(f, 'brandsite'),
      email: val(f, 'email'),
      message: '[Brand check]\nWebsite: ' + val(f, 'brandsite') +
        '\nProduct category: ' + val(f, 'category') +
        '\nTarget country / language: ' + val(f, 'market') +
        (val(f, 'notes') ? '\nProduct / notes: ' + val(f, 'notes') : '')
    };
  }, 'Thank you. We will check your brand and reply within 24 hours, before you buy anything.');

  // 4) Stran z video ocenami
  // Ocene (z besedilom, transkriptom in schema.org) so že v HTML – vpiše jih tools/build.py,
  // da jih preberejo Google in AI boti. JavaScript jih tu samo filtrira in prikazuje po 24.
  var grid = document.getElementById('reviews-grid');
  if (grid) {
    var PAGE = 24;
    var state = { cat: 'All', lang: 'All', q: '', limit: PAGE };
    var cards = Array.prototype.slice.call(grid.querySelectorAll('article.review'));
    var moreBtn = document.getElementById('load-more');
    var countEl = document.getElementById('reviews-count');
    var emptyEl = document.getElementById('reviews-empty');

    var fillSelect = function (id, key, attr, allLabel) {
      var sel = document.getElementById(id);
      if (!sel) return;
      var counts = {};
      cards.forEach(function (c) { var v = c.getAttribute(attr); if (v) counts[v] = (counts[v] || 0) + 1; });
      var values = Object.keys(counts).sort(function (x, y) { return counts[y] - counts[x] || x.localeCompare(y); });
      var esc = function (t) { return String(t).replace(/[&<>"]/g, function (ch) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[ch]; }); };
      sel.innerHTML = '<option value="All">' + allLabel + ' (' + cards.length + ')</option>' +
        values.map(function (v) { return '<option value="' + esc(v) + '">' + esc(v) + ' (' + counts[v] + ')</option>'; }).join('');
      sel.onchange = function () { state[key] = sel.value; state.limit = PAGE; render(); };
    };

    var render = function () {
      var q = state.q.trim().toLowerCase(), shown = 0, matched = 0;
      cards.forEach(function (c) {
        var ok = (state.cat === 'All' || c.getAttribute('data-cat') === state.cat) &&
          (state.lang === 'All' || c.getAttribute('data-lang') === state.lang) &&
          (!q || (c.getAttribute('data-q') || '').indexOf(q) !== -1);
        if (ok) matched++;
        var visible = ok && shown < state.limit;
        if (visible) shown++;
        c.hidden = !visible;
      });
      if (countEl) countEl.textContent = 'Showing ' + shown + ' of ' + matched + ' reviews';
      if (emptyEl) emptyEl.hidden = matched > 0;
      if (moreBtn) moreBtn.hidden = matched <= shown;
    };

    fillSelect('cat-select', 'cat', 'data-cat', 'All categories');
    fillSelect('lang-select', 'lang', 'data-lang', 'All languages');
    var search = document.getElementById('q-search');
    if (search) search.addEventListener('input', function (e) { state.q = e.target.value; state.limit = PAGE; render(); });
    if (moreBtn) moreBtn.addEventListener('click', function () {
      var before = state.limit; state.limit += PAGE; render();
      var visible = cards.filter(function (c) { return !c.hidden; });
      var next = visible[before]; if (next) { var b = next.querySelector('button'); if (b) b.focus({ preventScroll: true }); }
    });
    render();
  }
})();
