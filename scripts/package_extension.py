"""Package the Chromium popup from the checked-in dashboard without local files."""

import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    "LICENSE",
    "manifest.json",
    "icon16.png",
    "icon48.png",
    "icon128.png",
    "frontend/index.html",
    "frontend/favicon.svg",
    "frontend/Inter-LICENSE.txt",
)


def package(root: Path) -> Path:
    index = (root / "frontend/index.html").read_text(encoding="utf-8")
    assets = set(re.findall(r'"\./(assets/[A-Za-z0-9_-]+\.(?:js|css))"', index))
    if {Path(asset).suffix for asset in assets} != {".js", ".css"}:
        raise ValueError("Expected JavaScript and CSS in the dashboard build.")

    names = [*FILES, *sorted(f"frontend/{asset}" for asset in assets)]
    contents = {}
    for name in names:
        source = root / name
        if source.resolve() != source.absolute():
            raise ValueError(f"Refusing linked extension file: {name}")
        contents[name] = source.read_bytes()

    output = root / "dist/vpn-detector-extension.zip"
    output.parent.mkdir(exist_ok=True)
    with ZipFile(output, "w") as archive:
        for name, data in contents.items():
            # Fixed timestamps keep repeat builds independent of checkout time.
            archive.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)
    return output


if __name__ == "__main__":
    print(package(ROOT).relative_to(ROOT))
