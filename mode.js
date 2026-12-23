/* Light or dark: follows the phone unless the reader picks one on the settings page. Runs before the page draws. */
(function () {
  var KEY = 'comicMode', dark = matchMedia('(prefers-color-scheme:dark)');
  window.comicMode = {
    get: function () { try { var v = localStorage.getItem(KEY); return v === 'light' || v === 'dark' ? v : 'auto'; } catch (e) { return 'auto'; } },
    set: function (v) { try { v === 'auto' ? localStorage.removeItem(KEY) : localStorage.setItem(KEY, v); } catch (e) {} show(v); }
  };
  function show(v) { document.documentElement.dataset.mode = v === 'auto' ? (dark.matches ? 'dark' : 'light') : v; }
  dark.addEventListener('change', function () { show(window.comicMode.get()); });
  addEventListener('storage', function (e) { if (e.key === KEY) show(window.comicMode.get()); });
  show(window.comicMode.get());
})();
