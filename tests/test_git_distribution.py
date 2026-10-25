"""Real Git readback: clone/archive must preserve hashes under Windows defaults."""
from pathlib import Path
import os
import shutil
import subprocess
import tempfile
import unittest
import zipfile


@unittest.skipUnless(shutil.which("git"), "Git is required for clone/archive acceptance")
class GitDistributionTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="git-eol-", dir=os.environ.get("WORKFLOW_TEST_TEMP"))
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.source = self.root / "source"
        self.source.mkdir()
        attributes = Path(__file__).resolve().parents[1] / ".gitattributes"
        self.expected = {
            ".gitattributes": attributes.read_bytes(),
            "README.md": b"Stable content hashes require LF.\nSecond line.\n",
            "accepted-pin.md": b"Existing content hashes also preserve CRLF.\r\nSecond line.\r\n",
            "image.png": b"\x89PNG\r\n\x1a\n\x00\xfffixture\r\n",
        }
        for name, data in self.expected.items():
            (self.source / name).write_bytes(data)
        self.env = dict(os.environ, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
                        GIT_TERMINAL_PROMPT="0")
        self.git("init", "--initial-branch=main", str(self.source))
        self.git("-C", str(self.source), "-c", "core.autocrlf=false", "add", "--", *self.expected)
        self.git("-C", str(self.source), "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                 "commit", "-m", "Original fixture")

    def git(self, *args):
        result = subprocess.run(["git", *args], capture_output=True, env=self.env, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr.decode(errors="replace")[-2000:])
        return result

    def test_clone_with_autocrlf_preserves_all_content_bytes(self):
        clone = self.root / "clone"
        self.git("clone", "--local", "--no-hardlinks", "--config", "core.autocrlf=true", str(self.source), str(clone))
        for name, data in self.expected.items():
            self.assertEqual((clone / name).read_bytes(), data, name)

    def test_archive_with_autocrlf_preserves_all_content_bytes(self):
        archive = self.root / "source.zip"
        self.git("-c", "core.autocrlf=true", "-C", str(self.source), "archive", "--format=zip",
                 "--output", str(archive), "HEAD")
        with zipfile.ZipFile(archive) as zipped:
            self.assertEqual(set(zipped.namelist()), set(self.expected))
            for name, data in self.expected.items():
                self.assertEqual(zipped.read(name), data, name)


if __name__ == "__main__":
    unittest.main()
