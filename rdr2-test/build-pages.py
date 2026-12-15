"""Build the GitHub Pages preview or regenerate the production entry points."""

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
    *,
    icon: str = "light",
    full_bleed: bool = False,
) -> None:
    destination.mkdir(parents=True, exist_ok=True)

    manifest = json.loads((SOURCE / "manifest.webmanifest").read_text(encoding="utf-8"))
    manifest["id"] = f"./{destination.name}"

    html = (SOURCE / "index.html").read_text(encoding="utf-8")
    if full_bleed:
        original_title = f'<meta name="apple-mobile-web-app-title" content="{manifest["short_name"]}">'
        manifest.update(name="RDR2 — Фон под часами", short_name="RDR2 ФОН")
        html = replace_once(
            html, '<html lang="ru">', '<html lang="ru" data-status-bar="full-bleed">'
        )
        html = replace_once(
            html,
            original_title,
            '<meta name="apple-mobile-web-app-title" content="RDR2 ФОН">\n'
            '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">',
        )
    html = replace_once(html, "icon-light-180.png", f"icon-{icon}-180.png")
    (destination / "index.html").write_text(html, encoding="utf-8")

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
    write_variant(pages_dir / "rdr2-test-dark", icon="dark")
    if include_full_bleed:
        write_variant(pages_dir / "rdr2-test-full-bleed", full_bleed=True)


def build_production(pages_dir: Path) -> None:
    """Keep the original Pages paths and stylesheet and script sources shared."""
    launcher = (SOURCE / "install.html").read_text(encoding="utf-8")
    app = (SOURCE / "index.html").read_text(encoding="utf-8")
    app = replace_once(app, '<html lang="ru">', '<html lang="ru" data-storage-prefix="rdr2">')
    for filename in SHARED_FILES:
        app = replace_once(app, f'"./{filename}"', f'"./rdr2-test/{filename}"')

    for icon, preview_path, app_id in (
        ("light", "rdr2-test", "rdr2-app"),
        ("dark", "rdr2-test-dark", "rdr2-app-dark"),
    ):
        launcher = replace_once(launcher, f'"./{preview_path}/"', f'"./{icon}.html"')
        html = replace_once(app, '"./manifest.webmanifest"', f'"./manifest-{icon}.webmanifest"')
        html = replace_once(html, '"../icon-light-180.png"', f'"./icon-{icon}-180.png"')
        (pages_dir / f"{icon}.html").write_text(html, encoding="utf-8")

        manifest = json.loads((SOURCE / "manifest.webmanifest").read_text(encoding="utf-8"))
        manifest.update(id=f"./{app_id}", start_url=f"./{icon}.html")
        for entry in manifest["icons"]:
            entry["src"] = entry["src"].replace("../icon-light-", f"./icon-{icon}-")
        (pages_dir / f"manifest-{icon}.webmanifest").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    (pages_dir / "index.html").write_text(launcher, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pages_dir", type=Path, help="Destination directory for the static site")
    variants = parser.add_mutually_exclusive_group()
    variants.add_argument(
        "--include-full-bleed", action="store_true", help="Also build the archived experiment"
    )
    variants.add_argument(
        "--production", action="store_true", help="Regenerate the root Pages entry points in the checkout"
    )
    args = parser.parse_args()
    if args.production:
        build_production(args.pages_dir)
    else:
        build(args.pages_dir, args.include_full_bleed)
