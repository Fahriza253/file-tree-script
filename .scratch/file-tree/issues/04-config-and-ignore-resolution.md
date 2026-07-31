# 04 — Config plus ignore and CLI resolution

**What to build:** Optional Config at `file-tree.json` in Root supplies sticky defaults for Ignored Paths and default Output. Effective Ignored Paths are the union of Built-in Ignored Paths, Config Ignored Paths, and any CLI additions. CLI overrides Config for that run without editing the file, and the invocation can disable Built-in Ignored Paths when a full listing is needed.

**Blocked by:** 02 — Built-in Ignored Paths; 03 — Root path and Output CLI override

**Status:** done

- [x] Missing Config is valid; run uses built-in defaults
- [x] Config `ignored_paths` are basename Ignored Paths merged (union) with built-ins
- [x] Config `output` sets default Output when CLI does not pass `-o` / `--output`
- [x] CLI can add further Ignored Paths for a single run
- [x] CLI can disable Built-in Ignored Paths for a single run (Config/CLI adds still apply as specified)
- [x] CLI Output and Root behaviour from ticket 03 still win over Config for that run
- [x] Matching remains basename-only (not globs, not `.gitignore` semantics)
