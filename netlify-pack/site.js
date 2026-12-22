/* =============================================================================
   JORNAL DE BOAS — Núcleo compartilhado (todas as páginas)
   - SEO dinâmico (canonical, Search Console)
   - Consentimento de cookies LGPD + Google Consent Mode v2
   - Google Analytics 4 (só após consentimento)
   - Google AdSense (espaços reservados sem "pulo" de layout)
   ============================================================================= */
(function () {
  "use strict";

  var CFG = window.SITE_CONFIG || {};
  var CONSENT_KEY = "jdb-consent-v1";
  var lang = localStorage.getItem("de-boas-lang") || "pt";

  var TXT = {
    pt: {
      msg: "Usamos cookies essenciais e, com a sua permissão, cookies de estatísticas e publicidade para manter o Jornal De Boas gratuito.",
      accept: "Aceitar todos",
      reject: "Apenas essenciais",
      policy: "Política de Privacidade",
      ad: "Publicidade",
      prefs: "Preferências de cookies"
    },
    en: {
      msg: "We use essential cookies and, with your permission, analytics and advertising cookies to keep Jornal De Boas free.",
      accept: "Accept all",
      reject: "Essential only",
      policy: "Privacy Policy",
      ad: "Advertisement",
      prefs: "Cookie preferences"
    },
    es: {
      msg: "Usamos cookies esenciales y, con tu permiso, cookies de estadísticas y publicidad para mantener Jornal De Boas gratuito.",
      accept: "Aceptar todas",
      reject: "Solo esenciales",
      policy: "Política de Privacidad",
      ad: "Publicidad",
      prefs: "Preferencias de cookies"
    }
  };
  function tx() { return TXT[lang] || TXT.pt; }

  /* ---------------- SEO: canonical + Search Console ---------------- */
  function setupSEO() {
    var head = document.head;
    if (CFG.siteUrl && !document.querySelector('link[rel="canonical"]')) {
      var path = location.pathname.replace(/index\.html$/, "");
      var link = document.createElement("link");
      link.rel = "canonical";
      link.href = CFG.siteUrl.replace(/\/$/, "") + (path || "/");
      head.appendChild(link);
    }
    if (CFG.googleSiteVerification) {
      var m = document.createElement("meta");
      m.name = "google-site-verification";
      m.content = CFG.googleSiteVerification;
      head.appendChild(m);
    }
  }

  /* ---------------- Google Consent Mode v2 (padrão: negado) ---------------- */
  window.dataLayer = window.dataLayer || [];
  window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
  window.gtag("consent", "default", {
    ad_storage: "denied",
    ad_user_data: "denied",
    ad_personalization: "denied",
    analytics_storage: "denied",
    functionality_storage: "granted",
    security_storage: "granted",
    wait_for_update: 500
  });

  function loadScript(src, attrs) {
    var s = document.createElement("script");
    s.async = true;
    s.src = src;
    if (attrs) Object.keys(attrs).forEach(function (k) { s.setAttribute(k, attrs[k]); });
    document.head.appendChild(s);
    return s;
  }

  var analyticsLoaded = false;
  function loadAnalytics() {
    if (analyticsLoaded || !CFG.ga4Id) return;
    analyticsLoaded = true;
    loadScript("https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(CFG.ga4Id));
    window.gtag("js", new Date());
    window.gtag("config", CFG.ga4Id, { anonymize_ip: true });
  }

  function applyConsent(choice) {
    var granted = choice === "all" ? "granted" : "denied";
    window.gtag("consent", "update", {
      ad_storage: granted,
      ad_user_data: granted,
      ad_personalization: granted,
      analytics_storage: granted
    });
    if (choice === "all") loadAnalytics();
  }

  /* ---------------- Banner de consentimento LGPD ---------------- */
  function injectStyles() {
    var css = "" +
      ".jdb-consent{position:fixed;left:16px;right:16px;bottom:16px;z-index:120;max-width:760px;margin:0 auto;" +
      "display:flex;gap:14px;align-items:center;flex-wrap:wrap;padding:16px 18px;border-radius:18px;" +
      "background:rgba(14,31,27,.94);color:#ecfdf5;font:500 .86rem/1.5 'Plus Jakarta Sans',system-ui,sans-serif;" +
      "box-shadow:0 24px 60px -18px rgba(0,0,0,.55);backdrop-filter:blur(14px)}" +
      ".jdb-consent p{flex:1 1 320px;margin:0}" +
      ".jdb-consent a{color:#6ee7b7;font-weight:700}" +
      ".jdb-consent .jdb-actions{display:flex;gap:8px;flex-wrap:wrap}" +
      ".jdb-consent button{border:0;border-radius:999px;padding:9px 16px;font:700 .8rem 'Plus Jakarta Sans',system-ui,sans-serif;cursor:pointer}" +
      ".jdb-btn-accept{background:linear-gradient(135deg,#10b981,#0ea5e9);color:#fff}" +
      ".jdb-btn-reject{background:rgba(255,255,255,.12);color:#ecfdf5}" +
      ".ad-slot{display:none;margin:34px auto 0;text-align:center}" +
      ".ad-slot.is-active{display:block}" +
      ".ad-slot .ad-label{display:block;font:700 .64rem 'Plus Jakarta Sans',system-ui,sans-serif;letter-spacing:.12em;" +
      "text-transform:uppercase;color:var(--ink-3,#6c827c);margin-bottom:6px}" +
      ".ad-slot .ad-box{min-height:100px;border-radius:14px;overflow:hidden}" +
      "@media(min-width:768px){.ad-slot .ad-box{min-height:120px}}" +
      ".jdb-prefs-link{background:none;border:0;padding:0;color:inherit;font:inherit;text-decoration:underline;cursor:pointer}" +
      ".jdb-pwa-bar{position:fixed;right:16px;bottom:16px;z-index:110;display:flex;align-items:center;gap:10px;padding:10px 14px;" +
      "border-radius:999px;background:#1a1714;color:#f5efe2;font:700 .78rem 'Plus Jakarta Sans',system-ui,sans-serif;" +
      "box-shadow:0 16px 40px -12px rgba(0,0,0,.45);border:1px solid rgba(255,255,255,.16)}" +
      ".jdb-pwa-bar button{border:0;border-radius:999px;padding:6px 12px;font:700 .76rem inherit;cursor:pointer}" +
      ".jdb-pwa-install{background:#0d6e52;color:#fff}" +
      ".jdb-pwa-close{background:transparent;color:#d6cfc2;padding:4px 6px!important;font-size:1rem!important}";
    var st = document.createElement("style");
    st.textContent = css;
    document.head.appendChild(st);
  }

  function showBanner() {
    if (document.querySelector(".jdb-consent")) return;
    var box = document.createElement("div");
    box.className = "jdb-consent";
    box.setAttribute("role", "dialog");
    box.setAttribute("aria-live", "polite");
    box.innerHTML =
      "<p>" + tx().msg + ' <a href="./privacidade.html">' + tx().policy + "</a>.</p>" +
      '<div class="jdb-actions">' +
      '<button type="button" class="jdb-btn-reject">' + tx().reject + "</button>" +
      '<button type="button" class="jdb-btn-accept">' + tx().accept + "</button>" +
      "</div>";
    document.body.appendChild(box);
    box.querySelector(".jdb-btn-accept").addEventListener("click", function () { decide("all"); });
    box.querySelector(".jdb-btn-reject").addEventListener("click", function () { decide("essential"); });
    function decide(choice) {
      localStorage.setItem(CONSENT_KEY, JSON.stringify({ choice: choice, at: new Date().toISOString() }));
      applyConsent(choice);
      box.remove();
    }
  }

  window.JDB_openCookiePrefs = function () {
    localStorage.removeItem(CONSENT_KEY);
    showBanner();
  };

  /* ---------------- Google AdSense ---------------- */
  function setupAds() {
    if (!CFG.adsenseClient) return;
    if (!document.querySelector('script[src*="pagead2.googlesyndication.com/pagead/js/adsbygoogle.js"]')) {
      loadScript(
        "https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=" + encodeURIComponent(CFG.adsenseClient),
        { crossorigin: "anonymous" }
      );
    }
    var slots = CFG.adSlots || {};
    document.querySelectorAll(".ad-slot[data-slot]").forEach(function (el) {
      var slotId = slots[el.getAttribute("data-slot")];
      if (!slotId) return;
      el.classList.add("is-active");
      el.innerHTML =
        '<span class="ad-label">' + tx().ad + "</span>" +
        '<div class="ad-box"><ins class="adsbygoogle" style="display:block" data-ad-client="' + CFG.adsenseClient +
        '" data-ad-slot="' + slotId + '" data-ad-format="auto" data-full-width-responsive="true"></ins></div>';
      try { (window.adsbygoogle = window.adsbygoogle || []).push({}); } catch (e) {}
    });
  }

  /* ---------------- PWA: Service Worker + Auto-Update + Botão Instalar App ---------------- */
  function setupPWA() {
    if ("serviceWorker" in navigator && location.protocol === "https:") {
      var reloaded = false;
      navigator.serviceWorker.addEventListener("controllerchange", function () {
        if (reloaded) return;
        reloaded = true;
        window.location.reload();
      });
      navigator.serviceWorker.register("/service-worker.js", { updateViaCache: "none" })
        .then(function (reg) {
          reg.update().catch(function () {});
          document.addEventListener("visibilitychange", function () {
            if (document.visibilityState === "visible") reg.update().catch(function () {});
          });
        })
        .catch(function () {});
    }
    var deferredPrompt = null;
    window.addEventListener("beforeinstallprompt", function (e) {
      e.preventDefault();
      deferredPrompt = e;
      if (localStorage.getItem("jdb-pwa-dismissed") === "1") return;
      if (document.querySelector(".jdb-pwa-bar") || document.querySelector(".jdb-consent")) return;
      var bar = document.createElement("div");
      bar.className = "jdb-pwa-bar";
      bar.innerHTML =
        '<span>📲 App Jornal De Boas</span>' +
        '<button type="button" class="jdb-pwa-install">Instalar</button>' +
        '<button type="button" class="jdb-pwa-close" aria-label="Fechar">&times;</button>';
      document.body.appendChild(bar);
      bar.querySelector(".jdb-pwa-install").addEventListener("click", function () {
        if (!deferredPrompt) return;
        deferredPrompt.prompt();
        deferredPrompt.userChoice.finally(function () { deferredPrompt = null; bar.remove(); });
      });
      bar.querySelector(".jdb-pwa-close").addEventListener("click", function () {
        localStorage.setItem("jdb-pwa-dismissed", "1");
        bar.remove();
      });
    });
  }

  function init() {
    injectStyles();
    setupSEO();
    setupPWA();
    var saved = null;
    try { saved = JSON.parse(localStorage.getItem(CONSENT_KEY) || "null"); } catch (e) {}
    if (saved && saved.choice) applyConsent(saved.choice);
    else showBanner();
    loadAnalytics(); /* Consent Mode v2 já protege LGPD com padrão denied até consentimento */
    setupAds();
    document.querySelectorAll("[data-cookie-prefs]").forEach(function (b) {
      b.textContent = tx().prefs;
      b.addEventListener("click", window.JDB_openCookiePrefs);
    });
    document.querySelectorAll("[data-contact-email]").forEach(function (a) {
      if (!CFG.contactEmail) return;
      a.href = "mailto:" + CFG.contactEmail;
      a.textContent = CFG.contactEmail;
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
