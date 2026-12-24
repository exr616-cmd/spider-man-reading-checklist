// Copies the website into app/www for Capacitor, and adds app-shim.js to every page.
// Run from app/: `npm run build`. The website itself is never changed.
import { cpSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { join, extname } from 'node:path';

const SITE = new URL('..', import.meta.url).pathname;
const OUT = new URL('./www', import.meta.url).pathname;
const KEEP = new Set(['.html', '.css', '.js', '.json', '.png', '.svg', '.ico', '.webmanifest', '.woff']);
const SKIP = new Set(['app', 'tools', 'supabase', 'og', 'node_modules', 'sw.js', 'package.json', 'package-lock.json']);

rmSync(OUT, { recursive: true, force: true });
mkdirSync(OUT, { recursive: true });
let pages = 0, files = 0;
for (const name of readdirSync(SITE)) {
  if (name.startsWith('.') || SKIP.has(name)) continue;
  const from = join(SITE, name);
  if (statSync(from).isDirectory() || !KEEP.has(extname(name))) continue;
  if (extname(name) === '.html') {
    let html = readFileSync(from, 'utf8');
    html = html.replace(/<head>/i, '<head>\n<script src="app-shim.js"></script>');
    writeFileSync(join(OUT, name), html);
    pages++;
  } else {
    cpSync(from, join(OUT, name));
    files++;
  }
}
for (const dir of ['fonts', 'art']) cpSync(join(SITE, dir), join(OUT, dir), { recursive: true });
cpSync(new URL('./app-shim.js', import.meta.url).pathname, join(OUT, 'app-shim.js'));
console.log(`Copied ${pages} pages and ${files} other files into www/`);
