// Promise wrapper around the Pyodide worker (pattern from
// https://pyodide.org/en/stable/usage/webworker.html, workerApi.mjs).
// The worker is created lazily on first use, so Pyodide (several MB) only
// downloads when a visitor actually uses "Find Skills for Job Posting".
let worker = null;
let nextId = 0;
const pending = new Map();
const statusListeners = new Set();

function getWorker() {
  if (!worker) {
    worker = new Worker(new URL("./worker.mjs", import.meta.url), { type: "module" });
    worker.onmessage = (event) => {
      const msg = event.data;
      if (msg.type === "status") {
        statusListeners.forEach((fn) => fn(msg.message));
        return;
      }
      const entry = pending.get(msg.id);
      if (!entry) return;
      pending.delete(msg.id);
      if (msg.error) entry.resolve({ error: msg.error });
      else entry.resolve({ result: JSON.parse(msg.result) });
    };
    worker.onerror = (event) => {
      const message = event.message || "The Python worker failed to start.";
      pending.forEach((entry) => entry.resolve({ error: message }));
      pending.clear();
      worker = null;
    };
  }
  return worker;
}

export function onStatus(fn) {
  statusListeners.add(fn);
  return () => statusListeners.delete(fn);
}

export function warmUp() {
  getWorker();
}

export function asyncRun(text) {
  const id = ++nextId;
  return new Promise((resolve) => {
    pending.set(id, { resolve });
    getWorker().postMessage({ id, text });
  });
}

// After an error (for example the CDN was unreachable), start over with a fresh worker.
export function reset() {
  if (worker) worker.terminate();
  worker = null;
  pending.forEach((entry) => entry.resolve({ error: "Reset" }));
  pending.clear();
}
