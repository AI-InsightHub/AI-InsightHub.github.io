"""Check the actual homepage policy and bootstrap without contacting analytics."""
from pathlib import Path
import base64
import hashlib
import re
import subprocess
import tempfile

from seo import ROOT, CSP_META, GTM_SNIPPET


def main():
    home = (ROOT / "index.html").read_text(encoding="utf-8")
    if CSP_META not in home or GTM_SNIPPET not in home:
        raise SystemExit("Homepage policy or bootstrap is missing")
    bootstrap = re.search(r"<script>.*?</script>", GTM_SNIPPET, re.S).group()
    probe = "document.title=window.dataLayer?.length===1?'ready':'failed'"
    digest = base64.b64encode(hashlib.sha256(probe.encode()).digest()).decode()
    policy = CSP_META.replace("script-src ", f"script-src 'sha256-{digest}' ")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "fixture.html"
        path.write_text(
            '<!doctype html><html><head>' + policy + bootstrap +
            '<script>' + probe + '</script>' +
            '<script>document.title="unexpected"</script></head>'
            '<body onload="document.title=\'attribute\'"></body></html>',
            encoding="utf-8",
        )
        # A denied inline script should leave the document title untouched.
        result = subprocess.run(
            ["google-chrome", "--headless", "--disable-background-networking",
             "--disable-gpu", "--user-data-dir=" + tmp + "/profile",
             "--dump-dom", path.as_uri()],
            capture_output=True, text=True, check=True, timeout=30,
        )
        if "<title>ready</title>" not in result.stdout or bootstrap not in result.stdout:
            raise SystemExit("Unexpected CSP fixture result")



if __name__ == "__main__":
    main()
