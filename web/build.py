"""Make the browser version of the game: uv run web/build.py  (it writes web/site/)

The page runs the game itself, not a copy of its rules: adventure.py and the rest are packed as they are in
this folder. Python (Pyodide) and DuckDB for the browser come from Pyodide's release on GitHub, fetched once
into web/engine/ and checked against the sums below. Try the result with:

    uv run python -m http.server -d web/site
"""
import gzip
import hashlib
import json
import shutil
import sys
import tarfile
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parent
ENGINE, SITE = HERE / "engine", HERE / "site"
RELEASE = "https://github.com/pyodide/pyodide/releases/download/314.0.8/pyodide-314.0.8.tar.bz2"
SUMS = {
    "duckdb-1.5.1-cp314-cp314-pyemscripten_2026_0_wasm32.whl": "b53411919dda46ebeda004835fd04c8168256d37c42ceb54d75454cbcc04f81c",
    "pyodide-lock.json": "5dc2fc119108bc148c7457dc86e7675b5c87e1cafd420b9c34c1eaef7b36c010",
    "pyodide.asm.mjs": "22514b8be6980e28a02c8b1d6387ce8dfe666fc4edf8d547cff5dce29ff4d972",
    "pyodide.asm.wasm": "e14d49ceca9b4a0e274ea918f3a898de2d3880b6e5573a6cfe1a2267ecc70329",
    "pyodide.mjs": "1bb8cc14f9405aaa7cd4e00c12edd0a8539de9cc026618d6ee5a9663f367dc70",
    "python_stdlib.zip": "2bd3394a145bfbbe5bbc9d9d6ab9136abbb986c6fef6c142b3a2962227aa5c28",
}
WHEEL = next(n for n in SUMS if n.endswith(".whl"))


def engine():
    """The six files needed, out of a release of 337 MB that is read past and never stored."""
    def right(name):
        f = ENGINE / name
        return f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest() == SUMS[name]

    missing = {n for n in SUMS if not right(n)}
    if not missing:
        return
    print("Fetching Python and DuckDB for the browser (337 MB, once) ...", flush=True)
    ENGINE.mkdir(exist_ok=True)
    with urllib.request.urlopen(RELEASE, timeout=60) as r, tarfile.open(fileobj=r, mode="r|bz2") as tar:
        for member in tar:
            name = member.name.rpartition("/")[2]
            if member.isfile() and name in missing:
                (ENGINE / name).write_bytes(tar.extractfile(member).read())
                missing.discard(name)
                if not right(name):
                    sys.exit(f"{name} is not the file expected. Nothing was built.")
                if not missing:
                    return
    sys.exit(f"Not in the release: {', '.join(sorted(missing))}. Nothing was built.")


def packed(text):
    return json.dumps(text, ensure_ascii=False, separators=(",", ":")).encode()


def game_files():
    """The game as text, with the check of its cases and drills already made: a browser would need a minute for it."""
    sys.path.insert(0, str(GAME))
    import build_db
    import check
    build_db.ensure()
    found = dict(check.health(say=print))
    found.pop("key", None)
    files = {}
    for p in sorted(GAME.rglob("*")):
        rel = p.relative_to(GAME)
        if p.is_file() and (rel.parts[0] in ("cases", ".gm", "records") and "__pycache__" not in rel.parts
                            or p.suffix == ".py" and len(rel.parts) == 1 and p.name != "simulate.py"):
            files[rel.as_posix()] = p.read_text(encoding="utf-8")
    files["health.json"] = json.dumps(found)
    files["web.py"] = (HERE / "web.py").read_text(encoding="utf-8")
    return files


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    engine()
    shutil.rmtree(SITE, ignore_errors=True)
    (SITE / "engine").mkdir(parents=True)
    lock = json.loads((ENGINE / "pyodide-lock.json").read_text(encoding="utf-8"))
    lock["packages"] = {}
    with zipfile.ZipFile(ENGINE / "python_stdlib.zip") as z:
        library = {n: z.read(n).decode() for n in z.namelist() if n.endswith(".py")}
    with zipfile.ZipFile(ENGINE / WHEEL) as z:
        names = z.namelist()
        duck = {n: z.read(n).decode() for n in names if n.endswith("dist-info/METADATA")
                or n.startswith("duckdb/") and n.endswith(".py") and "/experimental/" not in n}
        core = z.read(next(n for n in names if n.startswith("_duckdb") and n.endswith(".so")))
        licence = z.read(next(n for n in names if n.endswith("licenses/LICENSE"))).decode()
    parts = {
        "engine/pyodide.asm.wasm": (ENGINE / "pyodide.asm.wasm").read_bytes(),
        "engine/pyodide-lock.json": json.dumps(lock).encode(),
        "engine/python-library.json": packed(library),
        "engine/duckdb-library.json": packed(duck),
        "engine/duckdb.wasm": core,
        "game.json": packed(game_files()),
    }
    version, listed = hashlib.sha256(), []
    for name, data in parts.items():     # sent compressed, whatever the server does: 69 MB travel as 15
        version.update(name.encode() + data)
        small = gzip.compress(data, 9, mtime=0)
        (SITE / f"{name}.gz").write_bytes(small)
        listed.append({"name": name, "size": len(data), "sent": len(small)})
        print(f"{len(small) / 1e6:6.2f} MB  {name}")
    (SITE / "manifest.json").write_text(json.dumps({"version": version.hexdigest()[:12], "files": listed}, indent=1), encoding="utf-8")
    for name in ("pyodide.mjs", "pyodide.asm.mjs"):
        shutil.copy(ENGINE / name, SITE / "engine" / name)
    for name in ("worker.js", "sounds.js", "foley.js", "vt323.woff2", "box.woff2"):
        shutil.copy(HERE / name, SITE / name)
    (SITE / "notices.txt").write_text((HERE / "notices.txt").read_text(encoding="utf-8") + "\n" + licence, encoding="utf-8")
    shutil.copy(GAME / "docs/art/snapshot-1986.jpg", SITE / "preview.jpg")

    import adventure
    titles = {k: adventure.title_art(w).strip("\n") for k, w in (("wide", 100), ("narrow", 70))}
    page = (HERE / "index.html").read_text(encoding="utf-8")
    assert page.count("/*TITLES*/{}") == 1
    (SITE / "index.html").write_text(page.replace("/*TITLES*/{}", json.dumps(titles, ensure_ascii=False)), encoding="utf-8")
    print(f"Ready: {SITE.relative_to(GAME)}, {sum(p.stat().st_size for p in SITE.rglob('*') if p.is_file()) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
