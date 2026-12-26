import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from meta_check import scan


class MetaTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "Assets"
        self.root.mkdir()

    def asset(self, name, guid):
        (self.root / name).touch()
        (self.root / (name + ".meta")).write_text("guid: " + guid + "\n")

    def test_clean(self):
        self.asset("Box.prefab", "a" * 32)
        (self.root / ".hidden").touch()
        (self.root / "backup~").mkdir()
        self.assertEqual(scan(self.root), [])

    def test_duplicates(self):
        self.asset("a", "ab" * 16)
        self.asset("b", "AB" * 16)
        self.assertEqual([x["code"] for x in scan(self.root)], ["duplicate"] * 2)

    def test_invalid(self):
        for value in ["bad", "0" * 32, "1" * 32 + "\nguid: " + "2" * 32]:
            self.asset("a", value)
            self.assertEqual(scan(self.root)[0]["code"], "invalid")

    def test_nested_orphan(self):
        (self.root / "Art").mkdir()
        (self.root / "Art/a.meta").write_text("guid: " + "f" * 32)
        self.assertEqual([x["code"] for x in scan(self.root)], ["missing", "orphan"])

    def test_cli(self):
        cmd = [sys.executable, str(Path(__file__).with_name("meta_check.py")), "--json"]
        for folder, code in [(self.root, 0), (self.root / "absent", 2), (self.root.parent, 1)]:
            if code == 1:
                (self.root / "test.txt").touch()
            result = subprocess.run(cmd + [str(folder)], capture_output=True, text=True)
            self.assertEqual(result.returncode, code)
            if code == 1:
                self.assertEqual(json.loads(result.stdout)[0]["path"], "test.txt")


if __name__ == "__main__":
    unittest.main()
