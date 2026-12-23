/* Christmas decorations. sync.js loads this from 1 to 26 December, every year. */
(function () {
  'use strict';
  const OFF = 'christmasOff';
  const year = String(new Date().getFullYear());
  const root = document.documentElement;
  const still = matchMedia('(prefers-reduced-motion:reduce)');
  const svg = s => 'url("data:image/svg+xml,' + encodeURIComponent(s) + '")';
  let off = false, undo = [];
  try { off = localStorage.getItem(OFF) === year; } catch (e) {}

  const snow = svg('<svg xmlns="http://www.w3.org/2000/svg" width="180" height="26" viewBox="0 0 180 26"><path d="M0 9Q22 1 45 7T90 6T135 7T180 9V15C174 15 173 22 166 22S158 15 150 15S142 19 135 19S126 14 118 14S109 24 101 24S93 15 84 15S76 20 68 20S60 14 51 14S43 23 34 23S26 15 17 15S8 15 0 15Z" fill="#E6F3FC"/><path d="M0 9Q22 1 45 7T90 6T135 7T180 9M180 15C174 15 173 22 166 22S158 15 150 15S142 19 135 19S126 14 118 14S109 24 101 24S93 15 84 15S76 20 68 20S60 14 51 14S43 23 34 23S26 15 17 15S8 15 0 15" fill="none" stroke="#000" stroke-width="2.5"/></svg>');
  const hat = svg('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 30"><path d="M6 23C8 9 17 2 27 5C33 7 36 12 36 17L29 13C31 17 31 20 31 23Z" fill="#D7261E" stroke="#000" stroke-width="2.5" stroke-linejoin="round"/><rect x="2" y="21" width="32" height="7.5" rx="3.75" fill="#fff" stroke="#000" stroke-width="2.5"/><circle cx="35.5" cy="18" r="3.6" fill="#fff" stroke="#000" stroke-width="2"/></svg>');

  const style = document.createElement('style');
  style.textContent = `
.xmas .site-header{position:relative;margin-bottom:38px}
.xmas .brand{position:relative}
.xmas .brand::before{content:"";position:absolute;left:-9px;top:-13px;width:32px;height:24px;background:${hat} center/contain no-repeat;transform:rotate(-14deg);pointer-events:none;z-index:3}
.xmas .snowcap{position:relative;overflow:visible;clip-path:inset(-20px 0 0 0)}
.xmas .snowcap::after{top:0;right:0;height:100%}
.xmas .snowcap::before{content:"";position:absolute;left:-3px;right:-3px;top:-14px;height:26px;background:${snow} 0 0/180px 26px repeat-x;pointer-events:none;z-index:2}
.xmas-rail{display:none;position:relative;height:0}
@media(max-width:600px){.xmas .xmas-rail{display:block}.xmas .home .wrap,.xmas body.home .wrap{padding-top:40px}}
.xmas-lights{position:absolute;left:0;top:100%;width:100%;height:30px;overflow:visible;pointer-events:none;z-index:4}
.xmas-lights .glow{animation:xmas-twinkle 3.2s ease-in-out infinite}
@keyframes xmas-twinkle{0%,100%{opacity:1}50%{opacity:.4}}
.xmas-snow{position:fixed;inset:0;width:100%;height:100%;z-index:-1;pointer-events:none}
.xmas-toggle{font:inherit;color:inherit;background:none;border:0;padding:12px 0;text-decoration:underline;cursor:pointer;display:block}
@media print{.xmas-lights,.xmas-snow,.xmas-toggle,.xmas .brand::before,.xmas .snowcap::before{display:none}}`;
  document.head.appendChild(style);

  function lights(header) {
    const NS = 'http://www.w3.org/2000/svg';
    const el = document.createElementNS(NS, 'svg');
    el.setAttribute('class', 'xmas-lights');
    el.setAttribute('aria-hidden', 'true');
    header.appendChild(el);
    const colours = ['#FFD60A', '#E3342B', '#2FA84F', '#2F7FD6'];
    let last = 0;
    function draw() {
      const w = header.clientWidth;
      if (!w || w === last) return;
      last = w;
      const swags = Math.max(2, Math.round(w / 170)), span = w / swags, per = 4;
      let wire = 'M0 1', bulbs = '', n = 0;
      for (let s = 0; s < swags; s++) {
        wire += `Q${(s + .5) * span} 21 ${(s + 1) * span} 1`;
        for (let b = 0; b < per; b++, n++) {
          const t = (b + .5) / per, x = (s + t) * span, y = 1 + 40 * t * (1 - t);
          bulbs += `<g transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${((.5 - t) * 24).toFixed(0)})"><path d="M0 4C5 8 5 16 0 18C-5 16-5 8 0 4Z" fill="#fff" stroke="#000" stroke-width="2.5"/><path class="glow" style="animation-delay:-${(n * .8 % 3.2).toFixed(1)}s" d="M0 4C5 8 5 16 0 18C-5 16-5 8 0 4Z" fill="${colours[n % 4]}"/><rect x="-3" y="-1" width="6" height="6" fill="#000"/></g>`;
        }
      }
      el.innerHTML = `<path d="${wire}" fill="none" stroke="#fff" stroke-width="5"/><path d="${wire}" fill="none" stroke="#000" stroke-width="2.5"/>${bulbs}`;
    }
    draw();
    const watch = new ResizeObserver(draw);
    watch.observe(header);
    undo.push(() => { watch.disconnect(); el.remove(); });
  }

  // Falls behind the panels, so it never covers anything you're reading
  function snowfall() {
    if (still.matches) return;
    const c = document.createElement('canvas'), g = c.getContext('2d');
    c.className = 'xmas-snow';
    c.setAttribute('aria-hidden', 'true');
    document.body.appendChild(c);
    let w, h, flakes = [], frame = 0, then = 0;
    function size() {
      const d = Math.min(devicePixelRatio || 1, 2);
      w = innerWidth; h = innerHeight;
      c.width = w * d; c.height = h * d;
      g.setTransform(d, 0, 0, d, 0, 0);
      const want = Math.min(90, Math.round(w * h / 11000));
      while (flakes.length < want) flakes.push({ x: Math.random(), y: Math.random() * h, r: 1.5 + Math.random() * 2.5, v: 18 + Math.random() * 28, p: Math.random() * 6.3 });
      flakes.length = want;
    }
    function step(now) {
      frame = requestAnimationFrame(step);
      if (now - then < 32) return; // about 30 frames a second is plenty
      const dt = Math.min((now - then) / 1000, .1);
      then = now;
      g.clearRect(0, 0, w, h);
      g.fillStyle = 'rgba(255,255,255,.9)';
      g.beginPath();
      for (const f of flakes) {
        f.y += f.v * dt;
        if (f.y > h + 5) { f.y = -5; f.x = Math.random(); }
        const x = f.x * w + Math.sin(now / 1600 + f.p) * 12;
        g.moveTo(x + f.r, f.y);
        g.arc(x, f.y, f.r, 0, 6.3);
      }
      g.fill();
    }
    size();
    addEventListener('resize', size);
    frame = requestAnimationFrame(step);
    undo.push(() => { cancelAnimationFrame(frame); removeEventListener('resize', size); c.remove(); });
  }

  function putUp() {
    root.classList.add('xmas');
    const header = document.querySelector('.site-header');
    if (header) lights(header);
    // The homepage has no header on phones, so its lights hang from the top of the screen
    if (document.querySelector('.home-layout')) {
      const rail = document.createElement('div');
      rail.className = 'xmas-rail';
      document.body.prepend(rail);
      lights(rail);
      undo.push(() => rail.remove());
    }
    snowfall();
  }
  function takeDown() {
    root.classList.remove('xmas');
    undo.forEach(f => f());
    undo = [];
  }

  function start() {
    document.querySelectorAll('.title-panel,.home-hero').forEach(p => p.classList.add('snowcap'));
    if (!off) putUp();
    const setting = document.getElementById('christmas');
    if (setting) setting.hidden = false;
    const footer = setting || document.querySelector('footer');
    if (!footer) return;
    const b = document.createElement('button');
    b.type = 'button';
    b.className = setting ? 'btn' : 'xmas-toggle';
    const label = () => { b.textContent = off ? 'Turn on Christmas decorations' : 'Turn off Christmas decorations'; };
    label();
    b.addEventListener('click', () => {
      off = !off;
      try { off ? localStorage.setItem(OFF, year) : localStorage.removeItem(OFF); } catch (e) {}
      off ? takeDown() : putUp();
      label();
    });
    footer.appendChild(b);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
