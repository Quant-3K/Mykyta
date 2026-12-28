import hashlib
import io
from pathlib import Path
import re
import unittest
from zipfile import ZipFile

from tools.verify_stage0 import EXPECTED, verify

ROOT = Path(__file__).resolve().parents[1]


class RepositoryTests(unittest.TestCase):
    def test_document_links(self):
        for page in [ROOT / "README.md", *(ROOT / "docs").glob("*.md")]:
            for target in re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf8")):
                if "://" not in target and not target.startswith("#"):
                    self.assertTrue((page.parent / target.split("#")[0]).is_file(), target)

    def test_archive_control(self):
        for altered in (False, True):
            stream = io.BytesIO()
            with ZipFile(stream, "w") as archive:
                rows = []
                for name in sorted(EXPECTED):
                    data = name.encode()
                    rows.append(f"{hashlib.sha256(data).hexdigest()}  {name}")
                    if altered and name == "README.md":
                        data += b"!"
                    archive.writestr("QT-Mykyta/" + name, data)
                archive.writestr("QT-Mykyta/SHA256SUMS", "\n".join(rows))
            stream.seek(0)
            if altered:
                with self.assertRaisesRegex(ValueError, "Mismatch"):
                    verify(stream)
            else:
                verify(stream)
