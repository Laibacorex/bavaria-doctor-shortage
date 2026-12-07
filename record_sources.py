"""Record a SHA-256 fingerprint of every downloaded source file.

A fingerprint changes if even one byte of a file changes. Saving it lets
check_data.py notice when someone uses a different edition of the KVB PDF.

Run this once, after downloading the files listed in SOURCES.md:
    python record_sources.py
It writes checksums.sha256 (commit that file to Git).
"""
import hashlib
import os
from datetime import date

SOURCE_FILES = [
    "data/raw/kvb_hausaerzte_2026.pdf",
    "data/raw/DE.txt",
    "data/raw/bundeslaender.geojson",
    "data/raw/kreise.geojson",
]
OUTPUT_FILE = "checksums.sha256"


def sha256_of(path):
    """Return the SHA-256 fingerprint of a file, reading it in small pieces."""
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


lines = []
for path in SOURCE_FILES:
    if not os.path.exists(path):
        print(f"MISSING  {path}  (download it first, see SOURCES.md)")
        continue
    fingerprint = sha256_of(path)
    size_mb = os.path.getsize(path) / 1_000_000
    print(f"OK       {path}  {size_mb:.1f} MB  {fingerprint}")
    # Same format as the sha256sum tool, so `sha256sum -c checksums.sha256` also works
    lines.append(f"{fingerprint}  {path}")

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    f.write(f"# SHA-256 fingerprints of the source files, recorded on {date.today()}\n")
    f.write("\n".join(lines) + "\n")

print(f"\nSaved {len(lines)} fingerprints to {OUTPUT_FILE}")
