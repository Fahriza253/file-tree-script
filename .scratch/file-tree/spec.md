# File Tree Scripts — Spec

Source of truth for behaviour: repo [`README.md`](../../README.md) and domain glossary [`CONTEXT.md`](../../CONTEXT.md).

## Goal

A simple Python script that writes a **literal** File Structure of a Root folder to an Output text file — not an IDE project view.

## Core behaviour

- **Root**: optional path; default = process cwd
- **Output**: default `file-structure.txt` inside Root; overwrite; excluded from this run’s File Structure
- **Ordering**: directories first, then files; alphabetical within each group
- **Ignored Paths**: basename match anywhere under Root; prune subtree; not globs / not `.gitignore`
- **Built-in Ignored Paths**: `.git`, `node_modules`, `__pycache__`, `.venv`, `venv`
- **Config**: optional `file-tree.json` in Root; CLI overrides for the run
- **Effective ignores**: built-in ∪ Config ∪ CLI additions, unless invocation disables built-ins
- **Symlink**: list by name; never follow
- **Unreadable Entry**: show with error marker; continue walk

## Constraints

- Windows, Linux, macOS
- Large directory trees
- One executable script + optional per-Root Config
- KISS
