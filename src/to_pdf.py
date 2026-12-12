from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading

from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = REPO_ROOT / "docs"

EXPORTS = [
    ("index.html", "RossiFederico-CV.pdf"),
    ("index-esp.html", "RossiFederico-CV-esp.pdf"),
]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_static_server(directory: Path) -> ThreadingHTTPServer:
    handler = partial(QuietHandler, directory=str(directory))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def export_pdfs() -> None:
    server = start_static_server(DOCS_DIR)
    port = server.server_address[1]
    base_url = f"http://127.0.0.1:{port}"

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            for html_name, pdf_name in EXPORTS:
                url = f"{base_url}/{html_name}"
                output_path = DOCS_DIR / pdf_name
                page.goto(url, wait_until="networkidle")
                page.evaluate("() => document.fonts.ready")
                page.pdf(
                    path=str(output_path),
                    format="Letter",
                    prefer_css_page_size=True,
                    print_background=True,
                    margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
                )
                print(f"Generated {output_path} ({output_path.stat().st_size} bytes)")
            browser.close()
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    export_pdfs()
