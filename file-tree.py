#!/usr/bin/env python3
"""Write a literal File Structure of a Root folder to an Output text file."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

BUILT_IN_IGNORED_PATHS = frozenset(
    {".git", "node_modules", "__pycache__", ".venv", "venv"}
)
DEFAULT_OUTPUT_NAME = "file-structure.txt"
CONFIG_NAME = "file-tree.json"
ERROR_MARKER = " [error]"


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        root = resolve_root(args.root)
        config = load_config(root)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    ignored = resolve_ignored_paths(
        use_builtins=not args.no_builtin_ignores,
        config_ignored=config.get("ignored_paths", []),
        cli_ignored=args.ignore,
    )
    output = resolve_output(root, args.output, config.get("output"))

    try:
        tree = build_file_structure(root, ignored=ignored, output_path=output)
    except OSError as exc:
        print(f"Cannot walk Root: {exc}", file=sys.stderr)
        return 1

    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(tree, encoding="utf-8")
    except OSError as exc:
        print(f"Cannot write Output: {exc}", file=sys.stderr)
        return 1

    return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Write a literal File Structure of a Root folder to Output."
    )
    parser.add_argument(
        "root",
        nargs="?",
        default=None,
        help="Root directory to walk (default: current working directory)",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help="Output path for the File Structure (default: file-structure.txt in Root)",
    )
    parser.add_argument(
        "--ignore",
        action="append",
        default=[],
        metavar="NAME",
        help="Additional basename Ignored Path for this run (repeatable)",
    )
    parser.add_argument(
        "--no-builtin-ignores",
        action="store_true",
        help="Disable Built-in Ignored Paths for this run",
    )
    return parser.parse_args(argv)


def resolve_root(root_arg: str | None) -> Path:
    root = Path(root_arg) if root_arg is not None else Path.cwd()
    root = root.resolve()
    if not root.exists():
        raise ValueError(f"Root does not exist: {root}")
    if not root.is_dir():
        raise ValueError(f"Root is not a directory: {root}")
    return root


def load_config(root: Path) -> dict:
    path = root / CONFIG_NAME
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Invalid Config {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"Invalid Config {path}: expected a JSON object")
    ignored = data.get("ignored_paths", [])
    if ignored is None:
        ignored = []
    if not isinstance(ignored, list) or not all(isinstance(x, str) for x in ignored):
        raise ValueError(f"Invalid Config {path}: ignored_paths must be a list of strings")
    output = data.get("output")
    if output is not None and not isinstance(output, str):
        raise ValueError(f"Invalid Config {path}: output must be a string")
    return {"ignored_paths": ignored, "output": output}


def resolve_ignored_paths(
    *,
    use_builtins: bool,
    config_ignored: list[str],
    cli_ignored: list[str],
) -> frozenset[str]:
    names: set[str] = set()
    if use_builtins:
        names |= BUILT_IN_IGNORED_PATHS
    names.update(config_ignored)
    names.update(cli_ignored)
    return frozenset(names)


def resolve_output(root: Path, cli_output: str | None, config_output: str | None) -> Path:
    if cli_output is not None:
        path = Path(cli_output)
    elif config_output is not None:
        path = Path(config_output)
    else:
        path = Path(DEFAULT_OUTPUT_NAME)
    if not path.is_absolute():
        path = root / path
    return path.resolve()


def build_file_structure(
    root: Path,
    *,
    ignored: frozenset[str],
    output_path: Path,
) -> str:
    lines = [f"{root.name}/"]
    lines.extend(_walk_dir(root, prefix="", ignored=ignored, output_path=output_path))
    return "\n".join(lines) + "\n"


def _entry_kind(entry: Path) -> tuple[bool, bool]:
    """Return (is_symlink, is_real_directory). Raises OSError if unreadable."""
    is_link = entry.is_symlink()
    is_dir = entry.is_dir() and not is_link
    return is_link, is_dir


def _walk_dir(
    directory: Path,
    *,
    prefix: str,
    ignored: frozenset[str],
    output_path: Path,
) -> list[str]:
    entries = list(directory.iterdir())

    dirs: list[Path] = []
    files: list[Path] = []
    for entry in entries:
        if entry.name in ignored:
            continue
        try:
            if entry.resolve() == output_path:
                continue
        except OSError:
            pass

        try:
            _, is_dir = _entry_kind(entry)
        except OSError:
            files.append(entry)
            continue

        if is_dir:
            dirs.append(entry)
        else:
            files.append(entry)

    dirs.sort(key=lambda p: p.name)
    files.sort(key=lambda p: p.name)
    ordered = dirs + files
    lines: list[str] = []

    for index, entry in enumerate(ordered):
        last = index == len(ordered) - 1
        connector = "└── " if last else "├── "
        child_prefix = prefix + ("    " if last else "│   ")

        try:
            _, is_dir = _entry_kind(entry)
        except OSError as exc:
            lines.append(f"{prefix}{connector}{entry.name}{ERROR_MARKER}: {exc}")
            continue

        if is_dir:
            try:
                child_lines = _walk_dir(
                    entry,
                    prefix=child_prefix,
                    ignored=ignored,
                    output_path=output_path,
                )
            except OSError as exc:
                lines.append(f"{prefix}{connector}{entry.name}/{ERROR_MARKER}: {exc}")
                continue
            lines.append(f"{prefix}{connector}{entry.name}/")
            lines.extend(child_lines)
        else:
            # Symlinks and regular files are listed by name only (never followed).
            try:
                entry.lstat()
                lines.append(f"{prefix}{connector}{entry.name}")
            except OSError as exc:
                lines.append(f"{prefix}{connector}{entry.name}{ERROR_MARKER}: {exc}")

    return lines


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1) from exc
