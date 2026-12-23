// Comic Orders accounts: sign-in, progress sync across devices, and community ratings.
// Progress is still kept in this browser first; when you're signed in it is copied to your account.
(function () {
  var SUPABASE_URL = 'https://bmblijzgslawntrwkwep.supabase.co';
  var SUPABASE_KEY = 'sb_publishable_KMzRXB11NyFYnlz22q2dHA_Eic32ddC';
  var LIB_URL = 'https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.95.0/dist/umd/supabase.js';
  var PREFIXES = ['marvelProgress:', 'marvelRatings:', 'comicEvents:'], KEYS = ['marvelFavourites'];
  var META = { user: 'comicSync:user', dirty: 'comicSync:dirty', last: 'comicSync:last', ratings: 'comicSync:ratings', name: 'comicSync:username' };

  var store = window.localStorage, origSet = Storage.prototype.setItem, origRemove = Storage.prototype.removeItem;
  var applying = false, pushTimer = null, listeners = [], clientPromise = null, statsCache = {};

  function ours(k) { return KEYS.indexOf(k) > -1 || PREFIXES.some(function (p) { return k.indexOf(p) === 0; }); }
  function meta(k, v) { try { if (v === undefined) return store.getItem(k); if (v === null) origRemove.call(store, k); else origSet.call(store, k, String(v)); } catch (e) { return null; } }
  function snapshot() {
    var out = {};
    try { for (var i = 0; i < store.length; i++) { var k = store.key(i); if (ours(k)) out[k] = store.getItem(k); } } catch (e) {}
    return out;
  }
  function parse(v) { try { return JSON.parse(v); } catch (e) { return null; } }
  function emit(state) { listeners.forEach(function (fn) { try { fn(state); } catch (e) {} }); }

  // Notice every change the site makes to saved progress
  Storage.prototype.setItem = function (k, v) { origSet.call(this, k, v); if (this === store && !applying && ours(k)) changed(); };
  Storage.prototype.removeItem = function (k) { origRemove.call(this, k); if (this === store && !applying && ours(k)) changed(); };
  function changed() { if (!meta(META.user)) return; meta(META.dirty, '1'); clearTimeout(pushTimer); pushTimer = setTimeout(push, 1500); emit({ status: 'pending' }); }

  function client() {
    if (clientPromise) return clientPromise;
    clientPromise = new Promise(function (resolve, reject) {
      if (window.supabase && window.supabase.createClient) return resolve(window.supabase.createClient(SUPABASE_URL, SUPABASE_KEY));
      var s = document.createElement('script'); s.src = LIB_URL; s.async = true;
      s.onload = function () { window.supabase ? resolve(window.supabase.createClient(SUPABASE_URL, SUPABASE_KEY)) : reject(new Error('Accounts failed to load')); };
      s.onerror = function () { clientPromise = null; reject(new Error('Accounts failed to load. Check your connection.')); };
      document.head.appendChild(s);
    });
    return clientPromise;
  }

  function getUser() { return client().then(function (c) { return c.auth.getSession(); }).then(function (r) { return r.data && r.data.session ? r.data.session.user : null; }); }

  // Combine two sets of progress the first time a device signs in, so nothing is lost
  function merge(local, cloud) {
    var out = {}, keys = Object.keys(local).concat(Object.keys(cloud));
    keys.forEach(function (k) {
      if (k in out) return;
      var a = parse(local[k]), b = parse(cloud[k]);
      if (a == null || b == null) { out[k] = local[k] != null ? local[k] : cloud[k]; return; }
      var m;
      if (k.indexOf('marvelProgress:') === 0) {
        m = Object.assign({}, b, a);
        m.done = Object.assign({}, b.done || {}); Object.keys(a.done || {}).forEach(function (id) { if (a.done[id]) m.done[id] = true; });
        m.status = Object.assign({}, b.status || {}, a.status || {}); Object.keys(m.done).forEach(function (id) { if (m.done[id]) m.status[id] = 'read'; });
        if (a.goal || b.goal) m.goal = Math.max(Number(a.goal) || 0, Number(b.goal) || 0);
      } else if (Array.isArray(a) && Array.isArray(b)) {
        m = b.slice(); a.forEach(function (x) { if (!m.some(function (y) { return JSON.stringify(y) === JSON.stringify(x); })) m.push(x); });
      } else if (typeof a === 'object' && typeof b === 'object') {
        m = Object.assign({}, b, a);
      } else m = a;
      out[k] = JSON.stringify(m);
    });
    return out;
  }

  function apply(data) {
    var before = JSON.stringify(snapshot());
    applying = true;
    try {
      Object.keys(snapshot()).forEach(function (k) { if (!(k in data)) origRemove.call(store, k); });
      Object.keys(data).forEach(function (k) { if (ours(k) && typeof data[k] === 'string') origSet.call(store, k, data[k]); });
    } finally { applying = false; }
    return before !== JSON.stringify(snapshot());
  }

  function ratingsPayload(data) {
    var out = {};
    Object.keys(data).forEach(function (k) {
      if (k.indexOf('marvelRatings:') !== 0) return;
      var r = parse(data[k]) || {}, lib = k.slice('marvelRatings:'.length), clean = {};
      Object.keys(r).forEach(function (id) { var n = Number(r[id]); if (n >= 1 && n <= 10) clean[id] = n; });
      if (Object.keys(clean).length) out[lib] = clean;
    });
    return out;
  }

  function push() {
    clearTimeout(pushTimer);
    return Promise.all([client(), getUser()]).then(function (res) {
      var c = res[0], user = res[1]; if (!user) return;
      var data = snapshot(), ratings = ratingsPayload(data), rHash = JSON.stringify(ratings);
      emit({ status: 'syncing' });
      return c.from('progress').upsert({ user_id: user.id, data: data, updated_at: new Date().toISOString() }).then(function (r) {
        if (r.error) throw r.error;
        if (rHash === meta(META.ratings)) return;
        return c.rpc('sync_ratings', { p_ratings: ratings }).then(function (r2) { if (r2.error) throw r2.error; meta(META.ratings, rHash); statsCache = {}; });
      }).then(function () { meta(META.dirty, null); meta(META.last, Date.now()); emit({ status: 'synced' }); });
    }).catch(function (e) { emit({ status: 'error', message: friendly(e) }); });
  }

  // Run when a page opens, and straight after signing in
  function syncOnLoad(firstTime) {
    return Promise.all([client(), getUser()]).then(function (res) {
      var c = res[0], user = res[1];
      if (!user) { if (meta(META.user)) { meta(META.user, null); meta(META.dirty, null); } emit({ status: 'signed-out' }); return; }
      var fresh = firstTime || meta(META.user) !== user.id;
      emit({ status: 'syncing' });
      return c.from('progress').select('data').eq('user_id', user.id).maybeSingle().then(function (r) {
        if (r.error) throw r.error;
        var cloud = (r.data && r.data.data) || {}, changedHere;
        meta(META.user, user.id);
        if (fresh) { changedHere = apply(merge(snapshot(), cloud)); meta(META.ratings, null); return push().then(function () { return changedHere; }); }
        if (meta(META.dirty)) return push().then(function () { return false; });
        changedHere = Object.keys(cloud).length ? apply(cloud) : false;
        meta(META.last, Date.now()); emit({ status: 'synced' });
        return changedHere;
      }).then(function (changedHere) {
        // Show the newer progress straight away, once per page load
        if (changedHere && !firstTime && !sessionStorage.getItem('comicSync:reloaded')) { sessionStorage.setItem('comicSync:reloaded', '1'); location.reload(); }
        else sessionStorage.removeItem('comicSync:reloaded');
      });
    }).catch(function (e) { emit({ status: 'error', message: friendly(e) }); });
  }

  function username(user) {
    var cached = meta(META.name); if (cached) return Promise.resolve(cached);
    return client().then(function (c) { return c.from('profiles').select('username').eq('id', user.id).maybeSingle(); })
      .then(function (r) { var n = r.data && r.data.username; if (n) meta(META.name, n); return n || ''; });
  }

  function friendly(e) {
    var m = String((e && (e.message || e.error_description)) || e || '');
    if (/invalid login credentials/i.test(m)) return "That email and password don't match. Check them, or reset your password.";
    if (/already registered|already been registered|user already exists/i.test(m)) return 'There is already an account with that email. Sign in instead.';
    if (/password should be at least|weak password/i.test(m)) return 'Use a password of at least 8 characters.';
    if (/email not confirmed/i.test(m)) return 'Confirm your email first: open the link we sent you, then sign in.';
    if (/rate limit|too many/i.test(m)) return 'Too many attempts. Wait a few minutes and try again.';
    if (/unable to validate email|invalid email/i.test(m)) return 'That email address doesn\'t look right.';
    if (/failed to fetch|network|load/i.test(m)) return "Couldn't reach your account. Check your connection and try again.";
    return m || 'Something went wrong. Try again.';
  }

  function navLink() {
    var nav = document.querySelector('.site-nav'); if (!nav || document.getElementById('accountLink')) return;
    var a = document.createElement('a'); a.id = 'accountLink'; a.href = 'account.html';
    a.textContent = meta(META.user) ? (meta(META.name) ? '@' + meta(META.name) : 'Account') : 'Sign in';
    if (/account\.html$/.test(location.pathname)) a.setAttribute('aria-current', 'page');
    nav.appendChild(a);
    if (!meta(META.user)) return; // signed-out visitors never load the accounts library just for the menu
    getUser().then(function (u) {
      if (!u) { a.textContent = 'Sign in'; return; }
      return username(u).then(function (n) { a.textContent = n ? '@' + n : 'Account'; });
    }).catch(function () {});
  }

  function refreshNav() {
    var a = document.getElementById('accountLink'); if (!a) return;
    getUser().then(function (u) {
      if (!u) { a.textContent = 'Sign in'; return; }
      return username(u).then(function (n) { a.textContent = n ? '@' + n : 'Account'; });
    }).catch(function () {});
  }

  window.ComicAccount = {
    client: client,
    user: getUser,
    username: username,
    onStatus: function (fn) { listeners.push(fn); },
    refreshNav: refreshNav,
    lastSynced: function () { return Number(meta(META.last)) || 0; },
    syncNow: function () { return meta(META.dirty) ? push() : syncOnLoad(false); },
    friendly: friendly,
    signUp: function (email, password, name) {
      return client().then(function (c) {
        return c.rpc('username_available', { p_username: name }).then(function (r) {
          if (r.error) throw r.error;
          if (!r.data) throw new Error('That username is taken or not allowed. Use 3 to 20 lowercase letters, numbers or underscores.');
          return c.auth.signUp({ email: email, password: password, options: { data: { username: name }, emailRedirectTo: 'https://comicorders.com/account.html' } });
        });
      }).then(function (r) {
        if (r.error) throw r.error;
        meta(META.name, name);
        if (!r.data.session) return { confirm: true };
        return syncOnLoad(true).then(function () { return { confirm: false }; });
      });
    },
    signIn: function (email, password) {
      return client().then(function (c) { return c.auth.signInWithPassword({ email: email, password: password }); })
        .then(function (r) { if (r.error) throw r.error; meta(META.name, null); return syncOnLoad(true); });
    },
    signOut: function () {
      return push().then(client).then(function (c) { return c.auth.signOut(); }).then(function () {
        [META.user, META.dirty, META.ratings, META.name, META.last].forEach(function (k) { meta(k, null); }); emit({ status: 'signed-out' });
      });
    },
    resetPassword: function (email) {
      return client().then(function (c) { return c.auth.resetPasswordForEmail(email, { redirectTo: 'https://comicorders.com/account.html' }); })
        .then(function (r) { if (r.error) throw r.error; });
    },
    setPassword: function (password) {
      return client().then(function (c) { return c.auth.updateUser({ password: password }); }).then(function (r) { if (r.error) throw r.error; });
    },
    deleteAccount: function () {
      return client().then(function (c) { return c.rpc('delete_my_account').then(function (r) { if (r.error) throw r.error; return c.auth.signOut(); }); })
        .then(function () { [META.user, META.dirty, META.ratings, META.name, META.last].forEach(function (k) { meta(k, null); }); });
    },
    // Community averages for a reading order: { issueId: {average, votes} }
    ratingStats: function (library) {
      if (statsCache[library]) return statsCache[library];
      statsCache[library] = client().then(function (c) { return c.rpc('rating_stats', { p_library: library }); }).then(function (r) {
        if (r.error) throw r.error; var map = {}; (r.data || []).forEach(function (x) { map[x.issue_id] = { average: Number(x.average), votes: x.votes }; }); return map;
      }).catch(function (e) { delete statsCache[library]; throw e; });
      return statsCache[library];
    }
  };

  function start() {
    if ('serviceWorker' in navigator) navigator.serviceWorker.register('/sw.js').catch(function () {});
    navLink();
    if (meta(META.user)) syncOnLoad(false);
    if (document.body && document.body.dataset.page === 'account') {
      client().then(function (c) {
        c.auth.onAuthStateChange(function (event) { if (event === 'PASSWORD_RECOVERY') emit({ status: 'recovery' }); });
      }).catch(function () {});
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
  window.addEventListener('pagehide', function () { if (meta(META.dirty) && meta(META.user)) push(); });
})();

/* Visitor counts (goatcounter.com): no cookies. Only on the live site, not in the app or in testing.
   Sends the page address only. Search terms, single-issue links and sign-in links are left out. */
(function(){
 if(!/^(www\.)?comicorders\.com$/.test(location.hostname))return;
 if(/\/account\.html$/.test(location.pathname)&&(location.search||location.hash))return;
 const lib=new URLSearchParams(location.search).get('library');
 const path=location.pathname.replace(/index\.html$/,'')+(lib&&/^[a-z0-9-]+$/.test(lib)?'?library='+lib:'');
 window.goatcounter={path:()=>path};
 const s=document.createElement('script');
 s.async=true;s.src='https://gc.zgo.at/count.js';s.dataset.goatcounter='https://d4rk.goatcounter.com/count';
 document.head.appendChild(s);
})();

/* Christmas decorations: 1 to 26 December every year, by the visitor's own clock. */
(function(){
 const now=new Date();
 if(now.getMonth()!==11||now.getDate()>26)return;
 const s=document.createElement('script');
 s.src='christmas.js';
 document.head.appendChild(s);
})();
