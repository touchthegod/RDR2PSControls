"""Build the GitHub Pages preview with an installation screen and two icon choices."""

import argparse
import json
import shutil
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
SHARED_FILES = ("app.js", "appearance.css", "layout.css", "pwa.js")


def replace_once(html: str, original: str, replacement: str) -> str:
    if html.count(original) != 1:
        raise ValueError(f"Expected exactly one occurrence of {original!r}")
    return html.replace(original, replacement, 1)


def write_variant(
    destination: Path,
    name: str,
    short_name: str,
    *,
    icon: str = "light",
    full_bleed: bool = False,
) -> None:
    destination.mkdir(parents=True, exist_ok=True)

    html = (SOURCE / "index.html").read_text(encoding="utf-8")
    apple_title = f'<meta name="apple-mobile-web-app-title" content="{short_name}">'
    if full_bleed:
        html = replace_once(
            html, '<html lang="ru">', '<html lang="ru" data-status-bar="full-bleed">'
        )
        apple_title += '\n<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">'
    html = replace_once(
        html, '<meta name="apple-mobile-web-app-title" content="RDR2 TEST">', apple_title
    )
    html = replace_once(html, "icon-light-180.png", f"icon-{icon}-180.png")
    (destination / "index.html").write_text(html, encoding="utf-8")

    manifest = json.loads((SOURCE / "manifest.webmanifest").read_text(encoding="utf-8"))
    manifest.update(id=f"./{destination.name}", name=name, short_name=short_name)
    for entry in manifest["icons"]:
        entry["src"] = entry["src"].replace("icon-light-", f"icon-{icon}-")
    (destination / "manifest.webmanifest").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    for filename in SHARED_FILES:
        shutil.copyfile(SOURCE / filename, destination / filename)
    worker = (SOURCE / "sw.js").read_text(encoding="utf-8")
    (destination / "sw.js").write_text(
        worker.replace("icon-light-", f"icon-{icon}-"), encoding="utf-8"
    )


def build(pages_dir: Path, include_full_bleed: bool) -> None:
    light = pages_dir / "rdr2-test"
    light.mkdir(parents=True, exist_ok=True)
    for filename in (*SHARED_FILES, "index.html", "manifest.webmanifest", "sw.js"):
        shutil.copyfile(SOURCE / filename, light / filename)

    for icon in ("light", "dark"):
        for size in (180, 192, 512):
            filename = f"icon-{icon}-{size}.png"
            shutil.copyfile(SOURCE.parent / filename, pages_dir / filename)

    shutil.copyfile(SOURCE / "install.html", pages_dir / "index.html")
    (pages_dir / ".nojekyll").touch()
    write_variant(
        pages_dir / "rdr2-test-dark", "RDR2 — Тёмная иконка", "RDR2 Тёмная", icon="dark"
    )
    if include_full_bleed:
        write_variant(
            pages_dir / "rdr2-test-full-bleed", "RDR2 — Фон под часами", "RDR2 ФОН",
            full_bleed=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pages_dir", type=Path, help="Destination directory for the static site")
    parser.add_argument(
        "--include-full-bleed", action="store_true", help="Also build the archived experiment"
    )
    args = parser.parse_args()
    build(args.pages_dir, args.include_full_bleed)
