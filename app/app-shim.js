/* Loaded first on every page inside the app (added by build-www.mjs; the website never loads it).
   1. Reading orders are bundled so the app works offline, but the website gets new issues every
      week. Each reading-order file is fetched from comicorders.com first, falling back to the
      bundled copy when offline or slow.
   2. The app is already offline-ready, so the website's service worker isn't needed. */
(function () {
  var LIVE = 'https://comicorders.com';
  document.documentElement.classList.add('in-app');
  try {
    if (navigator.serviceWorker) {
      navigator.serviceWorker.register = function () { return Promise.resolve({ update: function () {}, unregister: function () { return Promise.resolve(true); } }); };
      navigator.serviceWorker.getRegistrations && navigator.serviceWorker.getRegistrations()
        .then(function (rs) { rs.forEach(function (r) { r.unregister(); }); }).catch(function () {});
    }
  } catch (e) {}
  var nativeFetch = window.fetch.bind(window);
  window.fetch = function (input, init) {
    try {
      var url = new URL(typeof input === 'string' ? input : input.url, location.href);
      if (url.origin === location.origin && /\.json$/.test(url.pathname) && !/manifest\.json$/.test(url.pathname)) {
        var ctrl = 'AbortController' in window ? new AbortController() : null;
        var timer = ctrl && setTimeout(function () { ctrl.abort(); }, 4000);
        return nativeFetch(LIVE + url.pathname, { cache: 'no-cache', signal: ctrl && ctrl.signal })
          .then(function (r) { clearTimeout(timer); if (!r.ok) throw new Error(r.status); return r; })
          .catch(function () { clearTimeout(timer); return nativeFetch(input, init); });
      }
    } catch (e) {}
    return nativeFetch(input, init);
  };
})();
