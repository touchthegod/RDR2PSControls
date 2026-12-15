"""Generate the second installable variant alongside rdr2-test in the Pages directory."""

import argparse
import json
import shutil
from pathlib import Path


def build(pages_dir: Path) -> None:
    source = Path(__file__).resolve().parent
    destination = pages_dir / "rdr2-test-full-bleed"
    destination.mkdir(parents=True, exist_ok=True)

    html = (source / "index.html").read_text(encoding="utf-8")
    for original, replacement in (
        ('<html lang="ru">', '<html lang="ru" data-status-bar="full-bleed">'),
        (
            '<meta name="apple-mobile-web-app-title" content="RDR2 TEST">',
            '<meta name="apple-mobile-web-app-title" content="RDR2 ФОН">\n'
            '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">',
        ),
    ):
        if html.count(original) != 1:
            raise ValueError(f"Expected exactly one occurrence of {original!r}")
        html = html.replace(original, replacement)
    (destination / "index.html").write_text(html, encoding="utf-8")

    manifest = json.loads((source / "manifest.webmanifest").read_text(encoding="utf-8"))
    manifest.update(
        id="./rdr2-test-full-bleed",
        name="RDR2 — Фон под часами",
        short_name="RDR2 ФОН",
    )
    (destination / "manifest.webmanifest").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    for filename in ("app.js", "appearance.css", "layout.css", "pwa.js", "sw.js"):
        shutil.copyfile(source / filename, destination / filename)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pages_dir", type=Path, help="Pages root with the shared icons")
    build(parser.parse_args().pages_dir)
