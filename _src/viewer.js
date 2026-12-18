// Home viewer bootstrap: shows a still poster and loads three.js and the scan only when asked
const root = document.getElementById('sv');
if (root && !root.classList.contains('sv-empty')) boot(root);

function boot(root) {
  const items = [...root.querySelectorAll('.sv-item')];
  const poster = root.querySelector('.sv-poster');
  const go = root.querySelector('.sv-go');
  const goSize = go.querySelector('span');
  let active = items[0];
  let core = null, starting = false;

  const narrow = matchMedia('(max-width: 35.99rem)');
  const mb = (b) => (b / 1048576).toFixed(1) + ' MB';
  const fmt = (n) => n >= 1e6 ? (n / 1e6).toFixed(2).replace(/\.?0+$/, '') + 'M' : n >= 1e3 ? Math.round(n / 1e3) + 'k' : String(n);
  const titleEl = root.querySelector('.sv-title');
  const statsEl = root.querySelector('.sv-stats');
  const linkEl = root.querySelector('.sv-link');
  const dlEl = root.querySelector('.sv-dl');

  // the same info box the live viewer shows, filled from numbers measured at build time
  function info(btn) {
    const d = btn.dataset;
    titleEl.textContent = btn.querySelector('b').textContent;
    const parts = (d.meta || '').split('|').filter(Boolean);
    if (+d.tris) parts.push(fmt(+d.tris) + ' tris', fmt(+d.verts) + ' verts');
    if (+d.tex) parts.push((+d.tex >= 1024 ? Math.round(+d.tex / 1024) + 'K' : d.tex + 'px') + ' textures');
    if (+d.size) parts.push(mb(+d.size));
    statsEl.innerHTML = '';
    parts.forEach(t => { const li = document.createElement('li'); li.textContent = t; statsEl.appendChild(li); });
    if (d.href) { linkEl.href = d.href; linkEl.hidden = false; } else linkEl.hidden = true;
    dlEl.href = d.src;
    dlEl.setAttribute('download', d.src.split('?')[0].split('/').pop());
    dlEl.textContent = +d.size ? 'Download .glb (' + mb(+d.size) + ')' : 'Download .glb';
    dlEl.hidden = false;
  }

  function show(btn) {
    active = btn;
    items.forEach(b => b.setAttribute('aria-pressed', String(b === btn)));
    poster.src = narrow.matches ? btn.dataset.thumb : btn.dataset.poster;
    poster.alt = btn.querySelector('b').textContent + ', still preview';
    goSize.textContent = btn.dataset.size ? mb(+btn.dataset.size) : '';
    info(btn);
  }

  items.forEach(b => b.addEventListener('click', () => (core ? core.select(b) : show(b))));

  go.addEventListener('click', async () => {
    if (starting) return;
    starting = true;
    go.disabled = true;
    go.firstChild.textContent = 'Loading viewer ';
    try {
      const m = await import('./viewer-core.js?v=' + root.dataset.ver);
      core = m.start(root);
      if (!core) return;
      go.hidden = true;
      core.select(active);
    } catch (e) {
      console.error(e);
      go.disabled = false; starting = false;
      go.firstChild.textContent = 'Could not load, try again ';
    }
  });

  if (items.length) show(items[0]);
}
