// "Compare with a friend": progress is packed into the link itself (after the #),
// so nothing is uploaded and no account is needed.
(function () {
  var LIBS = (window.COMIC_LIBRARIES || []).map(function (l) { return [l.id, l.code, l.name, l.data]; });

  function get(key) { try { return JSON.parse(localStorage.getItem(key) || '{}'); } catch (e) { return {}; } }
  function b64(bytes) { var s = ''; for (var i = 0; i < bytes.length; i++) s += String.fromCharCode(bytes[i]); return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); }
  function unb64(str) { str = str.replace(/-/g, '+').replace(/_/g, '/'); while (str.length % 4) str += '='; var s = atob(str), out = new Uint8Array(s.length); for (var i = 0; i < s.length; i++) out[i] = s.charCodeAt(i); return out; }
  function esc(t) { return String(t == null ? '' : t).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }

  function started(id) { var d = get('marvelProgress:' + id).done || {}; return Object.keys(d).some(function (k) { return d[k]; }); }
  // Only download the orders that matter: ones you've started, plus any in your friend's link.
  function loadAll(codes) {
    return Promise.all(LIBS.filter(function (l) { return started(l[0]) || (codes && codes.indexOf(l[1]) > -1); }).map(function (l) {
      return fetch(l[3]).then(function (r) { return r.json(); }).then(function (items) {
        return { id: l[0], code: l[1], name: l[2], items: Array.isArray(items) ? items : (items.issues || []) };
      }).catch(function () { return { id: l[0], code: l[1], name: l[2], items: [] }; });
    }));
  }

  function myRead(lib) { var done = get('marvelProgress:' + lib.id).done || {}; return lib.items.map(function (x) { return !!done[x.id]; }); }

  function encode(libs, name) {
    var parts = [];
    libs.forEach(function (lib) {
      var flags = myRead(lib), bytes = new Uint8Array(Math.ceil(flags.length / 8)), last = -1;
      flags.forEach(function (f, i) { if (f) { bytes[i >> 3] |= 1 << (i & 7); last = i >> 3; } });
      if (last > -1) parts.push(lib.code + '.' + b64(bytes.slice(0, last + 1)));
    });
    var hash = 'v=1&p=' + parts.join('~');
    if (name) hash += '&n=' + encodeURIComponent(name.slice(0, 24));
    return 'https://comicorders.com/compare.html#' + hash;
  }

  function decode(hash) {
    var q = {}; hash.replace(/^#/, '').split('&').forEach(function (kv) { var i = kv.indexOf('='); if (i > 0) q[kv.slice(0, i)] = kv.slice(i + 1); });
    if (q.v !== '1' || q.p === undefined) return null;
    var sets = {};
    q.p.split('~').filter(Boolean).forEach(function (part) {
      var i = part.indexOf('.'); if (i < 1) return;
      try { sets[part.slice(0, i)] = unb64(part.slice(i + 1)); } catch (e) {}
    });
    var name = ''; try { name = decodeURIComponent(q.n || '').trim().slice(0, 24); } catch (e) {}
    return { name: name, sets: sets };
  }

  function friendRead(lib, sets) {
    var bytes = sets[lib.code]; if (!bytes) return lib.items.map(function () { return false; });
    return lib.items.map(function (_, i) { return !!(bytes[i >> 3] & (1 << (i & 7))); });
  }

  // Profile page: share your link
  window.setUpCompareShare = function () {
    var btn = document.getElementById('compareShare'); if (!btn) return;
    var nameBox = document.getElementById('compareName'), status = document.getElementById('compareStatus');
    try { nameBox.value = localStorage.getItem('comicCompareName') || ''; } catch (e) {}
    btn.onclick = function () {
      var name = nameBox.value.trim();
      try { localStorage.setItem('comicCompareName', name); } catch (e) {}
      btn.disabled = true;
      loadAll().then(function (libs) {
        var url = encode(libs, name), text = (name || 'A friend') + ' wants to compare Marvel reading progress on Comic Orders';
        var done = function (msg) { status.textContent = msg; btn.disabled = false; };
        if (navigator.share) {
          navigator.share({ title: 'Compare reading progress', text: text, url: url }).then(function () { done('Link shared.'); }, function () { done(''); });
        } else if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(url).then(function () { done('Link copied. Paste it in a message to a friend.'); }, function () { showLink(url); done('Copy this link and send it to a friend:'); });
        } else { showLink(url); done('Copy this link and send it to a friend:'); }
      });
    };
    function showLink(url) { var box = document.getElementById('compareLink'); box.hidden = false; box.value = url; box.select(); }
  };

  // Compare page
  window.renderCompare = function () {
    var root = document.getElementById('compareRoot'); if (!root) return;
    var data = decode(location.hash);
    if (!data) {
      document.getElementById('compareTitle').textContent = 'Compare with a friend';
      document.getElementById('compareIntro').innerHTML = '<p class="lead">This page puts a friend\'s progress next to yours. Ask them to open their profile on Comic Orders and send you their compare link.</p>' +
        '<div class="button-row"><a class="cta" href="profile.html#compare">Send your own link</a></div>';
      root.innerHTML = '';
      return;
    }
    var them = data.name || 'Your friend';
    document.getElementById('compareTitle').textContent = 'You and ' + them;
    document.title = 'You and ' + them + ' | Comic Orders';
    root.innerHTML = '<p class="status">Loading reading orders…</p>';
    loadAll(Object.keys(data.sets)).then(function (libs) {
      var html = '', totalMe = 0, totalThem = 0;
      libs.forEach(function (lib) {
        var mine = myRead(lib), theirs = friendRead(lib, data.sets), n = lib.items.length;
        var me = mine.filter(Boolean).length, th = theirs.filter(Boolean).length;
        totalMe += me; totalThem += th;
        if (!me && !th) return;
        var diff = th - me, line = diff > 0 ? esc(them) + ' is ' + diff.toLocaleString() + ' ahead.' : diff < 0 ? 'You\'re ' + (-diff).toLocaleString() + ' ahead.' : 'You\'re level.';
        var gap = [];
        lib.items.forEach(function (x, i) { if (theirs[i] && !mine[i] && gap.length < 5) gap.push(x); });
        var gapCount = theirs.filter(function (t, i) { return t && !mine[i]; }).length;
        html += '<article class="compare-panel panel" data-theme="' + lib.id + '"><h2><a href="' + lib.id + '-reading-order.html">' + esc(lib.name) + '</a></h2><p class="compare-line">' + line + '</p>' +
          '<div class="compare-row"><span>You</span><div class="bar"><div class="fill" style="width:' + (n ? me / n * 100 : 0) + '%"></div></div><b>' + me.toLocaleString() + '</b></div>' +
          '<div class="compare-row"><span>' + esc(them) + '</span><div class="bar"><div class="fill them" style="width:' + (n ? th / n * 100 : 0) + '%"></div></div><b>' + th.toLocaleString() + '</b></div>' +
          (gap.length ? '<h3>' + esc(them) + ' has read these and you haven\'t</h3><ul class="rec-list">' + gap.map(function (x) {
            return '<li><a href="tracker.html?library=' + lib.id + '&issue=' + encodeURIComponent(x.id) + '"><span class="rec-title">' + esc(x.name) + '</span></a></li>';
          }).join('') + '</ul>' + (gapCount > gap.length ? '<p class="small">And ' + (gapCount - gap.length).toLocaleString() + ' more.</p>' : '') : '') +
          '</article>';
      });
      var head = '<div class="panel w2"><h2>Totals</h2><div class="figures compare-figures"><div class="figure"><b>' + totalMe.toLocaleString() + '</b><span>You\'ve read</span></div><div class="figure"><b>' + totalThem.toLocaleString() + '</b><span>' + esc(them) + ' has read</span></div></div></div>';
      root.innerHTML = head + (html ? '<section class="panel-set"><div class="section-head"><h2>Reading order by reading order</h2></div><div class="compare-grid">' + html + '</div></section>' : '<p class="panel lead">Neither of you has ticked anything off yet. Open a reading order and start tracking.</p>') +
        '<section class="panel"><h2>Send yours back</h2><p>Share your own link so ' + esc(them) + ' can see your progress too.</p><div class="button-row"><a class="cta" href="profile.html#compare">Get your compare link</a></div></section>';
    });
  };
  window.addEventListener('hashchange', function () { if (document.getElementById('compareRoot')) window.renderCompare(); });
})();
