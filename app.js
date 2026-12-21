(() => {
  const dialog = document.querySelector('#work-dialog');
  if (typeof dialog?.showModal !== 'function') return;
  const image = dialog.querySelector('[data-dialog-image]');
  const caption = dialog.querySelector('[data-dialog-caption]');
  const close = dialog.querySelector('[data-dialog-close]');
  const prev = dialog.querySelector('[data-prev]');
  const next = dialog.querySelector('[data-next]');
  const works = [...document.querySelectorAll('[data-work]')].filter(work => work.dataset.src);
  if (!image || !caption || !close || !works.length) return;
  let current = 0, opener = null, startedOutside = false;
  if (prev) prev.disabled = works.length < 2;
  if (next) next.disabled = works.length < 2;
  function render(index) {
    current = (index + works.length) % works.length;
    const {src, alt, caption: label} = works[current].dataset;
    image.alt = alt ?? ''; image.src = src; caption.textContent = label ?? '';
  }
  works.forEach((work, i) => work.addEventListener('click', event => {
    if (event.defaultPrevented || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || dialog.open) return;
    event.preventDefault(); opener = work; render(i); dialog.showModal(); close.focus({preventScroll:true});
  }));
  close.addEventListener('click', () => dialog.close());
  dialog.querySelector('.dialog-contact')?.addEventListener('click', () => { opener = null; dialog.close(); });
  prev?.addEventListener('click', () => { if (works.length > 1) render(current - 1); });
  next?.addEventListener('click', () => { if (works.length > 1) render(current + 1); });
  dialog.addEventListener('keydown', event => {
    if (works.length < 2 || event.defaultPrevented || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    if (!['ArrowLeft', 'ArrowRight'].includes(event.key)) return;
    event.preventDefault(); render(current + (event.key === 'ArrowLeft' ? -1 : 1));
  });
  const outside = event => {
    const rect = dialog.getBoundingClientRect();
    return event.target === dialog && (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom);
  };
  dialog.addEventListener('pointerdown', event => { startedOutside = outside(event); });
  dialog.addEventListener('pointercancel', () => { startedOutside = false; });
  dialog.addEventListener('click', event => { if (startedOutside && outside(event)) dialog.close(); startedOutside = false; });
  dialog.addEventListener('close', () => {
    startedOutside = false; const previous = opener; opener = null;
    if (previous?.isConnected) previous.focus({preventScroll:true});
  });
})();
