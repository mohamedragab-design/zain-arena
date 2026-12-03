(function () {
  var URL_ = 'https://ggfszanqfmipjusvmyta.supabase.co';
  var KEY = 'sb_publishable_e9vphZwluitGN0wxdQkEGQ_d9tN4Ikg';
  var SITE = /zain-?arena/i.test(location.hostname + location.pathname) ? 'zain' : 'portfolio';
  var H = { apikey: KEY, 'Content-Type': 'application/json' };
  var WA = '201154871814';
  var ICON = '<svg viewBox="0 0 32 32" width="22" height="22" aria-hidden="true" fill="currentColor"><path d="M16.04 3C9.4 3 4 8.4 4 15.04c0 2.12.55 4.19 1.6 6.02L4 29l8.13-1.55a12 12 0 0 0 3.9.65h.01C22.68 28.1 28.08 22.7 28.08 16.06 28.08 8.4 22.68 3 16.04 3zm0 22.9h-.01a9.9 9.9 0 0 1-3.5-.65l-.25-.1-4.82.92.93-4.7-.16-.26a9.86 9.86 0 0 1-1.51-5.27c0-5.46 4.45-9.9 9.92-9.9 2.65 0 5.14 1.03 7.01 2.9a9.84 9.84 0 0 1 2.9 7.01c0 5.47-4.45 9.9-9.9 9.9zm5.44-7.4c-.3-.15-1.77-.87-2.04-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.17-.17.2-.35.22-.65.07-.3-.15-1.26-.46-2.4-1.48-.89-.79-1.49-1.77-1.66-2.07-.17-.3-.02-.46.13-.61.14-.14.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.02-.52-.07-.15-.67-1.62-.92-2.22-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.06 2.87 1.21 3.07.15.2 2.09 3.2 5.07 4.49.71.31 1.26.49 1.69.63.71.22 1.36.19 1.87.12.57-.09 1.77-.72 2.02-1.42.25-.7.25-1.3.17-1.42-.07-.12-.27-.2-.57-.35z"/></svg>';

  function lang() { return SITE === 'zain' ? 'ar' : (localStorage.getItem('mr-lang') || 'en'); }
  var T = {
    en: {
      h: 'Get in touch',
      p: 'WhatsApp is the fastest way to reach me. Tap the button and tell me what you need.',
      b: 'Message me on WhatsApp',
      pre: 'Hello Mohamed, I came from your website and would like to talk.',
      v: 'Visits'
    },
    ar: {
      h: SITE === 'zain' ? 'تواصل مع ZAIN ARENA' : 'تواصل معي',
      p: SITE === 'zain' ? 'عندك سؤال أو اقتراح أو عايز تعلن معانا؟ ابعتلنا رسالة على واتساب وهنرد عليك في أسرع وقت.' : 'أسرع طريقة تكلمني بيها هي واتساب. دوس على الزرار وقولي محتاج إيه.',
      b: SITE === 'zain' ? 'ابعتلنا على واتساب' : 'كلمني على واتساب',
      pre: SITE === 'zain' ? 'مرحبا، جاي من موقع ZAIN ARENA وحابب أتكلم معاكم.' : 'مرحبا محمد، شفت الموقع وحابب أتكلم معاك.',
      v: 'عدد الزيارات'
    }
  };

  function rpc(count) {
    return fetch(URL_ + '/rest/v1/rpc/hit', { method: 'POST', headers: H, body: JSON.stringify({ p_site: SITE, p_count: count }) })
      .then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; });
  }

  function build() {
    var t = T[lang()], rtl = lang() === 'ar';
    var s = document.getElementById('be-contact');
    if (!s) {
      s = document.createElement('section'); s.id = 'be-contact'; s.className = 'be-' + SITE;
      var f = document.querySelector('footer');
      if (f) f.parentNode.insertBefore(s, f); else document.body.appendChild(s);
    }
    s.style.position = 'relative'; s.style.zIndex = '1';
    var keep = s.getAttribute('data-l') === lang() ? s.querySelector('.be-count') : null;
    var count = keep ? keep.textContent : '';
    s.setAttribute('data-l', lang()); s.setAttribute('dir', rtl ? 'rtl' : 'ltr');
    s.innerHTML = '<div class="be-box"><h2>' + t.h + '</h2>' +
      '<p style="margin:0 0 24px;opacity:.85;font-size:17px;line-height:1.6">' + t.p + '</p>' +
      '<a class="be-wa" href="https://wa.me/' + WA + '?text=' + encodeURIComponent(t.pre) + '" target="_blank" rel="noopener" ' +
      'style="display:inline-flex;align-items:center;gap:12px;min-height:58px;padding:0 28px;border-radius:99px;background:#25d366;color:#04240f;font-weight:700;font-size:17px;text-decoration:none;cursor:pointer;box-shadow:0 14px 34px -14px rgba(37,211,102,.85)">' +
      ICON + '<span>' + t.b + '</span></a>' +
      '<p class="be-visits">' + t.v + ': <b class="be-count">' + count + '</b></p></div>';
    if (window.__beCount != null) s.querySelector('.be-count').textContent = window.__beCount;
  }

  function init() {
    build();
    var app = document.getElementById('app');
    if (app) new MutationObserver(function () {
      if (document.getElementById('be-contact').getAttribute('data-l') !== lang()) build();
    }).observe(app, { childList: true });
    var seen = sessionStorage.getItem('be-seen');
    rpc(!seen).then(function (n) {
      if (!seen) sessionStorage.setItem('be-seen', '1');
      if (n != null) { window.__beCount = Number(n).toLocaleString(); var c = document.querySelector('#be-contact .be-count'); if (c) c.textContent = window.__beCount; }
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
