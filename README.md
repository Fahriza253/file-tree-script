# File Tree Scripts

A simple Python script that writes a **literal** text tree of a folder’s contents on disk — not an IDE project view.

Domain language lives in `[CONTEXT.md](./CONTEXT.md)`.

First time? See **[How to use](./docs/HOW_TO_USE.md)**.

## How it works

1. Run `file-tree.py` against a **Root** (optional path; default = current working directory).
2. The script walks Root, skips **Ignored Paths**, and writes a **File Structure** to **Output**.
3. Open the Output file. Done.

```bash
# Root = cwd → writes ./file-structure.txt
file-tree.py

# Explicit Root and Output
file-tree.py /path/to/project -o MY_STRUCTURE_FILE.txt
```

### Defaults

| Concern                | Default                                                  |
| ---------------------- | -------------------------------------------------------- |
| Root                   | Process current working directory                        |
| Output                 | `file-structure.txt` inside Root (overwrites if present) |
| Config                 | Optional `file-tree.json` inside Root                    |
| Built-in Ignored Paths | `.git`, `node_modules`, `__pycache__`, `.venv`, `venv`   |

This run’s Output path is omitted from the File Structure so the artifact does not list itself.

### Config (`file-tree.json` in Root)

Optional. Sticky defaults for that tree; CLI overrides win for the run without editing the file.

```json
{
  "ignored_paths": ["dist", "build", ".idea"],
  "output": "docs/structure.txt"
}
```

- **Ignored Paths** match by **basename** anywhere under Root (not globs, not `.gitignore`). A match excludes that entry and its entire subtree.
- Effective ignores = built-ins ∪ Config ∪ CLI additions, unless the invocation disables built-ins for that run.

## Example output

```text
MyApplication/
├── app/
│   ├── java/
│   │   └── com/
│   │       └── example/
│   │           └── myapp/
│   │               ├── MainActivity.kt
│   │               ├── data/
│   │               └── ui/
│   ├── manifests/
│   │   └── AndroidManifest.xml
│   └── res/
│       └── drawable/
├── build.gradle.kts
├── file-tree.json
├── gradle.properties
└── settings.gradle.kts
```

Within each directory: directories first, then files, alphabetical by name. Symlinks are listed by name and never followed. Unreadable entries appear with an explicit error marker; the walk continues.

## Specs

- MUST run on Windows, Linux, and macOS
- MUST handle large directory trees smoothly
- MUST list every detected entry under Root except Ignored Paths (and except this run’s Output)
- MUST support optional Root `file-tree.json` for ignored paths and default Output
- MUST allow CLI overrides of Config for a single run
- Keep it simple stupid — one executable script plus optional per-Root Config
