#!/usr/bin/env python3
"""
Read a pipe-separated list of tree-sitter parsers and build + copy queries.

Line format:  <dir>|<so-name>[|<extra-queries>]
Extra queries are comma-separated.
"""

import os
import shutil
import subprocess
import sys


def main() -> int:
    txt_path = sys.argv[1] if len(sys.argv) > 1 else "setup.txt"

    os.makedirs("parser", exist_ok=True)
    os.makedirs("queries", exist_ok=True)

    parsers_dir = os.path.abspath("parser")

    with open(txt_path, "r") as f:
        lines = f.readlines()

    for raw in lines:
        line = raw.strip()

        if not line or line.startswith("#"):
            continue

        parts = line.split("|")
        if len(parts) < 2:
            print(f"skip malformed line: {raw!r}", file=sys.stderr)
            continue

        dir_name = parts[0].strip()
        so_name = parts[1].strip()
        more_queries = parts[2].strip() if len(parts) > 2 else ""

        if not os.path.isdir(dir_name):
            print(f"skip: directory not found: {dir_name}", file=sys.stderr)
            continue

        so_path = os.path.join(parsers_dir, f"{so_name}.so")
        print(f"[build] {so_name}  (cwd={dir_name})  -> {so_path}")
        res = subprocess.run(
            ["tree-sitter", "build", "-o", so_path],
            cwd=dir_name,
        )
        if res.returncode != 0:
            print(f"build failed for {so_name}, skipping", file=sys.stderr)
            continue

        if not os.path.isfile(so_path):
            print(f"warning: expected {so_path} but it was not created",
                  file=sys.stderr)
            continue

        query_names = [so_name]
        if more_queries:
            query_names.extend(q.strip() for q in more_queries.split(",") if q.strip())

        for q in query_names:
            src = os.path.join("nvim-treesitter", "runtime", "queries", q)
            dst = os.path.join("queries", q)

            if not os.path.isdir(src):
                print(f"warning: query dir not found: {src}", file=sys.stderr)
                continue

            shutil.copytree(src, dst, dirs_exist_ok=True)
            print(f"[copy]  queries/{q}  <-  {src}")

    # queries from nvim-treesitter are not working
    if so_name == "python":
        src = os.path.join("tree-sitter-python", "queries")
        dst = os.path.join("queries", "python")

        shutil.copytree(src, dst, dirs_exist_ok=True)
        print(f"[copy] tree-sitter-python queries")

    return 0


if __name__ == "__main__":
    sys.exit(main())
