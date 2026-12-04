#!/usr/bin/env python3
"""Statically verify ARM ELF interpreters and recursive shared-library closure in a staged root."""
import os
import re
import subprocess
import sys
from collections import deque
from pathlib import Path


def run_readelf(*args):
    result = subprocess.run(["readelf", *args], text=True, capture_output=True)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"readelf failed: {args}")
    return result.stdout


def elf_identity(path):
    header = run_readelf("-h", str(path))
    if not re.search(r"Class:\s+ELF32", header):
        raise RuntimeError(f"not ELF32: {path}")
    if not re.search(r"Machine:\s+ARM", header):
        raise RuntimeError(f"not ARM ELF: {path}")
    return header


def needed_libraries(path):
    dynamic = run_readelf("-d", str(path))
    return re.findall(r"\(NEEDED\).*?\[([^]]+)\]", dynamic)


def interpreter(path):
    program_headers = run_readelf("-l", str(path))
    match = re.search(r"Requesting program interpreter:\s*([^]]+)", program_headers)
    return match.group(1).strip() if match else None


def main():
    if len(sys.argv) < 3:
        raise SystemExit("Usage: verify-arm-elf-deps.py ROOTFS ELF_PATH [ELF_PATH ...]")
    root = Path(sys.argv[1]).resolve()
    if not root.is_dir():
        raise SystemExit(f"rootfs directory not found: {root}")

    search_roots = [root / "lib", root / "usr/lib", root / "usr/local/lib"]
    library_index = {}
    for search_root in search_roots:
        if not search_root.exists():
            continue
        for current, dirs, files in os.walk(search_root, followlinks=False):
            dirs.sort()
            for name in sorted(files):
                library_index.setdefault(name, Path(current) / name)

    queue = deque()
    visited = set()
    for relative in sys.argv[2:]:
        target = root / relative.lstrip("/")
        if not target.is_file():
            raise RuntimeError(f"missing ELF target: {target}")
        elf_identity(target)
        interp = interpreter(target)
        if interp:
            interpreter_path = root / interp.lstrip("/")
            if not interpreter_path.exists():
                raise RuntimeError(f"missing ELF interpreter for {relative}: {interp}")
            elf_identity(interpreter_path)
            queue.append(interpreter_path)
        queue.append(target)
        print(f"TARGET OK: {relative} ({interp or 'no PT_INTERP'})")

    while queue:
        current = queue.popleft()
        real = current.resolve()
        key = str(real)
        if key in visited:
            continue
        visited.add(key)
        elf_identity(real)
        for soname in needed_libraries(real):
            candidate = library_index.get(soname)
            if candidate is None or not candidate.exists():
                raise RuntimeError(f"unresolved DT_NEEDED {soname} required by {current}")
            elf_identity(candidate)
            print(f"RESOLVED: {soname} -> {candidate.relative_to(root)}")
            queue.append(candidate)

    print(f"PASS: {len(sys.argv) - 2} target ELF files; {len(visited)} unique ARM ELF objects; recursive DT_NEEDED closure complete")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
