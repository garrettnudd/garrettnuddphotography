(function () {
  var header = document.querySelector('.site-header');
  var overHero = header && header.classList.contains('over');

  // Header: solid after scrolling
  function onScroll() {
    if (!header) return;
    var s = window.scrollY > 60;
    header.classList.toggle('scrolled', s);
    if (overHero) header.classList.toggle('over', !s);
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // Mobile nav
  var burger = document.querySelector('.burger');
  if (burger) burger.addEventListener('click', function () {
    var open = header.classList.toggle('nav-open');
    burger.setAttribute('aria-expanded', open);
    document.body.style.overflow = open ? 'hidden' : '';
  });

  // Hero slideshow
  var hero = document.querySelector('.hero');
  if (hero) {
    var slides = hero.querySelectorAll('.slide');
    var dots = hero.querySelector('.hero-dots');
    var i = 0, timer;
    slides.forEach(function (_, n) {
      var b = document.createElement('button');
      b.setAttribute('aria-label', 'Show photo ' + (n + 1));
      b.addEventListener('click', function () { go(n); restart(); });
      dots.appendChild(b);
    });
    function go(n) {
      slides[i].classList.remove('on', 'first'); dots.children[i].classList.remove('on');
      i = (n + slides.length) % slides.length;
      load(slides[i].querySelector('img'));
      slides[i].classList.add('on'); dots.children[i].classList.add('on');
      load(slides[(i + 1) % slides.length].querySelector('img'));
    }
    function load(img) {
      if (img.dataset.srcset) { img.srcset = img.dataset.srcset; delete img.dataset.srcset; }
      if (img.dataset.src) { img.src = img.dataset.src; delete img.dataset.src; }
    }
    function restart() { clearInterval(timer); timer = setInterval(function () { go(i + 1); }, 6500); }
    go(0); restart();
  }

  // Scroll reveal
  var io = 'IntersectionObserver' in window ? new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -8% 0px' }) : null;
  document.querySelectorAll('.reveal').forEach(function (el) { io ? io.observe(el) : el.classList.add('in'); });

  // Gentle parallax on full-bleed images
  var bleeds = document.querySelectorAll('.bleed>img');
  if (bleeds.length && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var tick = false;
    window.addEventListener('scroll', function () {
      if (tick) return; tick = true;
      requestAnimationFrame(function () {
        bleeds.forEach(function (img) {
          var r = img.parentNode.getBoundingClientRect();
          if (r.bottom < 0 || r.top > innerHeight) return;
          var p = (r.top + r.height / 2 - innerHeight / 2) / innerHeight;
          img.style.transform = 'translateY(' + (p * -8) + '%)';
        });
        tick = false;
      });
    }, { passive: true });
  }

  // Justified gallery from data
  var gal = document.querySelector('.gallery[data-set]');
  if (gal) {
    var set = gal.dataset.set, items = JSON.parse(gal.dataset.items);
    var rowH = function () { return innerWidth < 640 ? 170 : innerWidth < 1100 ? 260 : 340; };
    var frag = document.createDocumentFragment();
    items.forEach(function (it) {
      var r = it[1] / it[2], a = document.createElement('a');
      a.href = 'images/' + set + '/full/' + it[0] + '.webp';
      a.style.flexGrow = r * 100;
      a.dataset.r = r;
      var pad = document.createElement('i'); pad.style.paddingBottom = (100 / r) + '%';
      var img = document.createElement('img');
      img.loading = 'lazy'; img.decoding = 'async';
      img.alt = gal.dataset.alt || 'Photograph by Garrett Nudd';
      img.onload = function () { img.classList.add('loaded'); };
      img.src = 'images/' + set + '/thumb/' + it[0] + '.webp';
      a.appendChild(pad); a.appendChild(img); frag.appendChild(a);
    });
    gal.appendChild(frag);
    var size = function () {
      var h = rowH();
      gal.querySelectorAll('a').forEach(function (a) { a.style.flexBasis = (a.dataset.r * h) + 'px'; });
    };
    size(); window.addEventListener('resize', size);
  }

  // Lightbox: any link inside [data-lightbox] or .gallery
  var groups = document.querySelectorAll('.gallery,[data-lightbox]');
  if (groups.length) {
    var lb = document.createElement('div');
    lb.className = 'lb';
    lb.setAttribute('role', 'dialog'); lb.setAttribute('aria-modal', 'true'); lb.setAttribute('aria-label', 'Photo viewer');
    lb.innerHTML = '<img alt=""><button class="x" aria-label="Close">&times;</button><button class="prev" aria-label="Previous">&#8249;</button><button class="next" aria-label="Next">&#8250;</button><div class="count"></div>';
    document.body.appendChild(lb);
    var lbImg = lb.querySelector('img'), list = [], cur = 0, lastFocus;
    function show(n) {
      cur = (n + list.length) % list.length;
      lbImg.style.opacity = 0;
      var src = list[cur];
      var pre = new Image(); pre.onload = function () { lbImg.src = src; lbImg.style.opacity = 1; }; pre.src = src;
      lb.querySelector('.count').textContent = (cur + 1) + ' / ' + list.length;
      new Image().src = list[(cur + 1) % list.length];
    }
    function open(g, a) {
      list = Array.prototype.map.call(g.querySelectorAll('a'), function (x) { return x.href; });
      lastFocus = a; lb.classList.add('open'); document.body.style.overflow = 'hidden';
      show(list.indexOf(a.href)); lb.querySelector('.x').focus();
    }
    function close() { lb.classList.remove('open'); document.body.style.overflow = ''; lbImg.src = ''; if (lastFocus) lastFocus.focus(); }
    groups.forEach(function (g) {
      g.addEventListener('click', function (e) {
        var a = e.target.closest('a'); if (!a || !g.contains(a)) return;
        e.preventDefault(); open(g, a);
      });
    });
    lb.querySelector('.x').onclick = close;
    lb.querySelector('.prev').onclick = function () { show(cur - 1); };
    lb.querySelector('.next').onclick = function () { show(cur + 1); };
    lb.addEventListener('click', function (e) { if (e.target === lb) close(); });
    document.addEventListener('keydown', function (e) {
      if (!lb.classList.contains('open')) return;
      if (e.key === 'Escape') close();
      if (e.key === 'ArrowLeft') show(cur - 1);
      if (e.key === 'ArrowRight') show(cur + 1);
    });
    var sx = null;
    lb.addEventListener('touchstart', function (e) { sx = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener('touchend', function (e) {
      if (sx === null) return; var dx = e.changedTouches[0].clientX - sx;
      if (Math.abs(dx) > 50) show(cur + (dx < 0 ? 1 : -1)); sx = null;
    });
  }

  // Inquiry form: Netlify Forms when hosted there, email fallback anywhere else
  var form = document.querySelector('form.inquiry');
  if (form) form.addEventListener('submit', function (e) {
    e.preventDefault();
    var data = new FormData(form);
    var btn = form.querySelector('button[type=submit]');
    btn.disabled = true; btn.textContent = 'Sending…';
    function mailFallback() {
      var lines = [];
      data.forEach(function (v, k) { if (k !== 'form-name' && k !== 'bot-field' && v) lines.push(k.replace(/_/g, ' ') + ': ' + v); });
      location.href = 'mailto:' + form.dataset.email + '?subject=' + encodeURIComponent('Photography inquiry from ' + (data.get('name') || 'the website')) + '&body=' + encodeURIComponent(lines.join('\n'));
      btn.disabled = false; btn.textContent = 'Send Inquiry';
    }
    fetch('/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams(data).toString() })
      .then(function (r) { if (r.ok) location.href = form.getAttribute('action'); else mailFallback(); })
      .catch(mailFallback);
  });

  var y = document.getElementById('yr'); if (y) y.textContent = new Date().getFullYear();
})();
