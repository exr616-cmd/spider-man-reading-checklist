# Comic Orders app

The Android and iPhone apps are the website, bundled with [Capacitor](https://capacitorjs.com).

- `build-www.mjs` copies the site into `www/` and adds `app-shim.js` to every page.
- `app-shim.js` fetches reading orders from comicorders.com when online (so new issues appear
  without an app update) and falls back to the bundled copy offline.
- `assets/` holds the icon and launch-screen sources; `@capacitor/assets` makes every size.
- `.github/workflows/android-test-build.yml` builds a test APK on every change here and
  attaches it to the `android-test` release.

App id: `com.comicorders.app`. This can't change once the app is in a store.
