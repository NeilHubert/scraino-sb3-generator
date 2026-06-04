#!/usr/bin/env python
"""Probe Scraino's bundled GUI and report whether an .sb3 imports cleanly.

The useful signal is Scraino VM import status. Browser console noise is kept in
the full report, but the default terminal output is intentionally compact so an
agent can paste it back into context without wasting tokens.
"""

from __future__ import annotations

import argparse
import base64
import contextlib
import http.server
import importlib.util
import json
import mimetypes
import socket
import socketserver
import sys
import threading
import time
import urllib.parse
from pathlib import Path
from typing import Any

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # pragma: no cover - reported by main.
    sync_playwright = None


SCRIPT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ASAR = Path(r"C:\Program Files (x86)\Scraino\resources\app.asar")
DEFAULT_CHROME = Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe")
GUI_RELATIVE = Path("renderer") / "scratch3"
SKILL_GUI_DIR = SCRIPT_ROOT / "assets" / "scraino_gui" / GUI_RELATIVE
NOISY_CONSOLE_SNIPPETS = (
    "Failed to load resource: the server responded with a status of 404",
    "The AudioContext was not allowed to start",
    "Canvas2D: Multiple readback operations",
)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        return


def free_port() -> int:
    with contextlib.closing(socket.socket(socket.AF_INET, socket.SOCK_STREAM)) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def existing_gui_dir(path: Path) -> bool:
    return path.is_dir() and (path / "lib.min.js").is_file() and (path / "gui.js").is_file()


def find_gui_dir(explicit: Path | None) -> Path | None:
    candidates: list[Path] = []
    if explicit:
        candidates.append(explicit)
    candidates.extend(
        [
            SKILL_GUI_DIR,
        ]
    )
    for candidate in candidates:
        if existing_gui_dir(candidate):
            return candidate.resolve()
    return None


