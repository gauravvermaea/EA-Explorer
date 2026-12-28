/* Google Analytics on EA Explorer's public websites, only after the visitor agrees (owner, 28 Dec 2026, 21:46: "can we
   add google analytics to all three sites?"; a consent banner chosen; D1344). The same file on the marketing site, the
   documentation site and the deploy page, each site with its own measurement ID (owner, 21:46: G-ZEM69LY9F3 for the
   marketing website; 21:50: G-DDR9HP8KTK for the documentation website; 21:55: G-D50VV8X7JV for the deploy website),
   found by the site's address. A page on no site listed here loads nothing and asks nothing.

   - Nothing is loaded and no cookie is set until Accept is pressed; Decline is remembered and nothing is ever loaded.
   - The choice is kept in this browser (localStorage "eax-analytics": "yes" or "no"); "Cookie settings" in the footer
     asks again.
   - Only on the public sites (*.github.io): inside EA Explorer, where the same documentation is served
     at /site/, and on a laptop or an intranet, this file does nothing at all.
   - No inline script: Google's tag is loaded from its own address and configured here. */
(function () {
  "use strict";
  var SITES = [                                      // [the site's address starts with, its measurement ID]
    ["/EA-Explorer-Web/", "G-ZEM69LY9F3"],            // the marketing website
    ["/EA-Explorer-Deploy/", "G-D50VV8X7JV"],         // the deploy website
    ["/EA-Explorer/", "G-DDR9HP8KTK"]                 // the documentation website
  ];
  var KEY = "eax-analytics";
  var host = String(location.hostname || "");
  if (!/(^|\.)github\.io$/.test(host)) return;      // public sites only: never inside EA Explorer or on an intranet
  var path = String(location.pathname || "/");
  var ID = "";
  SITES.forEach(function (s) { if (!ID && path.indexOf(s[0]) === 0) ID = s[1]; });
  if (!ID) return;

  function get() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function set(v) { try { localStorage.setItem(KEY, v); } catch (e) { /* not kept: asked again next time */ } }

  var loaded = false;
  function load() {
    if (loaded) return;
    loaded = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date());
    window.gtag("config", ID);              // GA4 does not keep IP addresses
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(ID);
    document.head.appendChild(s);
  }

  var CSS = ".eax-consent{position:fixed;left:16px;right:16px;bottom:16px;z-index:9999;max-width:640px;margin:0 auto;"
    + "background:var(--card,#fff);color:var(--ink,#1d2733);border:1px solid var(--line,#d5dbe2);border-radius:12px;"
    + "box-shadow:0 8px 28px rgba(0,0,0,.18);padding:14px 16px;font:14px/1.45 system-ui,-apple-system,Segoe UI,sans-serif;"
    + "display:flex;gap:12px;align-items:center;flex-wrap:wrap}"
    + ".eax-consent p{margin:0;flex:1 1 300px}"
    + ".eax-consent button{border-radius:8px;padding:7px 14px;font:inherit;cursor:pointer;border:1px solid var(--line,#c5ccd5);"
    + "background:transparent;color:inherit}"
    + ".eax-consent button.yes{background:var(--accent,#3d5a73);border-color:var(--accent,#3d5a73);color:var(--btn-ink,#fff)}"
    + ".eax-cookie-settings{background:none;border:0;padding:0;font:inherit;color:inherit;text-decoration:underline;cursor:pointer}";

  function banner() {
    if (document.querySelector(".eax-consent")) return;
    if (!document.getElementById("eax-consent-css")) {
      var st = document.createElement("style");
      st.id = "eax-consent-css";
      st.textContent = CSS;
      document.head.appendChild(st);
    }
    var box = document.createElement("div");
    box.className = "eax-consent";
    box.setAttribute("role", "dialog");
    box.setAttribute("aria-label", "Cookies");
    var p = document.createElement("p");
    p.textContent = "May we use Google Analytics cookies to count visits and see which pages help? Nothing is tracked unless you accept.";
    var no = document.createElement("button");
    no.type = "button";
    no.textContent = "Decline";
    var yes = document.createElement("button");
    yes.type = "button";
    yes.className = "yes";
    yes.textContent = "Accept";
    no.onclick = function () { set("no"); box.remove(); };
    yes.onclick = function () { set("yes"); box.remove(); load(); };
    box.appendChild(p);
    box.appendChild(no);
    box.appendChild(yes);
    document.body.appendChild(box);
  }

  function settingsLink() {
    var foot = document.querySelector("footer");
    if (!foot || foot.querySelector(".eax-cookie-settings")) return;
    var b = document.createElement("button");
    b.type = "button";
    b.className = "eax-cookie-settings";
    b.textContent = "Cookie settings";
    b.onclick = function () {
      var was = get();
      try { localStorage.removeItem(KEY); } catch (e) { /* ignore */ }
      if (was === "yes") {        // asked again after Accept: Google's cookies cleared and the page reloaded, then the banner
        document.cookie.split(";").forEach(function (c) {
          var n = c.split("=")[0].trim();
          if (/^_ga/.test(n)) document.cookie = n + "=; Max-Age=0; path=/; domain=" + host;
        });
        location.reload();
        return;
      }
      banner();
    };
    var wrap = document.createElement("span");
    wrap.className = "eax-cookie-wrap";
    wrap.appendChild(document.createTextNode(" · "));
    wrap.appendChild(b);
    foot.appendChild(wrap);
  }

  function start() {
    var v = get();
    if (v === "yes") load();
    else if (v !== "no") banner();
    settingsLink();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
