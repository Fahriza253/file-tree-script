# 01 — Generate File Structure to default Output

**What to build:** Running the script with no arguments walks Root as the current working directory and writes a literal File Structure to `file-structure.txt` inside Root. Within each directory, entries are ordered directories first, then files, alphabetical by name. If Output already exists, it is overwritten. This run’s Output path does not appear in the File Structure. A user can open the Output file and see a complete text tree of what was walked.

**Blocked by:** None — can start immediately

**Status:** done

- [x] `file-tree.py` with no args produces `file-structure.txt` in the current working directory (Root = cwd)
- [x] Output is a literal filesystem tree (real nested paths), not an IDE-style project view
- [x] Within each directory: directories first, then files; alphabetical by name within each group
- [x] Re-running overwrites an existing Output file
- [x] This run’s Output path is absent from the generated File Structure
- [x] Behaviour is verifiable on a small fixture folder without needing Config or ignore features
