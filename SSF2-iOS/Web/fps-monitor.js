(() => {
  const badge = document.createElement('output');
  badge.id = 'fps-monitor';
  badge.textContent = 'RAF --';
  Object.assign(badge.style, {
    position: 'fixed',
    top: 'max(8px, env(safe-area-inset-top))',
    right: '8px',
    zIndex: '2147483647',
    padding: '5px 8px',
    borderRadius: '6px',
    background: 'rgba(0,0,0,.78)',
    color: '#fff',
    font: '12px/1.2 ui-monospace, monospace',
    pointerEvents: 'none'
  });
  document.body.appendChild(badge);

  let frames = 0;
  let last = performance.now();
  function tick(now) {
    frames++;
    const elapsed = now - last;
    if (elapsed >= 1000) {
      const raf = Math.round(frames * 1000 / elapsed);
      let target = '--';
      const player = document.querySelector('ruffle-player');
      try {
        const metadata = player?.ruffle?.()?.metadata;
        if (metadata?.frameRate) target = Math.round(metadata.frameRate);
      } catch {}
      badge.textContent = target === '--' ? `RAF ${raf}` : `RAF ${raf} · GAME ${target}`;
      frames = 0;
      last = now;
    }
    requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
})();
