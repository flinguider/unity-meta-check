# Unity Meta Check

Catch missing asset metadata before a teammate opens a fresh checkout. This read-only Python CLI scans the Assets tree without launching Unity or installing dependencies.

## Quick start

Download meta_check.py and run it with Python 3.10 or later. Give it your Unity project folder or its Assets directory.

    python meta_check.py "My Game"
    python meta_check.py "My Game" --json

Omit the path to check the current project. Paths in reports are relative to Assets.

    missing    Art/Boat.prefab  Missing sibling .meta file
    orphan     Art/Raft.prefab.meta  No matching asset or directory
    2 finding(s) under Assets

In this example, check whether Raft was renamed to Boat. If so, move its original metadata alongside the renamed asset to preserve references. Review version history before deleting or regenerating metadata.

## Checks

| Finding | What to review |
| --- | --- |
| missing | File or directory without a matching .meta file |
| orphan | Metadata left behind by a move or deletion |
| invalid | Missing, repeated, malformed or all-zero top-level GUID |
| duplicate | Multiple metadata files sharing a GUID, listed individually |
| symlink | Symbolic link skipped during traversal |

For CI, run on a clean checkout before importing assets. Exit codes are 0 for clean, 1 for findings and 2 for usage or scan errors. JSON output is an array of objects with code, path and detail fields. Errors go to stderr.

## Scope and contributions

This checks the filesystem, including untracked files. It skips dot names, CVS and names ending in a tilde. It expects standard Unity text metadata with an unindented guid line. It does not resolve scene references, inspect Packages or emulate every Unity import rule. Empty directories omitted by Git may leave orphan metadata.

Run the tests with Python from this repository.

    python -m unittest -v

For a bug report, include a minimal example with synthetic file names and GUIDs, your OS and the expected finding. Please keep private game assets out of issues.

MIT licensed. See LICENSE.
