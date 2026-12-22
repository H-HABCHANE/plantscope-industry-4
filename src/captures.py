"""Capture la démo HTML avec Chrome sans interface. Usage : python3 src/captures.py"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from data import ROOT

VIEWS = {
    "demo-energie": ("", 845),
    "demo-valmont": ("drill()", 990),
    "demo-gains": ("tab(1)", 845),
    "demo-usines": ("tab(2)", 850),
    "demo-checklists": ("drill();tab(3)", 990),
}

if __name__ == "__main__":
    chrome = next(filter(None, map(shutil.which, ["google-chrome", "chromium", "chrome"])), None)
    if not chrome:
        sys.exit("Chrome ou Chromium est requis")
    page = (ROOT / "demo/PlantScope.html").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        for name, (action, height) in VIEWS.items():
            source = Path(tmp) / f"{name}.html"
            source.write_text(
                page.replace("</script></body>", action + "\n</script></body>"), encoding="utf-8"
            )
            subprocess.run(
                [
                    chrome,
                    "--headless=new",
                    "--disable-gpu",
                    "--hide-scrollbars",
                    f"--user-data-dir={tmp}/profile",
                    f"--window-size=1320,{height}",
                    f"--screenshot={ROOT}/docs/figures/{name}.png",
                    source.as_uri(),
                ],
                check=True,
                timeout=60,
                stderr=subprocess.DEVNULL,
            )
