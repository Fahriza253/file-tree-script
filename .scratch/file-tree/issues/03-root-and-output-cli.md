# 03 — Root path and Output CLI override

**What to build:** The user can pass an optional Root path and an Output path via CLI (`-o` / `--output`) so the script can describe any folder and write to a chosen destination without relying on cwd or the default Output name. CLI Output overrides the default for that run.

**Blocked by:** 01 — Generate File Structure to default Output

**Status:** done

- [x] An optional Root path argument walks that directory instead of cwd
- [x] `-o` / `--output` writes the File Structure to the given path
- [x] Omitting Output still defaults to `file-structure.txt` inside Root
- [x] This run’s Output path is still excluded from the File Structure when Output is customized
- [x] Invalid Root fails the run clearly (does not write a misleading partial tree as success)
