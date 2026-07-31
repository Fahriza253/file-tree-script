# 05 — Symlinks and Unreadable Entries

**What to build:** Symlinks appear in the File Structure by name but are never followed — the walk does not descend through directory Symlinks or treat file Symlinks as their targets. Unreadable Entries (permissions, IO errors, and similar) still appear with an explicit error marker, and the walk continues so the rest of the tree is still produced.

**Blocked by:** 01 — Generate File Structure to default Output

**Status:** done

- [x] A directory Symlink is listed but its target’s contents are not walked into the File Structure
- [x] A file Symlink is listed by name without being resolved as the target file’s content path
- [x] Cycles or out-of-Root targets via Symlinks do not explode or hang the walk
- [x] An Unreadable Entry appears in Output with an explicit error marker
- [x] After an Unreadable Entry, sibling and other reachable entries are still included
- [x] Behaviour is verifiable with a fixture that includes a Symlink and a deliberately unreadable path
