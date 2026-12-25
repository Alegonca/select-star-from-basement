// The game's engine room: Python (Pyodide) and DuckDB, both compiled for the browser, in a thread of their own.
import { loadPyodide } from "./engine/pyodide.mjs";

const here = new URL(".", import.meta.url).href;
const download = self.fetch.bind(self);
const got = new Map();

self.toPage = (t, v) => postMessage({ t, v });
let waiting = null;
self.fromPage = (prompt, kind) => new Promise((ok) => { waiting = ok; postMessage({ t: "ask", v: prompt, kind }); });

onmessage = ({ data }) => {
  if (data.t === "init") start(data).catch((e) => postMessage({ t: "failed", v: String(e && e.message || e) }));
  else if (data.t === "line" && waiting) { const ok = waiting; waiting = null; ok(data.v); }
};

// The files are kept by the browser under the version's name, so a second visit does not download them again.
async function fetchAll(manifest) {
  let shelf = null;
  try {
    shelf = await caches.open("basement-" + manifest.version);
    for (const k of await caches.keys()) if (k.startsWith("basement-") && k !== "basement-" + manifest.version) await caches.delete(k);
  } catch { /* no shelf here: the browser's ordinary cache will do */ }
  const total = manifest.files.reduce((n, f) => n + f.sent, 0);
  let done = 0;
  await Promise.all(manifest.files.map(async ({ name, size }) => {
    const url = `${here}${name}.gz?v=${manifest.version}`;
    let res = shelf && await shelf.match(url).catch(() => null);
    const kept = !!res;
    if (!res) res = await download(url);
    if (!res.ok) throw new Error(`${name}: ${res.status}`);
    const copy = shelf && !kept ? res.clone() : null, chunks = [];
    for (const r = res.body.getReader(); ;) {
      const { done: end, value } = await r.read();
      if (end) break;
      chunks.push(value);
      done += value.length;
      postMessage({ t: "load", v: Math.min(1, done / total) });
    }
    let blob = new Blob(chunks);
    const head = new Uint8Array(await blob.slice(0, 2).arrayBuffer());
    // a server may have unpacked it on the way: look before unpacking
    if (head[0] === 0x1f && head[1] === 0x8b) blob = await new Response(blob.stream().pipeThrough(new DecompressionStream("gzip"))).blob();
    if (blob.size !== size) throw new Error(`${name} arrived incomplete`);
    got.set(name, new Uint8Array(await blob.arrayBuffer()));
    if (copy) await shelf.put(url, copy).catch(() => {});
  }));
}

const take = (name) => { const b = got.get(name); got.delete(name); return b; };
const takeText = (name) => JSON.parse(new TextDecoder().decode(take(name)));

function lay(FS, root, files) {
  const made = new Set();
  for (const [path, text] of Object.entries(files)) {
    const full = root + "/" + path, dir = full.slice(0, full.lastIndexOf("/"));
    if (!made.has(dir)) { FS.mkdirTree(dir); made.add(dir); }
    FS.writeFile(full, text);
  }
}

async function start({ cols, rows, save }) {
  const manifest = await (await download(here + "manifest.json", { cache: "no-cache" })).json();
  await fetchAll(manifest);
  postMessage({ t: "stage", v: "warm" });
  // Pyodide asks for its own files; it is given the ones already here
  self.fetch = (url, opt) => {
    if (String(url.url || url).startsWith("data:")) return Promise.resolve(new Response(""));      // the library archive it would look for
    const name = String(url.url || url).replace(here, "");
    return got.has(name) ? Promise.resolve(new Response(take(name), { headers: { "Content-Type": name.endsWith(".wasm") ? "application/wasm" : "application/json" } })) : download(url, opt);
  };
  const py = await loadPyodide({
    indexURL: here + "engine/",
    stdLibURL: "data:,",                       // the library is laid out as plain files below
    env: { HOME: "/home/player", PYTHONPATH: "/lib/python3.14", COLUMNS: String(cols), LINES: String(rows) },
    fsInit: (FS) => lay(FS, "/lib/python3.14", takeText("engine/python-library.json")),
  });
  const site = "/lib/python3.14/site-packages", so = site + "/_duckdb.cpython-314-wasm32-emscripten.so";
  lay(py.FS, site, takeText("engine/duckdb-library.json"));
  py.FS.writeFile(so, take("engine/duckdb.wasm"), { canOwn: true });
  py.runPython("import duckdb");
  py.FS.unlink(so);                            // loaded: its 40 MB need not be held twice
  lay(py.FS, "/game", takeText("game.json"));
  if (save) lay(py.FS, "/game/save", save);
  got.clear();
  await py.runPythonAsync("import sys; sys.path.insert(0, '/game')\nimport web\nawait web.main()");
}
