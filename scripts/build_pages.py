"""Build a static GitHub Pages bundle that runs the Streamlit app in the browser via Stlite (Pyodide/WASM).

Usage:
    python scripts/build_pages.py [_site]
    python -m http.server --directory _site 8000
"""
from __future__ import annotations

import json
import shutil
import sys
import zipfile
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10
    tomllib = None

ROOT = Path(__file__).resolve().parents[1]
STLITE_VERSION = "1.16.0"  # Rebased on Streamlit 1.69.0
REQUIREMENTS = ["numpy", "pandas", "pyyaml", "altair"]


def _flatten_toml(data: dict, prefix: str = "") -> dict:
    out: dict = {}
    for key, value in data.items():
        dotted = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict):
            out.update(_flatten_toml(value, dotted))
        else:
            out[dotted] = value
    return out


def _strip_toml_comment(line: str) -> str:
    in_quotes = False
    escaped = False
    for i, ch in enumerate(line):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_quotes:
            escaped = True
        elif ch == '"':
            in_quotes = not in_quotes
        elif ch == "#" and not in_quotes:
            return line[:i].strip()
    return line.strip()


def _streamlit_config() -> dict:
    path = ROOT / ".streamlit" / "config.toml"
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8")
    if tomllib is not None:
        return _flatten_toml(tomllib.loads(text))
    # Minimal fallback for Python 3.10 (standard [section] and key = value lines).
    out: dict = {}
    section = ""
    for raw in text.splitlines():
        line = _strip_toml_comment(raw)
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line.strip("[] ")
        elif "=" in line:
            k, v = (part.strip() for part in line.split("=", 1))
            out[f"{section}.{k}" if section else k] = json.loads(v) if v[0] in '"[{0123456789' or v in ("true", "false") else v
    return out


def _build_package_zip(dest: Path) -> int:
    pkg = ROOT / "src" / "reformcost"
    count = 0
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file in sorted(pkg.rglob("*")):
            if file.is_dir() or "__pycache__" in file.parts or file.suffix == ".pyc" or file.name == ".DS_Store":
                continue
            arcname = Path("reformcost") / file.relative_to(pkg)
            zf.write(file, arcname.as_posix())
            count += 1
    return count


def _render_index(config: dict) -> str:
    options = {
        "requirements": REQUIREMENTS,
        "entrypoint": "streamlit_app.py",
        "files": {"streamlit_app.py": {"url": "./streamlit_app.py"}},
        "archives": [{"url": "./reformcost.zip", "format": "zip"}],
        "streamlitConfig": config,
    }
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1, shrink-to-fit=no" />
    <title>Food reformulation cost model</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@stlite/browser@{STLITE_VERSION}/build/stlite.css" />
    <style>
      html, body, #root {{
        height: 100%;
        margin: 0;
        padding: 0;
      }}
      .boot {{
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        min-height: 100vh;
        padding: 24px;
        text-align: center;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        color: #191919;
        background: #ffffff;
      }}
      .boot h1 {{
        font-size: 1.5rem;
        margin: 0 0 0.5rem;
      }}
      .boot p {{
        max-width: 34rem;
        margin: 0.25rem 0;
        color: #555555;
        line-height: 1.5;
      }}
      @media (prefers-color-scheme: dark) {{
        .boot {{ color: #efefef; background: #191919; }}
        .boot p {{ color: #aaaaaa; }}
      }}
    </style>
  </head>
  <body>
    <div id="root">
      <div class="boot">
        <h1>Food reformulation cost model</h1>
        <p>Loading Python and the model in your browser&hellip;</p>
        <p>First load downloads the WebAssembly runtime and data files (~20 MB). Everything runs locally on your device.</p>
      </div>
    </div>
    <script type="module">
      import {{ mount }} from "https://cdn.jsdelivr.net/npm/@stlite/browser@{STLITE_VERSION}/build/stlite.js";
      mount({json.dumps(options, indent=2)}, document.getElementById("root"));
    </script>
  </body>
</html>
"""


def build(out_dir: Path) -> Path:
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    (out_dir / ".nojekyll").write_text("", encoding="utf-8")
    shutil.copy2(ROOT / "app" / "streamlit_app.py", out_dir / "streamlit_app.py")
    n_files = _build_package_zip(out_dir / "reformcost.zip")
    (out_dir / "index.html").write_text(_render_index(_streamlit_config()), encoding="utf-8")
    size_mb = (out_dir / "reformcost.zip").stat().st_size / (1024 * 1024)
    print(f"Built GitHub Pages site in {out_dir} ({n_files} package files, reformcost.zip {size_mb:.2f} MB)")
    return out_dir


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "_site"
    build(target)
