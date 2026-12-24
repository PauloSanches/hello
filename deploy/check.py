"""Check the staged VPS at a local address, or the real HTTPS site."""
import sys
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

ROOT = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else Path(__file__).resolve().parents[1]
ORIGIN = "https://paulosanches.io"
PAGES = b"https://paulosanches.github.io/hello/"
HOST = (sys.argv[1] if len(sys.argv) > 1 else ORIGIN).rstrip("/")


def read(path, status=200):
    try:
        response = urlopen(HOST + path, timeout=15)
    except HTTPError as error:
        response = error
    with response:
        if response.status != status or not response.url.startswith(HOST + "/"):
            raise SystemExit(f"{path}: unexpected {response.status} at {response.url}")
        return response.read()


# Compare what the visitor receives with the committed files, including all
# four languages, agent views, Markdown, sitemap, styles, images and fonts.
public = ["index.html", "portfolio.md", "sitemap.xml", "llms.txt"]
for directory in ("assets", "agent", "field-notes", "portfolio", "setup", "it", "es", "pt"):
    for file in sorted((ROOT / directory).rglob("*")):
        if file.is_file() and not file.is_symlink() and not file.name.startswith("."):
            public.append(file.relative_to(ROOT).as_posix())
for name in public:
    expected = (ROOT / name).read_bytes()
    if name.endswith((".html", ".md", ".xml")) or name == "llms.txt":
        expected = expected.replace(PAGES, (ORIGIN + "/").encode())
    path = "/" + name.removesuffix("index.html")
    if read(path) != expected:
        raise SystemExit(f"{path}: content differs from the deployment checkout")
for path in ("/.git/config", "/.github/workflows/sync-agent-content.yml",
             "/deploy/compose.yaml", "/scripts/agent_content.py", "/README.md",
             "/tests/test_setup.py", "/locales/translations.json", "/missing/"):
    read(path, 404)
print(f"OK: {len(public)} public files and 8 excluded paths")
