// Minimal deck runtime.
// Keys: → / Space / PageDown next, ← / PageUp prev, Home/End, F fullscreen,
//       S open presenter window (Korean script, timer, next slide).
(function () {
  const stage = document.getElementById('stage');
  const slides = Array.from(document.querySelectorAll('section.slide'));
  const footText = document.body.dataset.foot || '';
  const ch = ('BroadcastChannel' in window) ? new BroadcastChannel('deck-' + document.title) : null;
  let cur = 0;

  // footers + print posters
  slides.forEach((s, i) => {
    if (!s.classList.contains('nofoot')) {
      const f = document.createElement('div');
      f.className = 'foot';
      f.innerHTML = '<span>' + footText + '</span><span class="pg">' + (i + 1) + ' / ' + slides.length + '</span>';
      s.appendChild(f);
    }
    s.querySelectorAll('video[data-poster]').forEach(v => {
      const img = document.createElement('img');
      img.className = 'print-poster';
      img.src = v.dataset.poster;
      v.after(img);
      v.setAttribute('poster', v.dataset.poster);
    });
  });

  function fit() {
    const W = 1600, H = 900;
    const k = Math.min(window.innerWidth / W, window.innerHeight / H);
    stage.style.transform = 'scale(' + k + ')';
    stage.style.left = ((window.innerWidth - W * k) / 2) + 'px';
    stage.style.top = ((window.innerHeight - H * k) / 2) + 'px';
  }

  function cues(s, v) {
    const items = s.querySelectorAll('.cue[data-start]');
    if (!items.length) return;
    const t = v.currentTime;
    items.forEach(c => {
      const a = parseFloat(c.dataset.start), b = parseFloat(c.dataset.end);
      c.classList.toggle('on', t >= a && t < b);
    });
  }

  function show(i) {
    i = Math.max(0, Math.min(slides.length - 1, i));
    const prev = slides[cur];
    prev.querySelectorAll('video').forEach(v => { v.pause(); });
    prev.classList.remove('active');
    cur = i;
    const s = slides[cur];
    s.classList.add('active');
    s.querySelectorAll('video').forEach(v => {
      if (v.dataset.autoplay !== undefined) { v.currentTime = 0; v.play().catch(() => {}); }
      if (!v._cue) { v._cue = true; v.addEventListener('timeupdate', () => cues(s, v)); }
    });
    if (location.hash !== '#' + (cur + 1)) history.replaceState(null, '', '#' + (cur + 1));
    send();
  }

  function payload() {
    const s = slides[cur], nx = slides[cur + 1];
    const title = el => { if (!el) return '(end)'; const h = el.querySelector('h1,h2'); return h ? h.textContent.trim() : (el.dataset.title || ''); };
    const n = s.querySelector('aside.notes');
    return { i: cur, n: slides.length, title: title(s), next: title(nx), notes: n ? n.innerHTML : '' };
  }
  function send() { if (ch) ch.postMessage({ type: 'state', ...payload() }); }
  if (ch) ch.onmessage = e => {
    if (e.data.type === 'hello') send();
    if (e.data.type === 'go') show(cur + e.data.d);
  };

  function presenter() {
    const w = window.open('', 'presenter-' + document.title, 'width=900,height=700');
    if (!w) return;
    w.document.write(`<!doctype html><html><head><meta charset="utf-8"><title>Presenter · ${document.title}</title>
<style>body{font-family:"Malgun Gothic","Apple SD Gothic Neo","Segoe UI",sans-serif;margin:0;padding:24px 32px;color:#1A1A1A}
.top{display:flex;justify-content:space-between;align-items:baseline;border-bottom:1px solid #D8DCE2;padding-bottom:10px}
#t{font-size:22px;font-weight:700;color:#1D3557}#clk{font-size:34px;font-variant-numeric:tabular-nums}
#pg{color:#6B7280;font-size:16px}#nt{font-size:23px;line-height:1.75;margin-top:18px}
#nx{color:#6B7280;font-size:16px;margin-top:22px;border-top:1px solid #D8DCE2;padding-top:10px}
button{font-size:16px;margin-right:8px;padding:6px 14px}</style></head><body>
<div class="top"><div><div id="t"></div><div id="pg"></div></div><div id="clk">00:00</div></div>
<div id="nt"></div><div id="nx"></div>
<p><button id="pv">◀ prev</button><button id="nxb">next ▶</button><button id="rs">reset timer</button></p>
<script>
const ch=new BroadcastChannel(${JSON.stringify('deck-' + document.title)});let t0=Date.now();
ch.onmessage=e=>{const d=e.data;if(d.type!=='state')return;
document.getElementById('t').textContent=d.title;document.getElementById('pg').textContent=(d.i+1)+' / '+d.n;
document.getElementById('nt').innerHTML=d.notes||'<i>(no script)</i>';document.getElementById('nx').textContent='Next: '+d.next;};
ch.postMessage({type:'hello'});
setInterval(()=>{const s=Math.floor((Date.now()-t0)/1000);document.getElementById('clk').textContent=String(Math.floor(s/60)).padStart(2,'0')+':'+String(s%60).padStart(2,'0');},500);
document.getElementById('pv').onclick=()=>ch.postMessage({type:'go',d:-1});
document.getElementById('nxb').onclick=()=>ch.postMessage({type:'go',d:1});
document.getElementById('rs').onclick=()=>{t0=Date.now();};
document.addEventListener('keydown',e=>{if(['ArrowRight','PageDown',' '].includes(e.key))ch.postMessage({type:'go',d:1});if(['ArrowLeft','PageUp'].includes(e.key))ch.postMessage({type:'go',d:-1});});
<\/script></body></html>`);
    w.document.close();
  }

  document.addEventListener('keydown', e => {
    if (['ArrowRight', 'PageDown', ' '].includes(e.key)) { e.preventDefault(); show(cur + 1); }
    else if (['ArrowLeft', 'PageUp'].includes(e.key)) { e.preventDefault(); show(cur - 1); }
    else if (e.key === 'Home') show(0);
    else if (e.key === 'End') show(slides.length - 1);
    else if (e.key === 'f' || e.key === 'F') { if (!document.fullscreenElement) document.documentElement.requestFullscreen(); else document.exitFullscreen(); }
    else if (e.key === 's' || e.key === 'S') presenter();
  });
  // click or tap: left third of the screen = previous, elsewhere = next
  document.addEventListener('click', e => {
    if (e.target.closest('a,button,video[controls]')) return;
    if (Date.now() - swiped < 400) return;
    show(e.clientX < window.innerWidth / 3 ? cur - 1 : cur + 1);
  });
  // touch: swipe left = next, swipe right = previous
  let tx = null, ty = null, swiped = 0;
  document.addEventListener('touchstart', e => { if (e.touches.length === 1) { tx = e.touches[0].clientX; ty = e.touches[0].clientY; } }, { passive: true });
  document.addEventListener('touchend', e => {
    if (tx === null) return;
    const dx = e.changedTouches[0].clientX - tx, dy = e.changedTouches[0].clientY - ty; tx = null;
    if (Math.abs(dx) > 40 && Math.abs(dx) > 1.5 * Math.abs(dy)) { swiped = Date.now(); show(dx < 0 ? cur + 1 : cur - 1); }
  }, { passive: true });

  window.addEventListener('resize', fit);
  fit();
  slides.forEach(s => s.classList.remove('active'));
  const h = parseInt((location.hash || '#1').slice(1), 10);
  cur = 0; slides[0].classList.add('active');
  show(isNaN(h) ? 0 : h - 1);
})();
