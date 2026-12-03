// Promise wrapper around the Pyodide worker (pattern from
// https://pyodide.org/en/stable/usage/webworker.html, workerApi.mjs).
// The worker is created lazily on first use, so Pyodide (several MB) only
// downloads when a visitor actually uses "Find Skills for Job Posting".
const FIRST_RUN_TIMEOUT_MS = 120_000; // first run downloads Python + NLTK
const LATER_RUN_TIMEOUT_MS = 30_000;

let worker = null;
let warm = false; // true after one successful run
let nextId = 0;
let lastStatus = "";
const pending = new Map();
const statusListeners = new Set();

function settle(id, value) {
  const entry = pending.get(id);
  if (!entry) return;
  clearTimeout(entry.timer);
  pending.delete(id);
  entry.resolve(value);
}

function failAll(message) {
  [...pending.keys()].forEach((id) => settle(id, { error: message, initError: true }));
}

function getWorker() {
  if (!worker) {
    worker = new Worker(new URL("./worker.mjs", import.meta.url), { type: "module" });
    worker.onmessage = (event) => {
      const msg = event.data;
      if (msg.type === "status") {
        lastStatus = msg.message;
        statusListeners.forEach((fn) => fn(msg.message));
        return;
      }
      if (msg.error) {
        if (msg.initError) reset();
        settle(msg.id, { error: msg.error, initError: Boolean(msg.initError) });
        return;
      }
      try {
        warm = true;
        settle(msg.id, { result: JSON.parse(msg.result) });
      } catch (err) {
        settle(msg.id, { error: `Unreadable result: ${err.message}` });
      }
    };
    worker.onerror = (event) => {
      const message = event.message || "The Python worker failed to start.";
      reset();
      failAll(message);
    };
  }
  return worker;
}

// Listeners also get the latest status at once, so a load started on focus is not missed.
export function onStatus(fn) {
  statusListeners.add(fn);
  if (lastStatus) fn(lastStatus);
  return () => statusListeners.delete(fn);
}

export function warmUp() {
  getWorker();
}

export function asyncRun(text) {
  const id = ++nextId;
  return new Promise((resolve) => {
    const ms = warm ? LATER_RUN_TIMEOUT_MS : FIRST_RUN_TIMEOUT_MS;
    const timer = setTimeout(() => {
      reset();
      settle(id, { error: `No answer after ${ms / 1000} s. Check your connection`, initError: true });
    }, ms);
    pending.set(id, { resolve, timer });
    getWorker().postMessage({ id, text });
  });
}

// After a loading error or a timeout, start over with a fresh worker next time.
export function reset() {
  if (worker) worker.terminate();
  worker = null;
  warm = false;
  lastStatus = "";
}