def run_local_asar_extract(asar: Path, output_root: Path) -> Path:
    extractor_path = Path(__file__).with_name("extract_scraino_asar.py")
    if not extractor_path.is_file():
        raise FileNotFoundError(f"Missing helper script: {extractor_path}")
    spec = importlib.util.spec_from_file_location("extract_scraino_asar", extractor_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load helper script: {extractor_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.extract_subset(asar, output_root, "renderer/scratch3")
    gui_dir = output_root / GUI_RELATIVE
    if not existing_gui_dir(gui_dir):
        raise FileNotFoundError(f"Extracted GUI is incomplete: {gui_dir}")
    return gui_dir.resolve()


def ensure_gui_dir(explicit: Path | None, asar: Path, extract_if_missing: bool) -> Path:
    found = find_gui_dir(explicit)
    if found:
        return found
    if not extract_if_missing:
        raise FileNotFoundError(f"Skill-local Scraino GUI extract not found: {SKILL_GUI_DIR}")
    if not asar.is_file():
        raise FileNotFoundError(f"Scraino app.asar not found: {asar}")
    return run_local_asar_extract(asar, SCRIPT_ROOT / "assets" / "scraino_gui")


def cleaned_gui_js(gui_dir: Path) -> str:
    raw_gui = (gui_dir / "gui.js").read_text(encoding="utf-8", errors="ignore")
    marker = raw_gui.find("<!DO")
    if marker != -1:
        raw_gui = raw_gui[:marker]
    return raw_gui


PROBE_INDEX_HTML = """<!DOCTYPE html>
<html>
  <head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Scraino Probe</title>
  </head>
  <body>
    <script src="lib.min.js"></script>
    <script src="gui.clean.js"></script>
  </body>
</html>
"""


def safe_gui_file(gui_dir: Path, url_path: str) -> Path | None:
    parsed = urllib.parse.urlparse(url_path)
    rel = urllib.parse.unquote(parsed.path).lstrip("/")
    if not rel or rel in {"index.html", "gui.clean.js"}:
        return None
    candidate = (gui_dir / rel).resolve()
    root = gui_dir.resolve()
    try:
        candidate.relative_to(root)
    except ValueError:
        return None
    if candidate.is_file():
        return candidate
    return None


@contextlib.contextmanager
def serve_gui(gui_dir: Path):
    port = free_port()
    gui_clean_js = cleaned_gui_js(gui_dir).encode("utf-8")
    index_html = PROBE_INDEX_HTML.encode("utf-8")

    class Handler(QuietHandler):
        def send_bytes(self, body: bytes, content_type: str) -> None:
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            path = urllib.parse.urlparse(self.path).path
            if path in {"", "/", "/index.html"}:
                self.send_bytes(index_html, "text/html; charset=utf-8")
                return
            if path == "/gui.clean.js":
                self.send_bytes(gui_clean_js, "application/javascript; charset=utf-8")
                return
            file_path = safe_gui_file(gui_dir, path)
            if file_path is None:
                self.send_error(404)
                return
            content_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(file_path.stat().st_size))
            self.end_headers()
            with file_path.open("rb") as f:
                while True:
                    chunk = f.read(1024 * 512)
                    if not chunk:
                        break
                    self.wfile.write(chunk)

    server = socketserver.TCPServer(("127.0.0.1", port), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{port}/index.html"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


ELECTRON_STUB = r"""
(() => {
  const noop = () => {};
  const fakeIpc = {
    on: noop,
    once: noop,
    removeListener: noop,
    removeAllListeners: noop,
    send: (...args) => console.log("[electron.ipcRenderer.send]", ...args),
    sendSync: (...args) => {
      console.log("[electron.ipcRenderer.sendSync]", ...args);
      return null;
    },
    invoke: async (...args) => {
      console.log("[electron.ipcRenderer.invoke]", ...args);
      return null;
    }
  };
  const fakeElectron = {
    ipcRenderer: fakeIpc,
    shell: { openExternal: noop, openPath: noop },
    remote: {
      app: {
        getPath: () => "",
        getVersion: () => "probe",
        getName: () => "ScrainoProbe"
      },
      BrowserWindow: { getFocusedWindow: () => null },
      dialog: {
        showOpenDialog: async () => ({ canceled: true, filePaths: [] }),
        showSaveDialog: async () => ({ canceled: true, filePath: "" }),
        showMessageBox: async () => ({ response: 0 })
      },
      getCurrentWindow: () => ({ on: noop, close: noop, minimize: noop, maximize: noop })
    }
  };
  window.require = (name) => {
    if (name === "electron") return fakeElectron;
    console.warn("[probe] require stub for", name);
    return {};
  };
  window.process = window.process || { platform: "win32", env: {}, versions: { electron: "probe" } };
})();
"""


LOAD_PROJECT_JS = r"""async ({encoded}) => {
  function findVm() {
    const seen = new WeakSet();
    function scan(obj, depth) {
      if (!obj || (typeof obj !== "object" && typeof obj !== "function") || seen.has(obj) || depth > 8) return null;
      seen.add(obj);
      if (typeof obj.loadProject === "function" && obj.runtime) return obj;
      let keys = [];
      try { keys = Object.keys(obj); } catch (e) { return null; }
      for (const k of keys) {
        if (/children|return|state|props|memoized|vm|runtime|store|child|current/i.test(k)) {
          const hit = scan(obj[k], depth + 1);
          if (hit) return hit;
        }
      }
      return null;
    }
    for (const el of Array.from(document.querySelectorAll("*")).slice(0, 300)) {
      for (const key of Object.keys(el)) {
        if (key.startsWith("__reactInternalInstance") || key.startsWith("__reactFiber") || key.includes("react")) {
          const hit = scan(el[key], 0);
          if (hit) return hit;
        }
      }
    }
    return null;
  }
  const vm = findVm();
  if (!vm) return {ok: false, reason: "vm-not-found"};
  window.__scrainoProbeVm = vm;
  const binary = atob(encoded);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i);
  await vm.loadProject(bytes.buffer);
  return {
    ok: true,
    targetNames: vm.runtime.targets.map(t => t.sprite ? t.sprite.name : t.getName && t.getName()).filter(Boolean),
    targetCount: vm.runtime.targets.length,
    extensionIds: vm.extensionManager && Object.keys(vm.extensionManager._loadedExtensions || {})
  };
}"""


GREEN_FLAG_JS = r"""async ({runtimeMs}) => {
  const vm = window.__scrainoProbeVm;
  if (!vm) return {ok: false, reason: "vm-not-found"};
  if (typeof vm.greenFlag !== "function") return {ok: false, reason: "greenFlag-not-found"};
  vm.greenFlag();
  await new Promise(resolve => setTimeout(resolve, runtimeMs));
  return {
    ok: true,
    runtimeMs,
    threadCount: vm.runtime && vm.runtime.threads ? vm.runtime.threads.length : null,
    targetCount: vm.runtime && vm.runtime.targets ? vm.runtime.targets.length : null
  };
}"""


def is_noisy_console(item: dict[str, Any]) -> bool:
    text = str(item.get("text", ""))
    return any(snippet in text for snippet in NOISY_CONSOLE_SNIPPETS)


def parse_json_exception(text: str) -> dict[str, Any] | None:
    text = text.strip()
    starts = [0]
    first_brace = text.find("{")
    if first_brace not in (-1, 0):
        starts.append(first_brace)
    for start in starts:
        snippet = text[start:]
        end = snippet.rfind("}")
        if end == -1:
            continue
        try:
            parsed = json.loads(snippet[: end + 1])
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict):
            return parsed
    return None


def schema_diagnostics(parsed: dict[str, Any], limit: int) -> list[dict[str, str]]:
    diagnostics: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for source in ("sb3Errors", "sb2Errors"):
        for err in parsed.get(source, []) or []:
            path = str(err.get("dataPath") or "<root>")
            message = str(err.get("message") or err.get("keyword") or "schema error")
            key = (path, message)
            if key in seen:
                continue
            seen.add(key)
            diagnostics.append({"source": source, "path": path, "message": message})
            if len(diagnostics) >= limit:
                return diagnostics
    return diagnostics


def build_summary(report: dict[str, Any], report_path: Path, summary_path: Path, limit: int) -> dict[str, Any]:
    load = report.get("vmLoadProject") or {}
    ok = bool(load.get("ok"))
    diagnostics: list[str] = []
    schema_errors: list[dict[str, str]] = []
    validation_error = None

    if not ok:
        if load.get("reason"):
            diagnostics.append(str(load["reason"]))
        if load.get("exception"):
            exception_text = str(load["exception"])
            parsed = parse_json_exception(exception_text)
            if parsed:
                validation_error = parsed.get("validationError")
                if validation_error:
                    diagnostics.append(str(validation_error))
                schema_errors = schema_diagnostics(parsed, limit)
            else:
                diagnostics.append(exception_text.splitlines()[0][:500])

    fatal_console = [
        item
        for item in report.get("console", [])
        if item.get("type") in {"error", "assert"} and not is_noisy_console(item)
    ]
    if not ok:
        diagnostics.extend(str(item.get("text", ""))[:300] for item in fatal_console[:limit])
        diagnostics.extend(str(err)[:300] for err in report.get("pageErrors", [])[:limit])

    return {
        "ok": ok,
        "status": "IMPORT_OK" if ok else "IMPORT_FAIL",
        "sb3": report.get("sb3"),
        "scrainoGuiDir": report.get("scrainoGuiDir"),
        "targetCount": load.get("targetCount") if ok else None,
        "targetNames": load.get("targetNames") if ok else [],
        "extensionIds": load.get("extensionIds") if ok else [],
        "greenFlag": report.get("greenFlag"),
        "diagnostics": diagnostics[:limit],
        "validationError": validation_error,
        "schemaErrors": schema_errors,
        "pageErrorCount": len(report.get("pageErrors", [])),
        "fatalConsoleCount": len(fatal_console),
        "report": str(report_path),
        "summary": str(summary_path),
        "screenshot": report.get("screenshot"),
    }


def print_compact(summary: dict[str, Any]) -> None:
    if summary["ok"]:
        targets = ", ".join(summary.get("targetNames") or [])
        print(f"IMPORT OK targets={summary.get('targetCount')} names={targets}")
        green = summary.get("greenFlag")
        if green:
            status = "OK" if green.get("ok") else "FAIL"
            detail = green.get("reason") or f"threads={green.get('threadCount')}"
            print(f"GREEN_FLAG {status} {detail}")
    else:
        first = summary.get("diagnostics", ["unknown import failure"])[0]
        print(f"IMPORT FAIL {first}")
        for err in summary.get("schemaErrors", [])[:5]:
            print(f"- {err['source']} {err['path']}: {err['message']}")
        for msg in summary.get("diagnostics", [])[1:4]:
            print(f"- {msg}")
    print(f"Summary: {summary['summary']}")
    print(f"Report: {summary['report']}")


def probe(
    sb3: Path | None,
    output_dir: Path,
    timeout_ms: int,
    chrome: Path,
    gui_dir: Path,
    screenshot: bool,
    green_flag: bool,
    runtime_ms: int,
) -> dict[str, Any]:
    if sync_playwright is None:
        raise ImportError("Install Playwright first: python -m pip install playwright==1.42.0 greenlet==3.0.3")
    output_dir.mkdir(parents=True, exist_ok=True)
    screenshot_path = output_dir / "scraino_probe.png"
    report: dict[str, Any] = {
        "scrainoGuiDir": str(gui_dir),
        "sb3": str(sb3) if sb3 else None,
        "chrome": str(chrome),
        "console": [],
        "pageErrors": [],
        "requestFailures": [],
        "fileInputs": [],
        "screenshot": str(screenshot_path) if screenshot else None,
    }

    if not existing_gui_dir(gui_dir):
        raise FileNotFoundError(f"Missing or incomplete Scraino GUI directory: {gui_dir}")
    if not chrome.is_file():
        raise FileNotFoundError(f"Missing Chrome executable: {chrome}")
    if sb3 and not sb3.is_file():
        raise FileNotFoundError(f"Missing sb3 file: {sb3}")

    report["servedGuiMode"] = "dynamic"

    with serve_gui(gui_dir) as url, sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=str(chrome),
            headless=True,
            args=["--disable-web-security", "--allow-file-access-from-files", "--no-sandbox"],
        )
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        page.add_init_script(ELECTRON_STUB)

        page.on("console", lambda msg: report["console"].append({"type": msg.type, "text": msg.text}))
        page.on("pageerror", lambda exc: report["pageErrors"].append(str(exc)))

        def on_request_failed(req: Any) -> None:
            failure = req.failure
            if hasattr(failure, "error_text"):
                failure = failure.error_text
            report["requestFailures"].append({"url": req.url, "failure": str(failure or "")})

        page.on("requestfailed", on_request_failed)

        page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
        page.wait_for_timeout(3000)

        report["title"] = page.title()
        report["bodyTextSample"] = page.locator("body").inner_text(timeout=5000)[:1000]
        report["fileInputs"] = page.locator("input[type=file]").evaluate_all(
            """els => els.map((e, i) => ({
              index: i,
              accept: e.getAttribute("accept"),
              className: e.className,
              id: e.id,
              name: e.name,
              hidden: e.hidden,
              display: getComputedStyle(e).display
            }))"""
        )

        if sb3:
            encoded = base64.b64encode(sb3.read_bytes()).decode("ascii")
            try:
                report["vmLoadProject"] = page.evaluate(LOAD_PROJECT_JS, {"encoded": encoded})
            except Exception as exc:  # Playwright wraps Scraino VM validation errors here.
                report["vmLoadProject"] = {"ok": False, "exception": str(exc)}

            if green_flag and report["vmLoadProject"].get("ok"):
                try:
                    report["greenFlag"] = page.evaluate(GREEN_FLAG_JS, {"runtimeMs": runtime_ms})
                except Exception as exc:
                    report["greenFlag"] = {"ok": False, "exception": str(exc)}

        if screenshot:
            page.screenshot(path=str(screenshot_path), full_page=True)
        browser.close()

    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Probe Scraino's extracted GUI with Chrome.")
    parser.add_argument("sb3", nargs="?", type=Path, help="Optional .sb3 file to import through Scraino VM.")
    parser.add_argument("--output-dir", type=Path, default=Path.cwd() / "scraino_probe_output")
    parser.add_argument("--timeout-ms", type=int, default=30000)
    parser.add_argument("--chrome", type=Path, default=DEFAULT_CHROME)
    parser.add_argument("--gui-dir", type=Path, help="Existing extracted renderer/scratch3 directory.")
    parser.add_argument("--asar", type=Path, default=DEFAULT_ASAR)
    parser.add_argument(
        "--extract-if-missing",
        action="store_true",
        help="Refresh the skill-local GUI extract from app.asar if it is missing.",
    )
    parser.add_argument("--no-screenshot", action="store_true", help="Skip screenshot to make validation faster.")
    parser.add_argument("--green-flag", action="store_true", help="Run green flag briefly after successful import.")
    parser.add_argument("--runtime-ms", type=int, default=1000, help="Green flag runtime when --green-flag is used.")
    parser.add_argument("--diagnostic-limit", type=int, default=6)
    parser.add_argument("--fail-on-error", action="store_true", help="Exit 1 when VM import fails.")
    parser.add_argument("--json", action="store_true", help="Print compact summary JSON instead of text.")
    args = parser.parse_args()

    start = time.time()
    output_dir = args.output_dir.resolve()
    gui_dir = ensure_gui_dir(args.gui_dir.resolve() if args.gui_dir else None, args.asar, args.extract_if_missing)
    report = probe(
        args.sb3.resolve() if args.sb3 else None,
        output_dir,
        args.timeout_ms,
        args.chrome,
        gui_dir,
        not args.no_screenshot,
        args.green_flag,
        args.runtime_ms,
    )
    elapsed = time.time() - start

    report_path = output_dir / "scraino_probe_report.json"
    summary_path = output_dir / "scraino_probe_summary.json"
    report["elapsedSeconds"] = round(elapsed, 2)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    summary = build_summary(report, report_path, summary_path, args.diagnostic_limit)
    summary["elapsedSeconds"] = round(elapsed, 2)
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print_compact(summary)

    if args.fail_on_error and not summary["ok"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
