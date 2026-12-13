// The website's theme (D1169; owner, 13 Dec 2026, 10:49: "give the site themes drowpdown like the platform"): the one
// chosen on this browser, put on the page before it is drawn so it never flashes. Nothing chosen: the computer's light
// or dark. Kept in this browser only (localStorage); where it cannot be kept (a file opened from disk in some
// browsers), the page just uses the computer's.
(function () {
  try {
    var t = window.localStorage.getItem("eax-site-theme");
    if (t && /^[a-z0-9-]{1,40}$/.test(t)) { document.documentElement.setAttribute("data-theme", t); }
  } catch (e) { /* no storage here: the computer's light or dark */ }
})();
