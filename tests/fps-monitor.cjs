const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");

const source = fs.readFileSync(__dirname + "/../SSF2-iOS/Web/fps-monitor.js", "utf8");
const labels = {
  "webview-fps": { textContent: "" },
  "swf-fps": { textContent: "" }
};
const callbacks = [];
const listeners = {};
const player = {
  addEventListener(name, callback) { listeners[name] = callback; },
  ruffle() { return { metadata: { frameRate: 60 } }; }
};
vm.runInNewContext(source, {
  document: {
    getElementById: id => labels[id],
    querySelector: selector => selector === "ruffle-player" ? player : null
  },
  requestAnimationFrame: callback => callbacks.push(callback),
  Number,
  Math
});
assert.equal(labels["swf-fps"].textContent, "SWF TARGET 60 FPS");
assert.equal(typeof listeners.loadedmetadata, "function");
callbacks.shift()(0);
callbacks.shift()(500);
callbacks.shift()(1000);
assert.equal(labels["webview-fps"].textContent, "WEBVIEW RAF 3 FPS");
console.log("PASS: WebView RAF counter and Ruffle SWF frame-rate metadata");
