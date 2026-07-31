"""Tests at the CLI seam of file-tree.py — Output file + exit code."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "file-tree.py"


def run_script(
    cwd: Path,
    *args: str,
    check: bool = True,
) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
    )
    if check and result.returncode != 0:
        raise AssertionError(
            f"exit {result.returncode}\nstdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        )
    return result


class FileTreeTestCase(unittest.TestCase):
    def _temp_dir(self) -> Path:
        import tempfile

        d = tempfile.mkdtemp(prefix="file-tree-")
        self.addCleanup(self._rmtree, d)
        return Path(d)

    @staticmethod
    def _rmtree(path: str) -> None:
        import shutil

        shutil.rmtree(path, ignore_errors=True)


class GenerateDefaultOutputTests(FileTreeTestCase):
    def test_no_args_writes_ordered_tree_to_file_structure_txt(self) -> None:
        fixture = self._temp_dir()
        (fixture / "zebra.txt").write_text("z\n", encoding="utf-8")
        (fixture / "alpha").mkdir()
        (fixture / "alpha" / "nested.txt").write_text("n\n", encoding="utf-8")
        (fixture / "beta.txt").write_text("b\n", encoding="utf-8")

        run_script(fixture)

        output = (fixture / "file-structure.txt").read_text(encoding="utf-8")
        expected = (
            f"{fixture.name}/\n"
            "├── alpha/\n"
            "│   └── nested.txt\n"
            "├── beta.txt\n"
            "└── zebra.txt\n"
        )
        self.assertEqual(output, expected)
        self.assertNotIn("file-structure.txt", output)

    def test_rerun_overwrites_existing_output(self) -> None:
        fixture = self._temp_dir()
        (fixture / "only.txt").write_text("1\n", encoding="utf-8")
        out = fixture / "file-structure.txt"
        out.write_text("STALE\n", encoding="utf-8")

        run_script(fixture)

        text = out.read_text(encoding="utf-8")
        self.assertNotIn("STALE", text)
        self.assertIn("only.txt", text)


class BuiltinIgnoredPathsTests(FileTreeTestCase):
    def test_builtin_basenames_and_subtrees_are_omitted_without_config(self) -> None:
        fixture = self._temp_dir()
        (fixture / "keep.txt").write_text("k\n", encoding="utf-8")
        for name in (".git", "node_modules", "__pycache__", ".venv", "venv"):
            d = fixture / name
            d.mkdir()
            (d / "secret.txt").write_text("nope\n", encoding="utf-8")
        nested = fixture / "src" / "node_modules"
        nested.mkdir(parents=True)
        (nested / "pkg.js").write_text("x\n", encoding="utf-8")
        (fixture / "src" / "app.py").write_text("print()\n", encoding="utf-8")

        run_script(fixture)

        output = (fixture / "file-structure.txt").read_text(encoding="utf-8")
        for name in (".git", "node_modules", "__pycache__", ".venv", "venv", "secret.txt", "pkg.js"):
            self.assertNotIn(name, output)
        self.assertIn("keep.txt", output)
        self.assertIn("app.py", output)
        self.assertIn("src/", output)


class RootAndOutputCliTests(FileTreeTestCase):
    def test_explicit_root_and_output_override(self) -> None:
        parent = self._temp_dir()
        root = parent / "project"
        root.mkdir()
        (root / "src").mkdir()
        (root / "src" / "main.py").write_text("x\n", encoding="utf-8")
        (root / "readme.md").write_text("r\n", encoding="utf-8")
        out = parent / "custom-tree.txt"

        run_script(parent, str(root), "-o", str(out))

        text = out.read_text(encoding="utf-8")
        expected = (
            "project/\n"
            "├── src/\n"
            "│   └── main.py\n"
            "└── readme.md\n"
        )
        self.assertEqual(text, expected)
        self.assertFalse((root / "file-structure.txt").exists())
        self.assertNotIn("custom-tree.txt", text)

    def test_default_output_still_inside_explicit_root(self) -> None:
        parent = self._temp_dir()
        root = parent / "app"
        root.mkdir()
        (root / "a.txt").write_text("a\n", encoding="utf-8")

        run_script(parent, str(root))

        out = root / "file-structure.txt"
        self.assertTrue(out.is_file())
        self.assertEqual(
            out.read_text(encoding="utf-8"),
            "app/\n└── a.txt\n",
        )

    def test_invalid_root_fails_without_writing_success_tree(self) -> None:
        parent = self._temp_dir()
        missing = parent / "nope"
        out = parent / "should-not-exist.txt"

        result = run_script(parent, str(missing), "-o", str(out), check=False)

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Root", result.stderr)
        self.assertFalse(out.exists())


class ConfigAndIgnoreResolutionTests(FileTreeTestCase):
    def test_missing_config_uses_builtins(self) -> None:
        fixture = self._temp_dir()
        (fixture / "ok.txt").write_text("o\n", encoding="utf-8")
        (fixture / "node_modules").mkdir()
        (fixture / "node_modules" / "x").write_text("x\n", encoding="utf-8")

        run_script(fixture)

        output = (fixture / "file-structure.txt").read_text(encoding="utf-8")
        self.assertIn("ok.txt", output)
        self.assertNotIn("node_modules", output)

    def test_config_ignored_paths_union_with_builtins(self) -> None:
        fixture = self._temp_dir()
        (fixture / "file-tree.json").write_text(
            '{"ignored_paths": ["dist", "build"]}\n',
            encoding="utf-8",
        )
        (fixture / "keep.txt").write_text("k\n", encoding="utf-8")
        (fixture / "dist").mkdir()
        (fixture / "dist" / "out.js").write_text("o\n", encoding="utf-8")
        (fixture / "build").mkdir()
        (fixture / "node_modules").mkdir()
        (fixture / "node_modules" / "pkg").write_text("p\n", encoding="utf-8")

        run_script(fixture)

        output = (fixture / "file-structure.txt").read_text(encoding="utf-8")
        self.assertIn("keep.txt", output)
        self.assertIn("file-tree.json", output)
        self.assertNotIn("dist", output)
        self.assertNotIn("build", output)
        self.assertNotIn("node_modules", output)
        self.assertNotIn("out.js", output)

    def test_config_output_used_when_cli_omits_output(self) -> None:
        fixture = self._temp_dir()
        docs = fixture / "docs"
        docs.mkdir()
        (fixture / "file-tree.json").write_text(
            '{"output": "docs/structure.txt"}\n',
            encoding="utf-8",
        )
        (fixture / "a.txt").write_text("a\n", encoding="utf-8")

        run_script(fixture)

        out = docs / "structure.txt"
        self.assertTrue(out.is_file())
        self.assertFalse((fixture / "file-structure.txt").exists())
        text = out.read_text(encoding="utf-8")
        self.assertIn("a.txt", text)
        self.assertNotIn("structure.txt", text)

    def test_cli_adds_ignores_and_can_disable_builtins(self) -> None:
        fixture = self._temp_dir()
        (fixture / "file-tree.json").write_text(
            '{"ignored_paths": ["dist"]}\n',
            encoding="utf-8",
        )
        (fixture / "keep.txt").write_text("k\n", encoding="utf-8")
        (fixture / "dist").mkdir()
        (fixture / "tmp").mkdir()
        (fixture / "tmp" / "x.txt").write_text("x\n", encoding="utf-8")
        (fixture / "node_modules").mkdir()
        (fixture / "node_modules" / "pkg").write_text("p\n", encoding="utf-8")

        run_script(
            fixture,
            "--no-builtin-ignores",
            "--ignore",
            "tmp",
        )

        output = (fixture / "file-structure.txt").read_text(encoding="utf-8")
        self.assertIn("keep.txt", output)
        self.assertIn("node_modules", output)
        self.assertIn("pkg", output)
        self.assertNotIn("dist", output)
        self.assertNotIn("tmp", output)
        self.assertNotIn("x.txt", output)

    def test_cli_output_wins_over_config_output(self) -> None:
        fixture = self._temp_dir()
        (fixture / "file-tree.json").write_text(
            '{"output": "from-config.txt"}\n',
            encoding="utf-8",
        )
        (fixture / "a.txt").write_text("a\n", encoding="utf-8")
        cli_out = fixture / "from-cli.txt"

        run_script(fixture, "-o", str(cli_out))

        self.assertTrue(cli_out.is_file())
        self.assertFalse((fixture / "from-config.txt").exists())
        self.assertNotIn("from-cli.txt", cli_out.read_text(encoding="utf-8"))


class SymlinkAndUnreadableTests(FileTreeTestCase):
    def test_symlinks_listed_but_never_followed(self) -> None:
        fixture = self._temp_dir()
        real_dir = fixture / "real_dir"
        real_dir.mkdir()
        (real_dir / "inside.txt").write_text("in\n", encoding="utf-8")
        (fixture / "real_file.txt").write_text("rf\n", encoding="utf-8")
        (fixture / "link_dir").symlink_to(real_dir)
        (fixture / "link_file").symlink_to(fixture / "real_file.txt")
        # Cycle: should not hang or explode
        (fixture / "cycle").symlink_to(fixture)

        run_script(fixture)

        output = (fixture / "file-structure.txt").read_text(encoding="utf-8")
        self.assertIn("link_dir", output)
        self.assertIn("link_file", output)
        self.assertIn("cycle", output)
        self.assertIn("real_dir/", output)
        self.assertIn("inside.txt", output)
        # Symlink targets' contents must not appear under the symlink names
        self.assertNotRegex(output, r"link_dir/\n.*inside\.txt")
        # Only one listing of inside.txt (under real_dir), not via link_dir
        self.assertEqual(output.count("inside.txt"), 1)

    def test_unreadable_entry_marked_and_walk_continues(self) -> None:
        fixture = self._temp_dir()
        (fixture / "after.txt").write_text("a\n", encoding="utf-8")
        blocked = fixture / "blocked"
        blocked.mkdir()
        (blocked / "hidden.txt").write_text("h\n", encoding="utf-8")
        blocked.chmod(0o000)
        self.addCleanup(lambda: blocked.chmod(0o700))
        (fixture / "before.txt").write_text("b\n", encoding="utf-8")

        run_script(fixture)

        output = (fixture / "file-structure.txt").read_text(encoding="utf-8")
        self.assertIn("before.txt", output)
        self.assertIn("after.txt", output)
        self.assertIn("blocked", output)
        self.assertIn("[error]", output)
        self.assertNotIn("hidden.txt", output)


if __name__ == "__main__":
    unittest.main()
