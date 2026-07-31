# 02 — Built-in Ignored Paths

**What to build:** Zero-setup runs skip Built-in Ignored Paths — `.git`, `node_modules`, `__pycache__`, `.venv`, and `venv` — matched by basename anywhere under Root. Matching entries and their entire subtrees are excluded from the File Structure so large dependency and VCS dumps do not appear by default.

**Blocked by:** 01 — Generate File Structure to default Output

**Status:** done

- [x] Each of `.git`, `node_modules`, `__pycache__`, `.venv`, `venv` is excluded when present as a basename under Root
- [x] An ignored directory’s entire subtree is omitted (not listed empty)
- [x] Basename match applies at any depth (e.g. nested `node_modules`)
- [x] A fixture containing these names proves they do not appear in Output while sibling non-ignored entries still do
- [x] No Config file is required for built-ins to apply
