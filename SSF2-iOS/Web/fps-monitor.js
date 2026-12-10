(() => {
  const webviewLabel = document.getElementById("webview-fps");
  const swfLabel = document.getElementById("swf-fps");
  if (!webviewLabel || !swfLabel) return;

  // This counts WebView requestAnimationFrame callbacks, not individual SWF frames.
  let frames = 0;
  let windowStart = 0;
  let attachedPlayer = null;

  function readMovieRate(player) {
    try {
      const rate = player.ruffle().metadata?.frameRate;
      if (Number.isFinite(rate) && rate > 0) {
        swfLabel.textContent = `SWF TARGET ${rate.toFixed(0)} FPS`;
      }
    } catch (_) {
      // Metadata is not available until Ruffle has loaded the movie.
    }
  }

  function attachPlayer() {
    const player = document.querySelector("ruffle-player");
    if (!player || player === attachedPlayer) return;
    attachedPlayer = player;
    player.addEventListener("loadedmetadata", () => readMovieRate(player));
    readMovieRate(player);
  }

  function tick(now) {
    attachPlayer();
    if (windowStart === 0) windowStart = now;
    frames += 1;
    const elapsed = now - windowStart;
    if (elapsed >= 1000) {
      const fps = Math.round((frames * 1000) / elapsed);
      webviewLabel.textContent = `WEBVIEW RAF ${fps} FPS`;
      frames = 0;
      windowStart = now;
    }
    requestAnimationFrame(tick);
  }

  requestAnimationFrame(tick);
})();
