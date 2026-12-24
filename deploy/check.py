"""Check the staged VPS at a local address, or the real HTTPS site."""
import sys
from pathlib import Path
from http.client import HTTPConnection, HTTPSConnection
from urllib.parse import quote, urlsplit

ROOT = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else Path(__file__).resolve().parents[1]
ORIGIN = "https://paulosanches.io"
PAGES = b"https://paulosanches.github.io/hello/"
HOST = (sys.argv[1] if len(sys.argv) > 1 else ORIGIN).rstrip("/")


def check_redirect(client):
    path = "/pt/?test=1"
    client.request("GET", path)
    with client.getresponse() as response:
        if response.status not in (301, 308) or response.getheader("Location") != ORIGIN + path:
            raise SystemExit(f"Unexpected redirect from {client.host} ({response.status})")
        print(f"OK: {client.host} {response.status} to {ORIGIN}{path}")
    client.close()


if HOST == ORIGIN:
    check_redirect(HTTPConnection("paulosanches.io", timeout=15))
    check_redirect(HTTPSConnection("www.paulosanches.io", timeout=15))

# Reuse one connection while comparing the full site. Do not follow redirects
# to other hosts. HTTPSConnection verifies the public certificate by default.
target = urlsplit(HOST)
client = HTTPSConnection if target.scheme == "https" else HTTPConnection
connection = client(target.netloc, timeout=20)


def read(path, status=200):
    connection.request("GET", quote(path))
    with connection.getresponse() as response:
        if response.status != status:
            raise SystemExit(f"{path}: expected {status}, got {response.status}")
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
connection.close()
print(f"OK: {len(public)} public files and 8 excluded paths at {HOST}")
