// Account page: sign in, create an account, reset a password, sync and sign out.
(function () {
  var $ = function (id) { return document.getElementById(id); };
  var A = window.ComicAccount;
  var status = $('accountStatus');

  function say(text, kind) { status.textContent = text || ''; status.className = 'account-status' + (kind ? ' ' + kind : ''); }
  function show(view) {
    ['signedOut', 'signedIn', 'recovery'].forEach(function (id) { $(id).hidden = id !== view; });
  }
  function tab(name) {
    ['signIn', 'signUp', 'reset'].forEach(function (t) {
      $(t + 'Form').hidden = t !== name;
      var b = document.querySelector('[data-tab="' + t + '"]'); if (b) b.setAttribute('aria-selected', String(t === name));
    });
    $('accountTitle').textContent = name === 'signUp' ? 'Create an account' : name === 'reset' ? 'Reset your password' : 'Sign in';
    say('');
  }
  function busy(form, on) { [].forEach.call(form.querySelectorAll('button,input'), function (el) { el.disabled = on; }); }
  function ago(ms) {
    if (!ms) return 'Not yet';
    var s = Math.round((Date.now() - ms) / 1000);
    if (s < 60) return 'Just now';
    if (s < 3600) return Math.round(s / 60) + ' min ago';
    if (s < 86400) return Math.round(s / 3600) + ' hr ago';
    return new Date(ms).toLocaleDateString();
  }

  function render() {
    A.refreshNav();
    A.user().then(function (u) {
      if (!u) { show('signedOut'); $('accountLead').hidden = false; return; }
      show('signedIn'); $('accountLead').hidden = true;
      $('accountTitle').textContent = 'Your account';
      $('accountEmail').textContent = u.email || '';
      $('lastSynced').textContent = ago(A.lastSynced());
      A.username(u).then(function (n) { $('accountName').textContent = n ? '@' + n : 'No username'; });
    }).catch(function (e) { show('signedOut'); say(A.friendly(e), 'error'); });
  }

  [].forEach.call(document.querySelectorAll('[data-tab]'), function (b) { b.onclick = function () { tab(b.dataset.tab); }; });

  $('signInForm').onsubmit = function (e) {
    e.preventDefault(); var f = this; busy(f, true); say('Signing in…');
    A.signIn($('signInEmail').value.trim(), $('signInPassword').value)
      .then(function () { say('Signed in. Your progress is synced.', 'ok'); render(); })
      .catch(function (err) { say(A.friendly(err), 'error'); })
      .then(function () { busy(f, false); });
  };

  $('signUpForm').onsubmit = function (e) {
    e.preventDefault(); var f = this;
    var name = $('signUpName').value.trim().toLowerCase();
    if (!/^[a-z0-9_]{3,20}$/.test(name)) { say('Usernames are 3 to 20 lowercase letters, numbers or underscores.', 'error'); $('signUpName').focus(); return; }
    if ($('signUpPassword').value.length < 8) { say('Use a password of at least 8 characters.', 'error'); $('signUpPassword').focus(); return; }
    busy(f, true); say('Creating your account…');
    A.signUp($('signUpEmail').value.trim(), $('signUpPassword').value, name)
      .then(function (r) {
        if (r.confirm) say('Account created. Open the link we emailed you to confirm it, then sign in here.', 'ok');
        else { say('Account created. Your progress in this browser is now saved to it.', 'ok'); render(); }
      })
      .catch(function (err) { say(A.friendly(err), 'error'); })
      .then(function () { busy(f, false); });
  };

  $('resetForm').onsubmit = function (e) {
    e.preventDefault(); var f = this; busy(f, true); say('Sending…');
    A.resetPassword($('resetEmail').value.trim())
      .then(function () { say('If there is an account with that email, a reset link is on its way. It can take a few minutes.', 'ok'); })
      .catch(function (err) { say(A.friendly(err), 'error'); })
      .then(function () { busy(f, false); });
  };

  $('recoveryForm').onsubmit = function (e) {
    e.preventDefault(); var f = this;
    if ($('newPassword').value.length < 8) { say('Use a password of at least 8 characters.', 'error'); return; }
    busy(f, true);
    A.setPassword($('newPassword').value)
      .then(function () { say('Password changed. You are signed in.', 'ok'); render(); })
      .catch(function (err) { say(A.friendly(err), 'error'); })
      .then(function () { busy(f, false); });
  };

  $('syncNow').onclick = function () { say('Syncing…'); A.syncNow(); };
  $('signOut').onclick = function () {
    say('Signing out…');
    A.signOut().then(function () { tab('signIn'); say('Signed out. Your progress stays in this browser.', 'ok'); render(); })
      .catch(function (err) { say(A.friendly(err), 'error'); });
  };
  $('deleteAccount').onclick = function () {
    if (!confirm('Delete your account? Your synced progress and ratings are removed for good. Progress saved in this browser stays.')) return;
    say('Deleting your account…');
    A.deleteAccount().then(function () { tab('signIn'); say('Your account has been deleted.', 'ok'); render(); })
      .catch(function (err) { say(A.friendly(err), 'error'); });
  };

  A.onStatus(function (s) {
    if (s.status === 'recovery') { show('recovery'); $('accountTitle').textContent = 'Choose a new password'; $('accountLead').hidden = true; return; }
    if (s.status === 'synced' && !$('signedIn').hidden) { $('lastSynced').textContent = ago(A.lastSynced()); if (/Sync/.test(status.textContent)) say('Synced.', 'ok'); }
    if (s.status === 'error') say(s.message, 'error');
  });

  tab(/#signup/.test(location.hash) ? 'signUp' : 'signIn');
  render();
})();
