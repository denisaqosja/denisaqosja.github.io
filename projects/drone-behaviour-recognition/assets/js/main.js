'use strict';
// Display terminology only; dataset IDs, class indices and prediction order stay unchanged.
const DISPLAY_LABELS = Object.freeze({
  "aufRadarZu": "Towards radar",
  "aufradarZu": "Towards radar",
  "steigen": "Ascending",
  "hover": "Hover",
  "tangential": "Tangential",
  "accelerate": "Transition",
  "steady": "Steady",
  "Climb": "Ascending",
  "Towards": "Translational (towards radar)",
  "Accelerate": "Transition",
  "Translational": "Towards radar",
  "Accelerating": "Transition"
});
document.querySelectorAll('[data-class-label]').forEach(element => {
  const label = DISPLAY_LABELS[element.dataset.classLabel];
  if (label) element.textContent = label;
});
// Figures remain ordinary image links when JavaScript is unavailable.
const dialog = document.querySelector('#figure-dialog');
let lastFigureLink;
function closeFigure() { if (dialog.open) dialog.close(); }
if (dialog && typeof dialog.showModal === 'function') {
  document.querySelectorAll('.figure-link').forEach(link => {
    link.addEventListener('click', event => {
      event.preventDefault();
      lastFigureLink = link;
      const image = link.querySelector('img');
      document.querySelector('#dialog-image').src = link.href;
      document.querySelector('#dialog-image').alt = image.alt;
      document.querySelector('#original-image').href = link.href;
      document.querySelector('#dialog-caption').textContent = link.closest('figure')?.querySelector('figcaption')?.textContent || image.alt;
      dialog.showModal();
      document.querySelector('#close-dialog').focus();
    });
  });
  document.querySelector('#close-dialog').addEventListener('click', closeFigure);
  dialog.addEventListener('click', event => { if (event.target === dialog) { const r = dialog.getBoundingClientRect(); if(event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) closeFigure(); } });
  dialog.addEventListener('close', () => lastFigureLink?.focus());
}
// The source animation has a frame at each integer second, t = 0 ... 38.
const video = document.querySelector('#demo-video');
const slider = document.querySelector('#prediction-slider');
const follow = document.querySelector('#follow-video');
const prediction = document.querySelector('#prediction-frame');
let followsVideo = true;
let currentFrame = 0;
function showFrame(second) {
  const frame = Math.max(0, Math.min(38, Math.floor(Number(second) || 0)));
  slider.value = frame;
  document.querySelector('#prediction-time').value = `${frame} s`;
  if (frame === currentFrame) return;
  currentFrame = frame;
  const source = `assets/figures/results/prediction-frames/${String(frame).padStart(2, '0')}-en.svg`;
  prediction.src = source;
  prediction.alt = `Manoeuvre and phase probability bars at ${frame} seconds`;
  document.querySelector('#prediction-link').href = source;
}
function setFollowing(value) {
  followsVideo = value;
  follow.setAttribute('aria-pressed', String(value));
  follow.textContent = value ? 'Following video' : 'Follow video';
}
if (video && slider) {
  ['timeupdate', 'seeked', 'ended', 'flightframe'].forEach(event => video.addEventListener(event, () => { if (followsVideo) showFrame(video.currentTime); }));
  slider.addEventListener('input', () => { setFollowing(false); showFrame(slider.value); });
  follow.addEventListener('click', () => { setFollowing(!followsVideo); if (followsVideo) showFrame(video.currentTime); });
  document.querySelector('#replay-video').addEventListener('click', () => {
    setFollowing(true); video.currentTime = 0; showFrame(0);
    video.play().catch(() => { video.focus(); });
  });
}
