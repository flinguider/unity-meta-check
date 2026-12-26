"""Read-only Unity asset metadata checks. Python 3.10+."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import sys

GUID = re.compile(r"^guid:[ \t]*([a-fA-F0-9]{32})[ \t]*$", re.MULTILINE)


def scan(root):
    issues = []
    owners = defaultdict(list)

    def report(code, path, detail):
        issues.append(dict(code=code, path=path.relative_to(root).as_posix(), detail=detail))

    def visit(folder):
        children = {p.name: p for p in folder.iterdir()}
        for name, path in sorted(children.items()):
            base = name.removesuffix(".meta")
            if base.startswith(".") or base.endswith("~") or base.lower() == "cvs":
                continue
            if path.is_symlink():
                report("symlink", path, "Skipped symbolic link")
                continue
            if name.endswith(".meta"):
                if base not in children:
                    report("orphan", path, "No matching asset or directory")
                if not path.is_file():
                    report("invalid", path, "Expected a metadata file")
                    continue
                ids = GUID.findall(path.read_text(encoding="utf-8-sig", errors="replace"))
                if len(ids) != 1 or ids[0] == "0" * 32:
                    report("invalid", path, "Expected one nonzero 32-digit hexadecimal guid")
                else:
                    owners[ids[0].lower()].append(path)
            else:
                if name + ".meta" not in children:
                    report("missing", path, "Missing sibling .meta file")
                if path.is_dir():
                    visit(path)

    visit(root)
    for guid, paths in owners.items():
        if len(paths) > 1:
            for path in paths:
                report("duplicate", path, f"GUID {guid} appears {len(paths)} times")
    return sorted(issues, key=lambda row: (row["path"], row["code"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", nargs="?", type=Path, default=Path.cwd(),
                        help="Unity project root or Assets directory")
    parser.add_argument("--json", action="store_true", help="Print a JSON array")
    args = parser.parse_args()
    root = args.project.resolve()
    if root.name != "Assets":
        root = root / "Assets"
    if not root.is_dir():
        parser.error(f"Assets directory not found at {root}")
    try:
        issues = scan(root)
    except OSError as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(issues, indent=2))
    else:
        for item in issues:
            print("{code:10} {path}  {detail}".format(**item))
        print(f"{len(issues)} finding(s) under Assets")
    return int(bool(issues))


if __name__ == "__main__":
    sys.exit(main())
