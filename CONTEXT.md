# File Tree Scripts

A single-purpose tool that produces a text representation of a folder's contents on disk.

## Language

**File Structure**:
A literal text tree of directories and files as they exist on the filesystem — not an IDE project view or other presentation layer. Within each directory, entries are ordered directories first, then files, alphabetical by name within each group.
_Avoid_: Project view, outline, Android Studio tree

**Root**:
The directory whose contents are walked to produce a File Structure. Given as an optional path; when omitted, Root is the process current working directory.
_Avoid_: Script directory, project root (unless that path is explicitly the Root)

**Ignored Path**:
A basename (path segment) that, when it appears anywhere under Root, excludes that entry and its entire subtree from the File Structure. Matching is by name only — not globs and not `.gitignore` rules.
_Avoid_: Glob, gitignore pattern, filtered file

**Config**:
The persistent defaults for a run: Ignored Paths and the default Output location. Config belongs to Root as `file-tree.json` — it describes that tree, not the script install. Config is optional; when absent, the run uses built-in defaults. A run may override Config via invocation options without changing the stored defaults.
_Avoid_: Settings file, preferences (vague); tool-global config (v1); "one script file" as if Config cannot exist

**Built-in Ignored Paths**:
A small fixed set of basenames always treated as Ignored Paths, even when Root has no Config: `.git`, `node_modules`, `__pycache__`, `.venv`, `venv`. They exist so a zero-setup run stays usable on real projects. Effective Ignored Paths are the union of Built-in Ignored Paths, Config Ignored Paths, and any invocation additions — unless the invocation disables Built-in Ignored Paths for that run.
_Avoid_: Hidden files (not all hidden names are built-in ignores); IDE/build folders as built-ins (`dist`, `build`, `.idea`, `.vscode`)

**Output**:
The destination text file that receives the generated File Structure for a run. When neither invocation nor Config specifies otherwise, Output is `file-structure.txt` inside Root. The Output path for the current run is excluded from that run's File Structure. If Output already exists, it is overwritten.
_Avoid_: Report, dump, log; default beside the script; append; auto-numbered copies

**Symlink**:
A filesystem entry listed in the File Structure by name but never followed — the walk does not descend through directory Symlinks or read through file Symlinks as if they were their targets.
_Avoid_: Shortcut (Windows term for a different concept); junction (unless treated explicitly later)

**Unreadable Entry**:
An entry under Root that cannot be fully inspected (permissions, IO error, and similar). It still appears in the File Structure with an explicit error marker; the walk continues with other entries.
_Avoid_: Silent skip; fatal error (unless the whole run cannot start, e.g. invalid Root)
