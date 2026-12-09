const CONFIG = {
  phone: '055-903-3002',
  kakaoUrl: 'https://pf.kakao.com/_xeaxfFC',
  address: '경남 김해시 율하숲길 21 303호',
  mapUrl: 'https://map.naver.com/p/entry/place/2088530746',
  geoAddress: '경남 김해시 율하숲길 21',
  naverMapKey: ''
};

(() => {
  if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
  if (!location.hash) {
    let touched = false;
    const mark = () => { touched = true; };
    ['wheel', 'touchstart', 'keydown', 'pointerdown'].forEach(t => addEventListener(t, mark, { once: true, passive: true }));
    const toTop = () => { if (touched || location.hash) return; window.scrollTo({ top: 0, left: 0, behavior: 'instant' }); };
    toTop();
    addEventListener('load', () => { toTop(); setTimeout(toTop, 300); setTimeout(toTop, 1000); });
    addEventListener('pageshow', e => { if (e.persisted) touched = true; });
  }
  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => [...c.querySelectorAll(s)];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const io = (el, fn, opt) => { if (el) new IntersectionObserver(fn, opt).observe(el); };

  $$('.js-tel').forEach(a => a.href = 'tel:' + CONFIG.phone.replace(/\D/g, ''));
  $$('.js-tel-text').forEach(el => el.textContent = CONFIG.phone);
  $$('.js-kakao').forEach(a => { a.href = CONFIG.kakaoUrl; a.target = '_blank'; a.rel = 'noopener'; });
  $$('.js-addr').forEach(el => el.textContent = CONFIG.address);
  $$('.js-map').forEach(a => a.href = CONFIG.mapUrl);
  $$('.js-kakao').forEach(a => a.addEventListener('click', () => { if (window.fbq) fbq('track', 'Contact'); }));

  const nmaps = $$('.js-nmap');
  if (nmaps.length && CONFIG.naverMapKey) {
    let loaded = false;
    const draw = () => {
      const nm = window.naver && naver.maps;
      if (!nm || !nm.Service) return;
      nm.Service.geocode({ query: CONFIG.geoAddress }, (status, res) => {
        const a = status === nm.Service.Status.OK && res.v2 && res.v2.addresses[0];
        if (!a) return;
        const pos = new nm.LatLng(+a.y, +a.x);
        nmaps.forEach(box => {
          const map = new nm.Map(box, { center: pos, zoom: 17, scrollWheel: false, zoomControl: true });
          new nm.Marker({ position: pos, map });
          box.classList.add('on');
        });
      });
    };
    const load = () => {
      if (loaded) return;
      loaded = true;
      const tag = document.createElement('script');
      tag.src = 'https://oapi.map.naver.com/openapi/v3/maps.js?ncpKeyId=' + encodeURIComponent(CONFIG.naverMapKey) + '&submodules=geocoder';
      tag.onload = draw;
      document.head.appendChild(tag);
    };
    nmaps.forEach(box => io(box, ([e], o) => { if (e.isIntersecting) { o.disconnect(); load(); } }, { rootMargin: '300px' }));
  }

  if (!reduce) {
    const once = (el, cls = 'is-in', th = .3) => io(el, ([e], o) => { if (e.isIntersecting) { el.classList.add(cls); o.disconnect(); } }, { threshold: th });
    $$('[data-ph]').forEach(el => { el.classList.add('ph'); once(el, 'is-in', .25); });

    $$('[data-reveal]').forEach(el => {
      const sibs = [...el.parentElement.children].filter(c => c.hasAttribute('data-reveal'));
      el.style.setProperty('--d', Math.max(0, sibs.indexOf(el)) % 4);
      el.classList.add('rv-up'); once(el, 'is-in', .15);
    });

    const hsEl = $('#hs');
    if (hsEl && matchMedia('(pointer:fine)').matches) {
      const hsSlides = $$('[data-hs=slide]', hsEl);
      hsSlides.forEach(sl => { sl.style.transition += ', transform .8s cubic-bezier(0.23,1,0.32,1)'; sl.style.transform = 'scale(1.04)'; });
      hsEl.addEventListener('pointermove', e => {
        const x = (e.clientX / innerWidth - .5) * -24, y = (e.clientY / innerHeight - .5) * -16;
        hsSlides.forEach(sl => { sl.style.transform = `translate3d(${x.toFixed(1)}px,${y.toFixed(1)}px,0) scale(1.04)`; });
      });
    }

    const stage = $('#eqStage'), tilt = $('#eqTilt');
    if (stage && tilt && matchMedia('(pointer:fine)').matches) {
      stage.addEventListener('pointermove', e => {
        const r = stage.getBoundingClientRect();
        const x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
        tilt.style.transform = `rotateY(${(x * 14).toFixed(2)}deg) rotateX(${(y * -10).toFixed(2)}deg)`;
      });
      stage.addEventListener('pointerleave', () => { tilt.style.transform = ''; });
    }

    const track = $('#rvTrack');
    if (track) {
      let hold = false, vis = false, acc = 0;
      ['pointerenter', 'touchstart', 'focusin'].forEach(t => track.addEventListener(t, () => { hold = true; track.style.scrollSnapType = ''; }, { passive: true }));
      ['pointerleave', 'focusout'].forEach(t => track.addEventListener(t, () => { hold = false; }));
      io(track, ([e]) => { vis = e.isIntersecting; }, { threshold: .2 });
      const drift = () => {
        if (vis && !hold) {
          track.style.scrollSnapType = 'none';
          acc += .5; const step = Math.floor(acc); acc -= step;
          if (track.scrollLeft + track.clientWidth >= track.scrollWidth - 2) track.scrollLeft = 0; else track.scrollLeft += step;
        }
        requestAnimationFrame(drift);
      };
      requestAnimationFrame(drift);
    }


    const par = $$('[data-par] img');
    const rows = $$('[data-mq]');
    rows.forEach(row => { const sp = row.firstElementChild; sp.innerHTML += sp.innerHTML; });
    const tick = () => {
      const vh = innerHeight;
      par.forEach(img => {
        const r = img.parentElement.getBoundingClientRect();
        if (r.bottom < 0 || r.top > vh) return;
        const p = (r.top + r.height / 2 - vh / 2) / vh;
        img.style.transform = `translate3d(0,${(p * -6).toFixed(2)}%,0) scale(1.12)`;
      });
      rows.forEach(row => {
        const r = row.getBoundingClientRect();
        if (r.bottom < -200 || r.top > vh + 200) return;
        const x = (vh - r.top) * .35 * row.dataset.mq - row.scrollWidth * .3;
        row.firstElementChild.style.transform = `translate3d(${x.toFixed(1)}px,0,0)`;
      });
    };
    let raf = 0;
    addEventListener('scroll', () => { if (!raf) raf = requestAnimationFrame(() => { raf = 0; tick(); }); }, { passive: true });
    addEventListener('resize', tick); tick();

    const count = el => {
      const node = [...el.childNodes].find(n => n.nodeType === 3 && /\d/.test(n.textContent));
      if (!node) return;
      const end = parseInt(node.textContent, 10), t0 = performance.now(), dur = 1400;
      const step = now => {
        const k = Math.min(1, (now - t0) / dur), e = 1 - Math.pow(1 - k, 3);
        node.textContent = String(Math.round(end * e));
        if (k < 1) requestAnimationFrame(step);
      };
      node.textContent = '0'; requestAnimationFrame(step);
    };
    $$('[data-count]').forEach(el => io(el, ([e], o) => { if (e.isIntersecting) { count(el); o.disconnect(); } }, { threshold: .6 }));
  }

  const hdr = $('#hdr'), hero = $('#top'), drawer = $('#drawer'), burger = $('#burger');
  let lastY = 0;
  const heroH = () => hero ? hero.offsetHeight - 80 : 0;
  const setDrawer = open => {
    drawer.classList.toggle('open', open); drawer.setAttribute('aria-hidden', !open);
    burger.setAttribute('aria-expanded', open); burger.setAttribute('aria-label', open ? '메뉴 닫기' : '메뉴 열기');
    document.body.style.overflow = open ? 'hidden' : '';
    hdr.classList.toggle('solid', open || scrollY > heroH());
  };
  burger.addEventListener('click', () => setDrawer(!drawer.classList.contains('open')));
  $$('a', drawer).forEach(a => a.addEventListener('click', () => setDrawer(false)));
  addEventListener('keydown', e => { if (e.key === 'Escape') setDrawer(false); });

  const hs = $('#hs');
  if (hs) {
    const slides = $$('[data-hs=slide]', hs), txts = $$('[data-hs=txt]', hs), dots = $$('[data-hs=dot]', hs), num = $('#hsNum');
    let hi = 0, ht = null;
    const show = i => {
      hi = i;
      slides.forEach((s, k) => s.classList.toggle('on', k === i));
      txts.forEach((t, k) => t.classList.toggle('on', k === i));
      dots.forEach((d, k) => { d.classList.toggle('on', k === i); d.classList.toggle('is-done', k < i); d.setAttribute('aria-current', k === i); const b = $('i', d); b.style.animation = 'none'; void b.offsetWidth; b.style.animation = ''; });
      if (num) num.textContent = `${String(i + 1).padStart(2, '0')} / ${String(slides.length).padStart(2, '0')}`;
      clearTimeout(ht); if (!reduce) ht = setTimeout(() => show((hi + 1) % slides.length), 6000);
    };
    dots.forEach((d, i) => d.addEventListener('click', () => show(i)));
    const hp = $('[data-hs=prev]', hs), hn = $('[data-hs=next]', hs);
    if (hp) hp.addEventListener('click', () => show((hi - 1 + slides.length) % slides.length));
    if (hn) hn.addEventListener('click', () => show((hi + 1) % slides.length));
    show(0);
  }

  const sayT = $('#sayT');
  let sayUpd = () => {};
  if (sayT) {
    sayT.innerHTML = sayT.textContent.split(' ').map(w => `<span class="w">${w}</span>`).join(' ');
    const words = $$('.w', sayT);
    sayUpd = () => {
      const r = sayT.getBoundingClientRect();
      const p = Math.min(1, Math.max(0, (innerHeight * .85 - r.top) / (innerHeight * .55)));
      const n = reduce ? words.length : Math.round(p * words.length);
      words.forEach((w, i) => w.classList.toggle('on', i < n));
    };
  }

  const method = $('#method');
  if (method) {
    const STEPS = [
      ['진단', '얼굴 비율과 좌우 균형, 저작근과 근막의 긴장도를 대표원장이 직접 분석합니다.'],
      ['이완', '습관과 자세로 굳어진 저작근·광대 주변·목 근막을 손기술로 섬세하게 이완합니다.'],
      ['정돈', '해부학적 구조를 따라 턱선과 얼굴 외곽 라인을 정돈하고, 순환의 흐름을 바로잡습니다.'],
      ['유지', '목·어깨 순환 관리와 맞춤 홈케어 가이드로 정돈된 라인이 오래 유지되도록 돕습니다.']
    ];
    const sBtns = $$('#steps button'), face = $('#face'), faceImgs = $$('img', face), stepT = $('#stepT'), stepD = $('#stepD'), copy = $('#stepCopy');
    let si = 0, timer = null, inView = false, manual = false;
    const DUR = 5000; method.style.setProperty('--dur', DUR + 'ms');
    const schedule = () => { clearTimeout(timer); if (reduce) { method.classList.add('paused'); return; } if (inView && !manual) timer = setTimeout(() => setStep((si + 1) % 4), DUR); };
    const setStep = i => {
      si = i;
      sBtns.forEach((b, k) => { b.setAttribute('aria-selected', k === i); b.tabIndex = k === i ? 0 : -1; b.classList.toggle('is-done', k < i); const bar = $('[data-bar]', b); bar.style.animation = 'none'; void bar.offsetWidth; bar.style.animation = ''; });
      faceImgs.forEach((im, k) => im.classList.toggle('on', k === i)); stepT.textContent = STEPS[i][0]; stepD.textContent = STEPS[i][1];
      copy.classList.remove('animate-swap'); void copy.offsetWidth; copy.classList.add('animate-swap');
      schedule();
    };
    sBtns.forEach((b, i) => {
      b.addEventListener('click', () => { manual = true; method.classList.add('paused'); setStep(i); });
      b.addEventListener('keydown', e => { const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0; if (!d) return; manual = true; method.classList.add('paused'); const n = (i + d + 4) % 4; setStep(n); sBtns[n].focus(); });
    });
    io(method, ([e]) => { inView = e.isIntersecting; method.classList.toggle('paused', !inView || manual); if (inView) setStep(si); else clearTimeout(timer); }, { threshold: .35 });
  }

  io($('#dirPhoto'), ([e], o) => { if (e.isIntersecting) { e.target.classList.add('in'); o.disconnect(); } }, { threshold: .3 });

  const eqTabs = $$('#eqTabs [role=tab]');
  if (eqTabs.length) {
    const EQ = [
      { img: 'assets/eq-lpg.webp', w: 530, h: 852, brand: 'LPG® · FRANCE', name: 'LPG® 알리안스', alt: 'LPG 알리안스 장비',
        one: '롤러와 음압으로 피부와 피하 조직을 부드럽게 자극해, 뭉친 조직을 풀고 순환을 돕는 엔더몰로지 장비입니다.',
        facts: [['방식', '롤러 + 음압(흡입)을 이용한 기계적 자극, 엔더몰로지'], ['관리 부위', '바디 라인, 셀룰라이트, 얼굴 탄력'], ['이런 분께', '붓기와 뭉침이 잦고 바디 라인이 고민인 분']] },
      { img: 'assets/eq-thermawave.webp', w: 228, h: 802, brand: 'LPHYSIO · WELLNESS DEVICE', name: '써마웨이브™', alt: '써마웨이브 장비',
        one: '따뜻한 열감을 이용해 얼굴과 바디의 라인, 탄력을 함께 관리하는 장비입니다.',
        facts: [['방식', '열감을 이용한 관리'], ['관리 부위', '얼굴 라인, 바디 라인'], ['이런 분께', '탄력 저하와 처짐이 고민인 분']] },
      { img: 'assets/eq-zionic.webp', w: 1027, h: 1000, brand: 'TERMOSALUD · SPAIN', name: '자이오닉', alt: '자이오닉 핸드피스',
        one: '깊게 회전하는 마사지와 고주파 열을 동시에 전달하는 바디 컨투어링 장비입니다.',
        facts: [['방식', '회전 마사지(MARP) + 470kHz 모노폴라 고주파'], ['관리 부위', '복부, 허벅지, 엉덩이 등 바디'], ['이런 분께', '셀룰라이트, 붓기, 처진 바디 라인이 고민인 분']] }
    ];
    const eqImg = $('#eqImg'), eqText = $('#eqText');
    const setEq = i => {
      const d = EQ[i];
      eqTabs.forEach((t, k) => { t.setAttribute('aria-selected', k === i); t.tabIndex = k === i ? 0 : -1; });
      eqImg.style.animation = 'none'; void eqImg.offsetWidth; eqImg.style.animation = '';
      eqImg.src = d.img; eqImg.width = d.w; eqImg.height = d.h; eqImg.alt = d.alt;
      $('#eqBrand').textContent = d.brand; $('#eqName').textContent = d.name; $('#eqOne').textContent = d.one;
      $('#eqFacts').innerHTML = d.facts.map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('');
      eqText.classList.remove('animate-swap'); void eqText.offsetWidth; eqText.classList.add('animate-swap');
    };
    eqTabs.forEach((t, i) => {
      t.addEventListener('click', () => setEq(i));
      t.addEventListener('keydown', e => { const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0; if (!d) return; const n = (i + d + EQ.length) % EQ.length; eqManual = true; ei = n; setEq(n); eqTabs[n].focus(); });
    });
    const start = Math.max(0, ['lpg', 'thermawave', 'zionic'].indexOf(location.hash.slice(1)));
    setEq(start);
    let ei = start, eqManual = false, eqVis = false, eqT = null;
    const eqNext = () => { clearTimeout(eqT); if (reduce || eqManual || !eqVis) return; eqT = setTimeout(() => { ei = (ei + 1) % EQ.length; setEq(ei); eqNext(); }, 5000); };
    eqTabs.forEach((t, i) => t.addEventListener('click', () => { eqManual = true; ei = i; clearTimeout(eqT); }));
    io($('#eqPanel'), ([e]) => { eqVis = e.isIntersecting; eqNext(); }, { threshold: .4 });
  }

  const eqc = $('#eqCarousel');
  if (eqc) {
    const sl = $$('[data-eqs]', eqc), dt = $$('[data-eqd]', eqc), tb = $$('[data-eqt]', eqc), n = sl.length;
    let ci = 0, ct = null, cVis = false, cManual = false;
    const set = i => {
      ci = (i + n) % n;
      sl.forEach((el, k) => { const d = (k - ci + n) % n; el.dataset.pos = d === 0 ? 'c' : d === 1 ? 'r' : 'l'; el.setAttribute('aria-hidden', d !== 0); });
      dt.forEach((el, k) => el.classList.toggle('hidden', k !== ci));
      tb.forEach((el, k) => el.setAttribute('aria-selected', k === ci));
      clearTimeout(ct); if (!reduce && cVis && !cManual) ct = setTimeout(() => set(ci + 1), 5000);
    };
    const user = i => { cManual = true; set(i); };
    $$('[data-eqnav]', eqc).forEach(b => b.addEventListener('click', () => user(ci + +b.dataset.eqnav)));
    tb.forEach((b, i) => b.addEventListener('click', () => user(i)));
    sl.forEach((el, i) => el.addEventListener('click', () => { if (el.dataset.pos !== 'c') user(i); }));
    let sx = null;
    const tr = $('#eqTrack');
    tr.addEventListener('touchstart', e => { sx = e.touches[0].clientX; }, { passive: true });
    tr.addEventListener('touchend', e => { if (sx === null) return; const dx = e.changedTouches[0].clientX - sx; if (Math.abs(dx) > 40) user(ci + (dx < 0 ? 1 : -1)); sx = null; });
    eqc.addEventListener('keydown', e => { if (e.key === 'ArrowRight') user(ci + 1); else if (e.key === 'ArrowLeft') user(ci - 1); });
    const start = Math.max(0, ['lpg', 'thermawave', 'zionic'].indexOf(location.hash.slice(1)));
    io(eqc, ([e]) => { cVis = e.isIntersecting; set(ci); }, { threshold: .3 });
    set(start);
  }

  const cv = $('#cv');
  if (cv) {
    $('#cvOpen').addEventListener('click', () => { if (cv.showModal) cv.showModal(); else cv.setAttribute('open', ''); });
    $('#cvClose').addEventListener('click', () => cv.close ? cv.close() : cv.removeAttribute('open'));
    cv.addEventListener('click', e => { if (e.target === cv) cv.close(); });
  }

  const dragScroll = el => {
    if (!el) return;
    let d = null;
    el.addEventListener('pointerdown', e => { if (e.pointerType !== 'mouse' || e.target.closest('a, button, [data-ba]')) return; d = { x: e.clientX, s: el.scrollLeft }; el.style.scrollSnapType = 'none'; });
    addEventListener('pointermove', e => { if (d) el.scrollLeft = d.s - (e.clientX - d.x); });
    addEventListener('pointerup', () => { if (!d) return; d = null; el.style.scrollSnapType = ''; });
  };
  dragScroll($('#rvTrack'));

  const gal = $('#gal');
  if (gal) {
    const slides = $$('[data-slide]', gal), dots = $$('[data-gal-dot]', gal);
    let gi = 0, gt = null, gVis = false;
    const go = i => {
      gi = (i + slides.length) % slides.length;
      slides.forEach((sl, k) => { sl.classList.toggle('on', k === gi); sl.setAttribute('aria-hidden', k !== gi); });
      dots.forEach((d, k) => d.classList.toggle('on', k === gi));
      clearTimeout(gt); if (!reduce && gVis) gt = setTimeout(() => go(gi + 1), 4500);
    };
    $('[data-gal=prev]', gal).addEventListener('click', () => go(gi - 1));
    $('[data-gal=next]', gal).addEventListener('click', () => go(gi + 1));
    dots.forEach((d, i) => d.addEventListener('click', () => go(i)));
    let sx = null;
    gal.addEventListener('touchstart', e => { sx = e.touches[0].clientX; }, { passive: true });
    gal.addEventListener('touchend', e => { if (sx === null) return; const dx = e.changedTouches[0].clientX - sx; if (Math.abs(dx) > 40) go(gi + (dx < 0 ? 1 : -1)); sx = null; });
    io(gal, ([e]) => { gVis = e.isIntersecting; go(gi); }, { threshold: .3 });
  }

  const toTop = $('#toTop');
  if (toTop) toTop.addEventListener('click', () => window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' }));

  $$('[data-rv]').forEach(c => { const b = $('[data-rv-body]', c), m = $('[data-rv-more]', c); if (b && m && b.scrollHeight > b.clientHeight + 4) { m.hidden = false; m.addEventListener('click', () => { const o = c.classList.toggle('open'); m.textContent = o ? '접기' : '더보기'; }); } });
  io($('#kw'), ([e], o) => { if (e.isIntersecting) { e.target.classList.add('in'); o.disconnect(); } }, { threshold: .4 });

  const vids = $$('#careRow video');
  if (!reduce) {
    vids.forEach(v => io(v, ([e]) => { if (e.isIntersecting) { v.preload = 'auto'; v.play().catch(() => {}); } else v.pause(); }, { threshold: .4 }));
  } else vids.forEach(v => v.controls = true);

  $$('[data-ba]').forEach(ba => { const r = $('input', ba); r.addEventListener('input', () => ba.style.setProperty('--p', r.value + '%')); });


  const cImg = $('#clinicImg');
  const cUpd = () => {
    if (!cImg || reduce) return;
    const r = cImg.closest('section').getBoundingClientRect();
    if (r.bottom < 0 || r.top > innerHeight) return;
    const p = (r.top + r.height / 2 - innerHeight / 2) / innerHeight;
    cImg.style.transform = `translateY(${(-8 + p * 8).toFixed(2)}%)`;
  };

  const mcta = $('#mcta'); let pastHero = !hero, inResv = false;
  const mUpd = () => mcta && mcta.classList.toggle('show', pastHero && !inResv);
  io(hero, ([e]) => { pastHero = !e.isIntersecting; mUpd(); }, { threshold: .1 });
  io($('#reserve'), ([e]) => { inResv = e.isIntersecting; mUpd(); }, { threshold: .2 });
  mUpd();

  const onScroll = () => {
    const y = scrollY;
    hdr.classList.toggle('solid', y > heroH() || drawer.classList.contains('open'));
    hdr.classList.toggle('hide', y > lastY && y > 400 && !drawer.classList.contains('open'));
    lastY = y; sayUpd(); cUpd();
  };
  addEventListener('scroll', () => requestAnimationFrame(onScroll), { passive: true });
  onScroll();

  const today = (() => { const d = new Date(Date.now() + 9 * 3600e3); return d.toISOString().slice(0, 10); })();
  $$('[data-ev-end]').forEach(b => {
    const st = b.dataset.evStart && today < b.dataset.evStart ? 'soon' : today > b.dataset.evEnd ? 'end' : 'on';
    b.dataset.st = st;
    b.textContent = { soon: '예정', on: '진행 중', end: '종료' }[st];
    b.classList.add('on');
  });

  const tabs = $$('[data-news-tab]');
  tabs.forEach(t => t.addEventListener('click', () => {
    const v = t.dataset.newsTab;
    tabs.forEach(x => x.setAttribute('aria-pressed', x === t ? 'true' : 'false'));
    let n = 0;
    $$('[data-news-grid] > [data-cat]').forEach(c => { const show = !v || c.dataset.cat === v; c.hidden = !show; n += show; });
    const empty = $('[data-news-empty]');
    if (empty) empty.hidden = n > 0;
  }));

  const cm = $('#comments');
  if (cm) (async () => {
    const post = cm.dataset.post;
    const list = $('[data-cm-list]', cm), empty = $('[data-cm-empty]', cm), count = $('[data-cm-count]', cm);
    const form = $('[data-cm-form]', cm), msg = $('[data-cm-msg]', cm);
    const day = s => (s || '').slice(0, 10).replace(/-/g, '.');
    const el = (tag, cls, text) => { const n = document.createElement(tag); n.className = cls; if (text != null) n.textContent = text; return n; };
    const render = items => {
      list.replaceChildren(...items.map(c => {
        const li = el('li', 'rounded-xl bg-white border border-line p-5');
        const head = el('p', 'flex justify-between gap-3 text-[13px] text-sub');
        head.append(el('b', 'font-semibold text-text', c.name), el('span', 'tabular-nums', day(c.created_at)));
        li.append(head, el('p', 'mt-2 text-[15px] leading-[1.75] whitespace-pre-line break-words', c.body));
        if (c.reply) {
          const r = el('div', 'mt-4 rounded-lg bg-mist px-4 py-3 text-[14px] leading-[1.7]');
          r.append(el('p', 'text-[12px] font-semibold text-bronze', '아르쎄 원장 답글'), el('p', 'mt-1 whitespace-pre-line break-words', c.reply));
          li.append(r);
        }
        return li;
      }));
      count.textContent = items.length ? items.length : '';
      empty.hidden = items.length > 0;
    };
    try {
      const r = await fetch('/api/comments?post=' + encodeURIComponent(post), { headers: { accept: 'application/json' } });
      if (!r.ok || !(r.headers.get('content-type') || '').includes('json')) return;
      render((await r.json()).comments || []);
    } catch { return; }
    cm.hidden = false;
    const opened = Date.now();
    form.addEventListener('submit', async e => {
      e.preventDefault();
      const name = form.elements.name.value.trim(), body = form.elements.body.value.trim();
      if (!name || !body) { msg.textContent = '닉네임과 댓글을 입력해 주세요.'; return; }
      const btn = $('button[type=submit]', form);
      btn.disabled = true; msg.textContent = '보내는 중…';
      try {
        const r = await fetch('/api/comments', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ post, name, body, website: form.elements.website.value, elapsed: Date.now() - opened }) });
        const d = await r.json().catch(() => ({}));
        if (r.ok) { form.reset(); msg.textContent = '댓글이 등록되었습니다. 원장님 확인 후 공개됩니다.'; }
        else msg.textContent = d.message || '잠시 후 다시 시도해 주세요.';
      } catch { msg.textContent = '잠시 후 다시 시도해 주세요.'; }
      btn.disabled = false;
    });
  })();
})();
