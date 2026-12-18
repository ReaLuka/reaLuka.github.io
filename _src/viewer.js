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

  function show(btn) {
    active = btn;
    items.forEach(b => b.setAttribute('aria-pressed', String(b === btn)));
    poster.src = narrow.matches ? btn.dataset.thumb : btn.dataset.poster;
    poster.alt = btn.querySelector('b').textContent + ', still preview';
    goSize.textContent = btn.dataset.size ? mb(+btn.dataset.size) : '';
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
