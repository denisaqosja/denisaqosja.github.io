const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const flush = async () => { for (let i = 0; i < 12; i++) await Promise.resolve(); };
class Element {
  constructor() { this.events = {}; this.attrs = {}; this.value = '0'; this.textContent = ''; this.hidden = false; this.classList = new Set(); }
  addEventListener(type, fn) { (this.events[type] ??= []).push(fn); }
  dispatchEvent(event) { event.target ??= this; for (const fn of this.events[event.type] || []) fn(event); return true; }
  emit(type) { this.dispatchEvent({ type }); }
  click() { this.emit('click'); }
  setAttribute(name, value) { this.attrs[name] = value; }
  removeAttribute(name) { delete this.attrs[name]; }
  focus() { this.focused = true; }
  querySelector() { return null; }
  closest() { return null; }
  showModal() { this.open = true; }
  close() { this.open = false; this.emit('close'); }
}
class Media extends Element {
  constructor() {
    super(); this._time = 0; this.paused = true; this.seeking = false; this.readyState = 4;
    this.duration = 38.250667; this.playbackRate = 1; this.volume = 1; this.muted = false;
    this.ended = false; this.pendingPlays = []; this.error = null; this.controls = true;
  }
  get currentTime() { return this._time; }
  set currentTime(value) {
    this._time = value; this.ended = false; this.seeking = true; this.readyState = 2;
    queueMicrotask(() => this.emit('seeking'));
    queueMicrotask(() => { this.seeking = false; this.readyState = 4; this.emit('seeked'); this.emit('canplay'); this.resolvePlays(); });
  }
  play() {
    if (this.failNextPlay) { const error = this.failNextPlay; this.failNextPlay = null; return Promise.reject(error); }
    if (this.paused) { this.paused = false; queueMicrotask(() => this.emit('play')); }
    return new Promise((resolve, reject) => {
      this.pendingPlays.push({ resolve, reject });
      queueMicrotask(() => this.resolvePlays());
    });
  }
  resolvePlays() {
    if (!this.paused && this.readyState >= 3 && !this.seeking) for (const p of this.pendingPlays.splice(0)) p.resolve();
  }
  pause() {
    if (this.paused) return;
    this.paused = true;
    for (const p of this.pendingPlays.splice(0)) p.reject({ name: 'AbortError' });
    queueMicrotask(() => this.emit('pause'));
  }
  load() {
    this.readyState = 0; this.error = null; this._time = 0;
    queueMicrotask(() => { this.readyState = 1; this.emit('loadedmetadata'); });
    queueMicrotask(() => { this.readyState = 4; this.emit('canplay'); this.resolvePlays(); });
  }
  requestVideoFrameCallback(fn) { this.frameCallback = fn; }
  frame(time) { this._time = time; const fn = this.frameCallback; this.frameCallback = null; fn?.(0, { mediaTime: time }); }
}
function setup() {
  const ids = ['figure-dialog', 'dialog-image', 'original-image', 'dialog-caption', 'close-dialog', 'demo-video', 'demo-closeup', 'prediction-slider', 'follow-video', 'prediction-frame', 'prediction-time', 'prediction-link', 'replay-video', 'flight-visualisation', 'flight-playback', 'flight-toggle', 'flight-timeline', 'flight-clock', 'flight-mute', 'flight-volume', 'flight-rate', 'flight-fullscreen', 'flight-status'];
  const nodes = Object.fromEntries(ids.map(id => [id, ['demo-video', 'demo-closeup'].includes(id) ? new Media() : new Element()]));
  const document = new Element(); document.hidden = false; document.fullscreenElement = null;
  document.querySelector = query => nodes[query.slice(1)] || null;
  const link = new Element(); link.href = 'assets/test.svg'; link.querySelector = () => ({ alt: 'Test scientific figure' });
  document.querySelectorAll = query => query === '.figure-link' ? [link] : [];
  nodes['flight-visualisation'].requestFullscreen = () => { document.fullscreenElement = nodes['flight-visualisation']; document.emit('fullscreenchange'); return Promise.resolve(); };
  document.exitFullscreen = () => { document.fullscreenElement = null; document.emit('fullscreenchange'); return Promise.resolve(); };
  const context = { document, window: { setInterval() {} }, Event: class { constructor(type) { this.type = type; } }, console };
  vm.createContext(context);
  for (const file of ['main.js', 'flight-views.js']) vm.runInContext(fs.readFileSync(path.join(__dirname, '../assets/js', file), 'utf8'), context);
  return { nodes, document, link, primary: nodes['demo-video'], secondary: nodes['demo-closeup'] };
}
test('shared controls start and pause both views; predictions follow the primary clock', async () => {
  const { nodes, primary, secondary } = setup();
  assert.equal(primary.controls, false); assert.equal(secondary.muted, true);
  nodes['flight-toggle'].click(); await flush();
  assert.equal(primary.paused, false); assert.equal(secondary.paused, false);
  secondary._time = 12.01; primary.frame(12.01);
  assert.match(nodes['prediction-frame'].src, /12-en\.svg$/);
  nodes['flight-toggle'].click(); await flush();
  assert.equal(primary.paused, true); assert.equal(secondary.paused, true);
});
test('a paused seek updates both views and predictions without starting playback', async () => {
  const { nodes, primary, secondary } = setup();
  nodes['flight-timeline'].value = '17.5'; nodes['flight-timeline'].emit('input'); await flush();
  assert.equal(primary.currentTime, 17.5); assert.equal(secondary.currentTime, 17.5);
  assert.equal(primary.paused, true); assert.equal(secondary.paused, true);
  assert.match(nodes['prediction-frame'].src, /17-en\.svg$/);
});
test('seeking during playback resumes both at the new timestamp', async () => {
  const { nodes, primary, secondary } = setup();
  nodes['flight-toggle'].click(); await flush();
  nodes['flight-timeline'].value = '23.75'; nodes['flight-timeline'].emit('input'); await flush();
  assert.equal(primary.currentTime, 23.75); assert.equal(secondary.currentTime, 23.75);
  assert.equal(primary.paused, false); assert.equal(secondary.paused, false);
});
test('buffering in either view pauses the pair and resumes them together', async () => {
  for (const role of ['primary', 'secondary']) {
    const env = setup(); const { nodes, primary, secondary } = env;
    nodes['flight-toggle'].click(); await flush();
    env[role].readyState = 2; env[role].emit('waiting'); await flush();
    assert.equal(primary.paused, true); assert.equal(secondary.paused, true);
    env[role].readyState = 4; env[role].emit('canplay'); await flush();
    assert.equal(primary.paused, false); assert.equal(secondary.paused, false);
  }
});
test('an explicit pause while buffering prevents automatic restart', async () => {
  const { nodes, primary, secondary } = setup();
  nodes['flight-toggle'].click(); await flush();
  secondary.readyState = 2; secondary.emit('waiting'); await flush();
  nodes['flight-toggle'].click(); await flush();
  secondary.readyState = 4; secondary.emit('canplay'); await flush();
  assert.equal(primary.paused, true); assert.equal(secondary.paused, true);
});
test('small drift changes only the secondary rate; large drift is realigned', async () => {
  const { nodes, primary, secondary } = setup();
  nodes['flight-toggle'].click(); await flush();
  secondary._time = 9.97; primary.frame(10);
  assert.ok(secondary.playbackRate > 1); assert.equal(primary.playbackRate, 1);
  secondary._time = 10.1; primary.frame(11); await flush();
  assert.equal(secondary.currentTime, 11); assert.equal(primary.paused, false); assert.equal(secondary.paused, false);
});
test('prediction inspection/following and replay retain their existing behaviour', async () => {
  const { nodes, primary, secondary } = setup();
  nodes['flight-toggle'].click(); await flush();
  nodes['prediction-slider'].value = '37'; nodes['prediction-slider'].emit('input');
  secondary._time = 20; primary.frame(20);
  assert.match(nodes['prediction-frame'].src, /37-en\.svg$/);
  nodes['follow-video'].click(); assert.match(nodes['prediction-frame'].src, /20-en\.svg$/);
  nodes['replay-video'].click(); await flush();
  assert.equal(primary.currentTime, 0); assert.equal(secondary.currentTime, 0);
  assert.equal(primary.paused, false); assert.equal(secondary.paused, false);
  assert.match(nodes['prediction-frame'].src, /00-en\.svg$/);
});
test('end-of-sequence clamps predictions to 38 and replay resets both views', async () => {
  const { nodes, primary, secondary } = setup();
  nodes['flight-toggle'].click(); await flush();
  primary._time = primary.duration; primary.ended = true; primary.paused = true; primary.emit('ended'); await flush();
  assert.equal(secondary.paused, true); assert.match(nodes['prediction-frame'].src, /38-en\.svg$/);
  nodes['flight-toggle'].click(); await flush();
  assert.equal(primary.currentTime, 0); assert.equal(secondary.currentTime, 0);
  assert.equal(primary.paused, false); assert.equal(secondary.paused, false);
});
test('muting/volume affects only primary audio; speed applies to both views', () => {
  const { nodes, primary, secondary } = setup();
  nodes['flight-mute'].click(); assert.equal(primary.muted, true); assert.equal(secondary.muted, true);
  nodes['flight-volume'].value = '0.5'; nodes['flight-volume'].emit('input'); assert.equal(primary.volume, 0.5); assert.equal(primary.muted, false); assert.equal(secondary.muted, true);
  nodes['flight-rate'].value = '1.5'; nodes['flight-rate'].emit('change'); assert.equal(primary.playbackRate, 1.5); assert.equal(secondary.playbackRate, 1.5);
});
test('fullscreen targets the complete scene; enlarged scientific figures still work', async () => {
  const { nodes, document, link } = setup();
  nodes['flight-fullscreen'].click(); await flush(); assert.equal(document.fullscreenElement, nodes['flight-visualisation']);
  nodes['flight-fullscreen'].click(); await flush(); assert.equal(document.fullscreenElement, null);
  let prevented = false; link.dispatchEvent({ type: 'click', preventDefault() { prevented = true; } });
  assert.ok(prevented); assert.equal(nodes['figure-dialog'].open, true);
  nodes['close-dialog'].click(); assert.equal(nodes['figure-dialog'].open, false); assert.equal(link.focused, true);
});
test('hidden-tab suspension preserves play intent and realigns on return', async () => {
  const { nodes, document, primary, secondary } = setup();
  nodes['flight-toggle'].click(); await flush();
  document.hidden = true; document.emit('visibilitychange'); await flush();
  assert.equal(primary.paused, true); assert.equal(secondary.paused, true);
  document.hidden = false; document.emit('visibilitychange'); await flush();
  assert.equal(primary.paused, false); assert.equal(secondary.paused, false);
});
test('a failed start stops both views and cannot be revived by a stale play event', async () => {
  const { nodes, primary, secondary } = setup();
  secondary.failNextPlay = { name: 'NotAllowedError' };
  nodes['flight-toggle'].click(); await flush();
  assert.equal(primary.paused, true); assert.equal(secondary.paused, true);
  assert.equal(nodes['flight-status'].hidden, false); assert.equal(nodes['flight-toggle'].textContent, 'Play');
  nodes['flight-toggle'].click(); await flush(); assert.equal(primary.paused, false); assert.equal(secondary.paused, false);
});
