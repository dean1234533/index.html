(function () {
  var CONSENT_KEY = 'db_workouts_cookie_consent';
  var ATTRIBUTION_KEY = 'db_workouts_visit_source';
  var analyticsLoaded = false;
  var savedForms = new WeakSet();
  var campaignKeys = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term'];

  function getConsent() {
    try { return localStorage.getItem(CONSENT_KEY); } catch (e) { return null; }
  }

  function setConsent(val) {
    try { localStorage.setItem(CONSENT_KEY, val); } catch (e) {}
  }

  function campaignValue(value) {
    return typeof value === 'string' && /^[a-zA-Z0-9._-]{1,80}$/.test(value) ? value : '';
  }

  function visitSource() {
    var params = new URLSearchParams(location.search);
    var current = {};
    campaignKeys.forEach(function (key) {
      var value = campaignValue(params.get(key));
      if (value) current[key] = value;
    });
    // Remember a campaign across pages only after analytics consent.
    if (getConsent() === 'accepted') {
      try {
        if (current.utm_source) sessionStorage.setItem(ATTRIBUTION_KEY, JSON.stringify(current));
        else {
          var remembered = JSON.parse(sessionStorage.getItem(ATTRIBUTION_KEY) || '{}');
          campaignKeys.forEach(function (key) {
            var value = campaignValue(remembered[key]);
            if (value) current[key] = value;
          });
        }
      } catch (e) {}
    }
    return current;
  }

  function sourceUrl() {
    var url = new URL(location.origin + location.pathname);
    var source = visitSource();
    campaignKeys.forEach(function (key) {
      if (source[key]) url.searchParams.set(key, source[key]);
    });
    // Names, emails, phone numbers, referral names and other URL values stay out.
    return url.href;
  }

  function sourceNote() {
    var source = visitSource();
    var fields = ['Website page: ' + location.pathname];
    campaignKeys.forEach(function (key) {
      if (source[key]) fields.push(key + ': ' + source[key]);
    });
    return fields.join('; ');
  }

  function track(name, details) {
    if (getConsent() !== 'accepted' || !analyticsLoaded || typeof window.gtag !== 'function') return;
    var source = visitSource();
    var params = {
      page_path: location.pathname,
      lead_source: source.utm_source || 'unattributed',
      lead_medium: source.utm_medium || '',
      lead_campaign: source.utm_campaign || '',
      lead_content: source.utm_content || '',
      transport_type: 'beacon'
    };
    Object.keys(details || {}).forEach(function (key) { params[key] = details[key]; });
    window.gtag('event', name, params);
  }

  // Called by forms only after the server confirms the enquiry was saved.
  window.dbwLeadTracking = {
    sourceUrl: sourceUrl,
    sourceNote: sourceNote,
    saved: function (form, kind) {
      if (!form || savedForms.has(form)) return;
      savedForms.add(form);
      track(kind === 'guide' ? 'free_guide_request' : 'generate_lead', {
        form_id: form.id || 'leadForm',
        lead_type: kind === 'massage' ? 'massage' : kind === 'online' ? 'online_training' : kind === 'guide' ? 'guide' : 'consultation'
      });
    }
  };

  // Contact clicks measure intent; they never count as a submitted enquiry or booking.
  document.addEventListener('click', function (event) {
    var link = event.target.closest && event.target.closest('a[href]');
    if (!link) return;
    var url;
    try { url = new URL(link.href, location.href); } catch (e) { return; }
    var method = url.protocol === 'tel:' ? 'phone' : url.protocol === 'mailto:' ? 'email' :
      /^(wa\.me|api\.whatsapp\.com)$/.test(url.hostname) ? 'whatsapp' : '';
    if (method) track('contact_click', { contact_method: method });
    else if (url.origin === location.origin && /^\/contact(?:\.html)?\/?$/.test(url.pathname)) {
      track('consultation_click', { contact_method: 'form' });
    }
  });

  // Analytics is not needed to render the page, so wait for the first interaction (or a long idle
  // fallback) before downloading Google Analytics and Clarity. Keeps ~200 KB of JS off the load path.
  var analyticsScheduled = false;
  function loadAnalytics() {
    if (analyticsLoaded || analyticsScheduled || getConsent() !== 'accepted') return;
    analyticsScheduled = true;
    var events = ['pointerdown', 'keydown', 'scroll', 'touchstart'];
    var fired = false;
    function go() {
      if (fired) return;
      fired = true;
      events.forEach(function (e) { window.removeEventListener(e, go, true); });
      loadAnalyticsNow();
    }
    events.forEach(function (e) { window.addEventListener(e, go, { capture: true, passive: true, once: true }); });
    function arm() { setTimeout(go, 8000); }
    if (document.readyState === 'complete') arm(); else window.addEventListener('load', arm, { once: true });
  }

  function loadAnalyticsNow() {
    if (analyticsLoaded || getConsent() !== 'accepted') return;
    // Never record local previews (localhost) in Google Analytics or Clarity
    if (/^(localhost|127\.0\.0\.1|\[::1\]|.*\.local)$/.test(location.hostname)) return;
    analyticsLoaded = true;
    visitSource();
    // GA4 is loaded directly. The two Tag Manager containers that used to load here were removed:
    // GTM-WP7SGHH5 had no tags, and GTM-NTB5TFMH only re-sent the same GA4 events to G-SF5QQJNM9T, counting every visit twice.
    // GA4: one property (G-3WDZBM8JJ7, also used by the tools hub). The old second property
    // G-SF5QQJNM9T was removed so each visit is sent once.
    var s2 = document.createElement('script');
    s2.async = true;
    s2.src = 'https://www.googletagmanager.com/gtag/js?id=G-3WDZBM8JJ7';
    document.head.appendChild(s2);
    window.dataLayer = window.dataLayer || [];
    function gtag() { window.dataLayer.push(arguments); }
    window.gtag = gtag;
    gtag('js', new Date());
    var referrer = '';
    try { if (document.referrer) referrer = new URL(document.referrer).origin + '/'; } catch (e) {}
    gtag('config', 'G-3WDZBM8JJ7', { page_location: sourceUrl(), page_referrer: referrer });

    // Microsoft Clarity
    (function (c, l, a, r, i, t, y) {
      c[a] = c[a] || function () { (c[a].q = c[a].q || []).push(arguments); };
      t = l.createElement(r); t.async = 1; t.src = 'https://www.clarity.ms/tag/' + i;
      y = l.getElementsByTagName(r)[0]; y.parentNode.insertBefore(t, y);
    })(window, document, 'clarity', 'script', 'xfnkie9bk6');
  }

  function showBanner() {
    var style = document.createElement('style');
    style.textContent = '#dbw-cookie-banner{position:fixed;bottom:0;left:0;right:0;z-index:99999;background:#18181b;border-top:1px solid #3f3f46;padding:14px 20px;display:flex;flex-wrap:wrap;align-items:center;gap:10px;justify-content:space-between;font-family:inherit}#dbw-cookie-banner p{margin:0;color:#d4d4d8;font-size:13px;max-width:680px;line-height:1.5}#dbw-cookie-banner a{color:#ff5a6e;display:inline-flex;align-items:center;min-height:24px}#dbw-cookie-btns{display:flex;gap:8px;flex-shrink:0}#dbw-cookie-decline{padding:7px 14px;border-radius:6px;border:1px solid #71717a;background:transparent;color:#d4d4d8;font-size:13px;cursor:pointer}#dbw-cookie-accept{padding:7px 14px;border-radius:6px;border:none;background:#B30018;color:#fff;font-size:13px;font-weight:600;cursor:pointer}';
    document.head.appendChild(style);

    var banner = document.createElement('div');
    banner.id = 'dbw-cookie-banner';
    banner.setAttribute('role', 'dialog');
    banner.setAttribute('aria-label', 'Cookie consent');
    banner.innerHTML = '<p>We use analytics cookies (Google Analytics &amp; Microsoft Clarity) to improve this site. No analytics run unless you accept, and your choice is saved on your device. <a href="/privacy-policy" target="_blank" rel="noopener" aria-label="Read the privacy policy">Privacy Policy</a></p><div id="dbw-cookie-btns"><button id="dbw-cookie-decline" aria-label="Decline analytics cookies">Decline</button><button id="dbw-cookie-accept" aria-label="Accept analytics cookies">Accept</button></div>';
    document.body.appendChild(banner);

    function dismissBanner() {
      var fab = document.querySelector('.db-wa-fab');
      if (fab) fab.style.bottom = '';
      banner.remove();
    }

    // push FAB above the banner
    requestAnimationFrame(function() {
      var fab = document.querySelector('.db-wa-fab');
      if (fab) {
        var bannerH = banner.offsetHeight || 70;
        fab.style.bottom = (bannerH + 12) + 'px';
      }
    });

    document.getElementById('dbw-cookie-accept').addEventListener('click', function () {
      setConsent('accepted');
      dismissBanner();
      loadAnalytics();
    });

    document.getElementById('dbw-cookie-decline').addEventListener('click', function () {
      setConsent('declined');
      try { sessionStorage.removeItem(ATTRIBUTION_KEY); } catch (e) {}
      dismissBanner();
    });
  }

  var consent = getConsent();
  if (consent === 'accepted') {
    loadAnalytics();
  } else if (!consent) {
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', showBanner);
    } else {
      showBanner();
    }
  }
})();
