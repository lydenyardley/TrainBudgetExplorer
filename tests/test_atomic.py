"""The atomic replace lives in one helper, and that helper waits out a lock.

Windows refuses a replace while another process holds the destination open.
`replace_with_retry` is the wait; a direct `os.replace` or `Path.replace`
elsewhere skips it, and a download that hits the lock then fails for a reason
the helper already knows how to survive.
"""

from __future__ import annotations

import ast
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from trainbudget.atomic import replace_with_retry

ROOT = Path(__file__).resolve().parents[1]
HELPER = "trainbudget/atomic.py"

#: Directories a build or a test run writes. A scan that read them would
#: report a copy of the tree rather than the tree. `feeds` is only skipped at
#: the root: `trainbudget/feeds/` is source, and a skip on the name would hide
#: the downloaders this check exists to hold.
SKIP_ROOTS = {
    ".git",
    ".venv",
    "feeds",
    "node_modules",
    "_cache",
    "_site",
    "_demo_site",
    "_shape_site",
    "_stations",
}
SKIP_PARTS = {"__pycache__"}


def python_files(root: Path) -> list[Path]:
    found: list[Path] = []
    for path in sorted(root.rglob("*.py")):
        relative = path.relative_to(root)
        if relative.parts[0] in SKIP_ROOTS:
            continue
        if any(part in SKIP_PARTS for part in relative.parts):
            continue
        found.append(path)
    return found


def direct_replaces(root: Path) -> list[str]:
    """`path:line: call` for every file replace that is not the helper's own.

    `os.replace` is the call the helper exists to wrap. `Path.replace` with one
    argument is the same operation under another name: `str.replace` always
    takes two, and `datetime.replace` takes keywords, so a one-argument
    `.replace` is the path method.
    """
    found: list[str] = []
    for path in python_files(root):
        relative = path.relative_to(root).as_posix()
        if relative == HELPER:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=relative)
        imported_replace = {
            alias.asname or alias.name
            for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom) and node.module == "os"
            for alias in node.names
            if alias.name == "replace"
        }
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            call = _replace_call(node, imported_replace)
            if call:
                found.append(f"{relative}:{node.lineno}: {call}")
    return found


def _replace_call(node: ast.Call, imported_replace: set[str]) -> str:
    func = node.func
    if isinstance(func, ast.Attribute) and func.attr == "replace":
        if isinstance(func.value, ast.Name) and func.value.id == "os":
            return "os.replace"
        if len(node.args) == 1 and not node.keywords:
            return "Path.replace"
        return ""
    if isinstance(func, ast.Name) and func.id in imported_replace:
        return "os.replace"
    return ""


class DirectReplaceTest(unittest.TestCase):
    def test_no_file_replaces_outside_the_helper(self) -> None:
        offences = direct_replaces(ROOT)
        self.assertEqual(
            offences,
            [],
            "a replace outside trainbudget.atomic.replace_with_retry skips the "
            "wait for a sharing lock:\n  " + "\n  ".join(offences),
        )

    def test_the_scan_names_a_direct_os_replace(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "seed.py").write_text(
                "import os\nos.replace('a', 'b')\n", encoding="utf-8"
            )
            self.assertEqual(direct_replaces(root), ["seed.py:2: os.replace"])

    def test_the_scan_names_a_direct_path_replace(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "seed.py").write_text(
                "from pathlib import Path\nPath('a').replace(Path('b'))\n",
                encoding="utf-8",
            )
            self.assertEqual(direct_replaces(root), ["seed.py:2: Path.replace"])

    def test_the_scan_reads_the_downloaders_under_trainbudget_feeds(self) -> None:
        # A skip on the folder name `feeds` would pass this suite while the
        # downloaders still called os.replace, which is the defect it is for.
        scanned = {path.relative_to(ROOT).as_posix() for path in python_files(ROOT)}
        self.assertIn("trainbudget/feeds/dtd_download.py", scanned)
        self.assertIn("trainbudget/feeds/schedule_download.py", scanned)

    def test_a_string_replace_is_not_a_file_replace(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "ok.py").write_text(
                "print('a'.replace('a', 'b'))\n", encoding="utf-8"
            )
            self.assertEqual(direct_replaces(root), [])


class ReplaceWithRetryTest(unittest.TestCase):
    def test_a_transient_lock_is_waited_out(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp) / "dest"
            destination.write_text("old", encoding="utf-8")
            temporary = Path(tmp) / "new"
            temporary.write_text("new", encoding="utf-8")
            attempts = {"n": 0}
            real = Path.replace

            def flaky(self: Path, target: Path) -> Path:
                attempts["n"] += 1
                if attempts["n"] < 3:
                    raise PermissionError("locked")
                return real(self, target)

            with mock.patch.object(Path, "replace", flaky):
                with mock.patch("trainbudget.atomic.time.sleep") as slept:
                    replace_with_retry(temporary, destination)
            self.assertEqual(destination.read_text(encoding="utf-8"), "new")
            self.assertFalse(temporary.exists())
            self.assertEqual(attempts["n"], 3)
            self.assertEqual(slept.call_count, 2)

    def test_a_lock_that_never_lifts_still_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp) / "dest"
            destination.write_text("old", encoding="utf-8")
            temporary = Path(tmp) / "new"
            temporary.write_text("new", encoding="utf-8")

            def locked(self: Path, target: Path) -> Path:
                raise PermissionError("locked")

            with mock.patch.object(Path, "replace", locked):
                with mock.patch("trainbudget.atomic.time.sleep"):
                    with self.assertRaises(PermissionError):
                        replace_with_retry(temporary, destination, attempts=3)
            self.assertEqual(destination.read_text(encoding="utf-8"), "old")


if __name__ == "__main__":
    unittest.main()
