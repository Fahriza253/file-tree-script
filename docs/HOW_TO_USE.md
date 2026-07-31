# How to use

First-time walkthrough. For defaults, Config, and CLI options, see [README](../README.md).

## 1. Get ready

You need **Python 3**.

Clone or download this repository so you have `file-tree.py` on your machine.

## 2. Pick the folder to scan

**Root** (the folder to scan) is the directory you are _in_, or a path you pass on the command line — **not** the folder where the script lives.

```bash
cd /path/to/your-project
```

## 3. Run the script

```bash
python3 /path/to/file-tree-script/file-tree.py
```

If your shell is already inside the repo that contains the script, you can use:

```bash
python3 file-tree.py
```

Or pass Root explicitly:

```bash
python3 /path/to/file-tree-script/file-tree.py /path/to/your-project
```

## 4. Open the result

The script writes a **File Structure** (text tree) to **Output**.

By default that file is:

```text
/path/to/your-project/file-structure.txt
```

Open it in any text editor. Done.

## Next steps

Want a different Output path, sticky ignores, or one-off CLI flags? See [README](../README.md).
