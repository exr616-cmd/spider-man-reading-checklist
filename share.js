// Draws a shareable progress card and hands it to the phone's share sheet,
// or downloads it where sharing files isn't supported.
(function () {
  var W = 1080, H = 1350, PAD = 90;
  var INK = '#000000', PAPER = '#FFFFFF', RED = '#D7261E', YELLOW = '#FFD60A', GREY = '#55554F';

  var heading = false;
  function font(size, weight) {
    return weight + ' ' + size + 'px ' + (heading ? 'Bangers, ' : '') + '"Comic Neue", sans-serif';
  }

  function useHeading(ctx, on) {
    heading = on;
    if ('letterSpacing' in ctx) ctx.letterSpacing = on ? '2px' : '0px';
  }

  function drawLogo(ctx, x, y, s) {
    var k = s / 512;
    ctx.fillStyle = INK; roundRect(ctx, x, y, s, s, 96 * k); ctx.fill();
    ctx.fillStyle = PAPER;
    ctx.fillRect(x + 76 * k, y + 76 * k, 360 * k, 160 * k);
    ctx.fillRect(x + 76 * k, y + 276 * k, 150 * k, 160 * k);
    ctx.fillStyle = RED; ctx.fillRect(x + 266 * k, y + 276 * k, 170 * k, 160 * k);
    ctx.strokeStyle = PAPER; ctx.lineWidth = 34 * k; ctx.lineCap = 'square';
    ctx.beginPath(); ctx.moveTo(x + 300 * k, y + 356 * k); ctx.lineTo(x + 340 * k, y + 396 * k); ctx.lineTo(x + 404 * k, y + 322 * k); ctx.stroke();
  }

  function roundRect(ctx, x, y, w, h, r) {
    ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
  }

  function fitText(ctx, text, maxWidth, size, weight, isHeading) {
    useHeading(ctx, isHeading);
    do { ctx.font = font(size, weight); size -= 4; } while (ctx.measureText(text).width > maxWidth && size > 20);
  }

  // card: {read, total, label, title}
  function draw(card) {
    var c = document.createElement('canvas'); c.width = W; c.height = H;
    var ctx = c.getContext('2d');
    ctx.fillStyle = PAPER; ctx.fillRect(0, 0, W, H);

    drawLogo(ctx, PAD, PAD, 84);
    ctx.fillStyle = INK; useHeading(ctx, true); ctx.font = font(52, 800); ctx.textBaseline = 'middle';
    ctx.fillText('Comic Orders', PAD + 110, PAD + 44);
    ctx.fillRect(PAD, PAD + 130, W - PAD * 2, 8);

    ctx.textBaseline = 'alphabetic';
    useHeading(ctx, false); ctx.font = font(52, 500); ctx.fillStyle = INK;
    ctx.fillText("I've read", PAD, 430);

    var big = card.read.toLocaleString();
    fitText(ctx, big, W - PAD * 2, 400, 800, true);
    ctx.fillStyle = RED; ctx.fillText(big, PAD - 8, 775);

    fitText(ctx, card.label, W - PAD * 2, 64, 700, false);
    ctx.fillStyle = INK; ctx.fillText(card.label, PAD, 900);

    var barY = 980, barH = 56, barW = W - PAD * 2, pct = card.total ? Math.min(1, card.read / card.total) : 0;
    ctx.fillStyle = PAPER; ctx.fillRect(PAD, barY, barW, barH);
    ctx.fillStyle = YELLOW; ctx.fillRect(PAD, barY, barW * pct, barH);
    ctx.strokeStyle = INK; ctx.lineWidth = 8; ctx.strokeRect(PAD + 4, barY + 4, barW - 8, barH - 8);
    useHeading(ctx, false); ctx.font = font(40, 500); ctx.fillStyle = GREY;
    ctx.fillText(Math.round(pct * 100) + '% complete', PAD, barY + barH + 60);

    ctx.fillStyle = INK; ctx.fillRect(PAD, H - PAD - 90, W - PAD * 2, 3);
    ctx.font = font(44, 700); ctx.fillText('comicorders.com', PAD, H - PAD - 10);
    ctx.font = font(36, 400); ctx.fillStyle = GREY; ctx.textAlign = 'right';
    ctx.fillText(card.title, W - PAD, H - PAD - 10);
    return c;
  }

  window.shareProgressCard = function (card, button) {
    var label = button ? button.textContent : '';
    if (button) { button.disabled = true; button.textContent = 'Making your card…'; }
    var ready = document.fonts && document.fonts.load ? Promise.all(['800 100px Bangers', '500 100px "Comic Neue"', '700 100px "Comic Neue"'].map(function (f) { return document.fonts.load(f); })).catch(function () {}) : Promise.resolve();
    ready.then(function () {
      draw(card).toBlob(function (blob) {
        var name = 'comic-orders-progress.png';
        var text = "I've read " + card.read.toLocaleString() + ' ' + card.label.replace(/^of /, 'of ') + ' on Comic Orders';
        var file = typeof File === 'function' ? new File([blob], name, { type: 'image/png' }) : null;
        var done = function () { if (button) { button.disabled = false; button.textContent = label; } };
        if (file && navigator.canShare && navigator.canShare({ files: [file] })) {
          navigator.share({ files: [file], text: text, url: 'https://comicorders.com/' }).catch(function () {}).then(done);
        } else {
          var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name;
          document.body.appendChild(a); a.click(); a.remove();
          setTimeout(function () { URL.revokeObjectURL(a.href); }, 1000); done();
        }
      }, 'image/png');
    });
  };
})();
