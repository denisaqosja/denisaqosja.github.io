'use strict';
// One playback clock drives both native, unmodified videos from presentation slide 29.
(() => {
  const primary = document.querySelector('#demo-video');
  const secondary = document.querySelector('#demo-closeup');
  const scene = document.querySelector('#flight-visualisation');
  const controls = document.querySelector('#flight-playback');
  if (!primary || !secondary || !scene || !controls) return;

  const toggle = document.querySelector('#flight-toggle');
  const timeline = document.querySelector('#flight-timeline');
  const clock = document.querySelector('#flight-clock');
  const mute = document.querySelector('#flight-mute');
  const volume = document.querySelector('#flight-volume');
  const rate = document.querySelector('#flight-rate');
  const fullscreen = document.querySelector('#flight-fullscreen');
  const status = document.querySelector('#flight-status');
  let wantsPlayback = false;
  let ignoredPauses = 0;
  let starting = false;
  let secondaryRequested = false;
  let lastPredictionSecond = -1;
  const clamp = (value, low, high) => Math.min(high, Math.max(low, value));
  const duration = () => Number.isFinite(primary.duration) ? primary.duration : 38.250667;
  const timecode = time => `${Math.floor(Math.max(0, time) / 60)}:${String(Math.floor(Math.max(0, time) % 60)).padStart(2, '0')}`;
  const ready = () => !document.hidden && primary.readyState >= 3 && secondary.readyState >= 3 && !primary.seeking && !secondary.seeking;

  function updateControls() {
    toggle.textContent = wantsPlayback ? 'Pause' : primary.ended ? 'Replay' : 'Play';
    toggle.setAttribute('aria-label', `${toggle.textContent} flight video`);
    timeline.max = duration();
    timeline.value = primary.currentTime;
    timeline.disabled = primary.readyState < 1;
    timeline.setAttribute('aria-valuetext', `${timecode(primary.currentTime)} of ${timecode(duration())}`);
    clock.textContent = `${timecode(primary.currentTime)} / ${timecode(duration())}`;
    mute.textContent = primary.muted ? 'Unmute' : 'Mute';
    mute.setAttribute('aria-pressed', String(primary.muted));
    volume.value = primary.volume;
    rate.value = String(primary.playbackRate);
    scene.setAttribute('aria-busy', String(wantsPlayback && !ready()));
  }

  function pausePair() {
    // Distinguish buffering/seek pauses from the viewer's explicit pause action.
    if (!primary.paused) { ignoredPauses += 1; primary.pause(); }
    secondary.pause();
  }

  function alignSecondary(force = false) {
    if (secondary.readyState < 1) return false;
    const end = Number.isFinite(secondary.duration) ? secondary.duration : duration();
    const target = clamp(primary.currentTime, 0, end);
    if (Math.abs(secondary.currentTime - target) > (force ? 0.001 : 0.02)) secondary.currentTime = target;
    return !secondary.seeking;
  }

  function playbackFailed(error) {
    if (error?.name === 'AbortError') return; // Normal when a loading/seek pause interrupts play().
    wantsPlayback = false;
    pausePair();
    status.textContent = 'The flight video could not be played. Please try again.';
    status.hidden = false;
    updateControls();
  }

  function startPair() {
    if (!wantsPlayback || starting || document.hidden) return;
    starting = true;
    secondary.playbackRate = primary.playbackRate;
    const attempts = [primary, secondary].map(media => {
      if (!media.paused) return Promise.resolve();
      try { return Promise.resolve(media.play()).catch(playbackFailed); }
      catch (error) { playbackFailed(error); return Promise.resolve(); }
    });
    Promise.all(attempts).finally(() => {
      starting = false;
      if (wantsPlayback && ready() && (primary.paused || secondary.paused)) resumeWhenReady();
      updateControls();
    });
  }

  function resumeWhenReady() {
    if (!wantsPlayback || !ready()) return;
    if (!alignSecondary()) { pausePair(); return; }
    startPair();
  }

  function requestPlayback() {
    status.hidden = true;
    wantsPlayback = true;
    primary.preload = 'auto';
    secondary.preload = 'auto';
    if (!secondaryRequested || secondary.error) {
      secondaryRequested = true;
      secondary.load();
    }
    if (primary.error) primary.load();
    alignSecondary(true);
    // Start from the user gesture; waiting events hold both until both can render.
    startPair();
    updateControls();
  }

  function holdForBuffering() {
    if (wantsPlayback) pausePair();
    updateControls();
  }

  function synchroniseFrame() {
    const second = Math.floor(primary.currentTime);
    if (second !== lastPredictionSecond) {
      lastPredictionSecond = second;
      primary.dispatchEvent(new Event('flightframe'));
    }
    if (wantsPlayback && !primary.paused && ready()) {
      const delta = primary.currentTime - secondary.currentTime;
      if (Math.abs(delta) > 0.12) {
        pausePair();
        alignSecondary(true);
        resumeWhenReady();
      } else {
        // Small clock drift is corrected smoothly; large drift is sought explicitly.
        const correction = Math.abs(delta) < 0.008 ? 0 : clamp(delta * 2, -0.08, 0.08);
        secondary.playbackRate = primary.playbackRate * (1 + correction);
        if (secondary.paused) resumeWhenReady();
      }
    }
    updateControls();
  }

  primary.addEventListener('play', () => {
    if (primary.paused) return; // A queued play event may outlive a pause or failed start.
    wantsPlayback = true;
    if (!secondaryRequested) { secondaryRequested = true; secondary.preload = 'auto'; secondary.load(); }
    if (!ready()) pausePair(); else resumeWhenReady();
    updateControls();
  });
  primary.addEventListener('pause', () => {
    if (ignoredPauses) ignoredPauses -= 1;
    else wantsPlayback = false;
    secondary.pause();
    updateControls();
  });
  primary.addEventListener('seeking', () => {
    pausePair();
    alignSecondary(true);
    updateControls();
  });
  primary.addEventListener('seeked', () => { alignSecondary(); resumeWhenReady(); synchroniseFrame(); });
  secondary.addEventListener('loadedmetadata', () => { alignSecondary(true); resumeWhenReady(); });
  secondary.addEventListener('seeking', pausePair);
  secondary.addEventListener('seeked', () => { resumeWhenReady(); updateControls(); });
  [primary, secondary].forEach(media => {
    media.addEventListener('waiting', holdForBuffering);
    media.addEventListener('stalled', () => { if (media.readyState < 3) holdForBuffering(); });
    media.addEventListener('canplay', () => { resumeWhenReady(); updateControls(); });
    media.addEventListener('error', () => playbackFailed());
  });
  primary.addEventListener('loadedmetadata', updateControls);
  primary.addEventListener('timeupdate', synchroniseFrame);
  primary.addEventListener('ratechange', () => { secondary.playbackRate = primary.playbackRate; updateControls(); });
  primary.addEventListener('volumechange', updateControls);
  primary.addEventListener('ended', () => { wantsPlayback = false; secondary.pause(); alignSecondary(true); updateControls(); });
  secondary.addEventListener('ended', () => {
    if (wantsPlayback && !primary.ended) { pausePair(); alignSecondary(true); resumeWhenReady(); }
  });

  toggle.addEventListener('click', () => {
    if (wantsPlayback) { wantsPlayback = false; pausePair(); updateControls(); }
    else if (primary.ended) document.querySelector('#replay-video').click();
    else requestPlayback();
  });
  timeline.addEventListener('input', () => {
    primary.currentTime = clamp(Number(timeline.value), 0, duration());
    alignSecondary(true);
    synchroniseFrame();
  });
  mute.addEventListener('click', () => { primary.muted = !primary.muted; updateControls(); });
  volume.addEventListener('input', () => { primary.volume = Number(volume.value); primary.muted = primary.volume === 0; updateControls(); });
  rate.addEventListener('change', () => { primary.playbackRate = Number(rate.value); secondary.playbackRate = primary.playbackRate; });
  document.querySelector('#replay-video').addEventListener('click', requestPlayback);
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) pausePair(); else { alignSecondary(); resumeWhenReady(); }
  });

  if (scene.requestFullscreen) {
    fullscreen.addEventListener('click', () => {
      const action = document.fullscreenElement === scene ? document.exitFullscreen() : scene.requestFullscreen();
      Promise.resolve(action).catch(() => fullscreen.focus());
    });
    document.addEventListener('fullscreenchange', () => {
      fullscreen.textContent = document.fullscreenElement === scene ? 'Exit fullscreen' : 'Fullscreen';
    });
  } else fullscreen.hidden = true;

  secondary.muted = true;
  secondary.defaultMuted = true;
  primary.controls = false;
  controls.hidden = false;
  scene.classList.add('two-view-ready');
  updateControls();
  if (primary.requestVideoFrameCallback) {
    const tick = () => { synchroniseFrame(); primary.requestVideoFrameCallback(tick); };
    primary.requestVideoFrameCallback(tick);
  } else window.setInterval(synchroniseFrame, 100);
})();
