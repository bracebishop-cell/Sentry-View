"""Check the shipped brand files in the working tree or a release archive."""

from pathlib import Path
from struct import unpack
import sys
from zipfile import ZipFile

root = "custom_components/sentry_view/"
archive = ZipFile(sys.argv[1]) if len(sys.argv) > 1 else None


def read(path):
    name = root + path
    return archive.read(name) if archive else Path(name).read_bytes()


for prefix in ("", "dark_"):
    for kind in ("icon", "logo"):
        if prefix and kind == "icon":
            continue
        for scale, size in (("", 256), ("@2x", 512)):
            path = f"brand/{prefix}{kind}{scale}.png"
            png = read(path)
            assert png.startswith(b"\x89PNG\r\n\x1a\n"), path
            width, height = unpack(">II", png[16:24])
            if kind == "icon":
                assert (width, height) == (size, size), path
            else:
                assert width > height and height == (256 if scale else 128), path
            assert png.endswith(b"IEND\xaeB\x60\x82"), path
for asset in ("icon.png", "logo.png"):
    assert read(asset) == read("brand/" + asset)
print("All six brand variants and both component-level copies verified.")
