"""Download the example dataset, check it, and unpack it into data/raw/.

Sources and the archive's checksum are in metadata/sources.tsv; the checksums
of the unpacked files are in metadata/checksums.sha256. The files are made
read-only, because raw data is never edited.

Usage (from the project folder):
    pixi run download                                 # download if needed, then verify
    pixi run python scripts/download_data.py --verify-only
"""

import csv
import hashlib
import sys
import tarfile
import urllib.request
from pathlib import Path

RAW = Path("data/raw")
SOURCES = Path("metadata/sources.tsv")
CHECKSUMS = Path("metadata/checksums.sha256")


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def verify(quiet=False):
    """Check every unpacked file against metadata/checksums.sha256. True if all match."""
    ok = True
    for line in CHECKSUMS.read_text().splitlines():
        expected, path = line.split()
        path = Path(path)
        if not path.exists():
            if not quiet:
                print(f"MISSING {path}")
            ok = False
        elif sha256(path) != expected:
            if not quiet:
                print(f"CHANGED {path}")
            ok = False
    return ok


def download(source):
    archive = RAW / source["file"]
    if not archive.exists() or sha256(archive) != source["sha256"]:
        print(f"Downloading {source['url']} ({int(source['bytes']) / 1e6:.0f} MB)")
        tmp = archive.with_suffix(".part")
        urllib.request.urlretrieve(source["url"], tmp)
        if sha256(tmp) != source["sha256"]:
            tmp.unlink()
            sys.exit(f"Checksum of {source['file']} does not match metadata/sources.tsv")
        tmp.rename(archive)
    for path in RAW.rglob("*"):  # earlier, read-only copies must be replaceable
        if path.is_file() and path != archive:
            path.chmod(0o644)
    with tarfile.open(archive) as tar:
        tar.extractall(RAW, filter="data")
    archive.unlink()  # keep only the unpacked files
    for path in RAW.rglob("*"):
        if path.is_file() and path.name != "README.md":
            path.chmod(0o444)


def main():
    if "--verify-only" in sys.argv:
        sys.exit(0 if verify() else 1)
    if verify(quiet=True):
        print("Raw data already present and verified.")
        return
    RAW.mkdir(parents=True, exist_ok=True)
    with open(SOURCES) as fh:
        for source in csv.DictReader(fh, delimiter="\t"):
            download(source)
    if not verify():
        sys.exit("Unpacked files do not match metadata/checksums.sha256")
    print("Raw data downloaded and verified.")


if __name__ == "__main__":
    main()
