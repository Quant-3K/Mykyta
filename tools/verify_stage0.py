"""Verify the original Stage 0 handoff without extracting it."""
import hashlib
import sys
from zipfile import ZipFile

DOCS = "ARCHITECTURE COMPOSITION DEVELOPMENT GENESIS GOVERNANCE MATHEMATICAL-TRACEABILITY MYKYTA-VISION SELF-DISCOVERY VERIFICATION WORLD".split()
EXPECTED = {"README.md", "AGENTS.md", "sources.csv", "tools/check.py"}
EXPECTED.update(f"docs/{name}.md" for name in DOCS)
EXPECTED.update(f"evidence/{i}.txt" for i in (20, 21, 22))


def verify(path):
    prefix = "QT-Mykyta/"
    with ZipFile(path) as archive:
        names = archive.namelist()
        required = {prefix + name for name in EXPECTED | {"SHA256SUMS"}}
        if len(names) != len(required) or set(names) != required:
            raise ValueError("Unexpected or duplicate archive entries")
        if sum(item.file_size for item in archive.infolist()) > 2_000_000:
            raise ValueError("Unexpected size for Stage 0")
        lines = archive.read(prefix + "SHA256SUMS").decode("utf8").splitlines()
        seen = set()
        for line in lines:
            digest, name = line.split("  ", 1)
            if name not in EXPECTED or name in seen:
                raise ValueError("Unexpected manifest entry")
            if hashlib.sha256(archive.read(prefix + name)).hexdigest() != digest:
                raise ValueError(f"Mismatch: {name}")
            seen.add(name)
        if seen != EXPECTED:
            raise ValueError("Incomplete manifest")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python tools/verify_stage0.py ARCHIVE.zip")
    verify(sys.argv[1])
    print("Verified 17 archive payloads against internal checksums.")
