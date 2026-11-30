#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Make a SwiftPM XCFramework ZIP with fixed timestamps and preserved symlinks."""

import argparse
import os
from pathlib import Path
import shutil
import stat
import tempfile
import zipfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("framework", type=Path)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()

    root = args.framework
    if root.name != "onnxruntime.xcframework" or root.is_symlink() or not root.is_dir():
        parser.error("framework must be a provisioned onnxruntime.xcframework directory")
    if args.archive.resolve().is_relative_to(root.resolve()):
        parser.error("archive must be outside the framework directory")

    with tempfile.TemporaryDirectory(prefix=".archive-", dir=args.archive.parent) as staging:
        staged_archive = Path(staging) / args.archive.name
        write_archive(root, staged_archive)
        os.link(staged_archive, args.archive)


def write_archive(root, destination):
    paths = [root, *sorted(root.rglob("*"))]
    with zipfile.ZipFile(destination, mode="x") as archive:
        for path in paths:
            name = path.relative_to(root.parent).as_posix()
            if path.is_symlink():
                entry = zip_info(name, stat.S_IFLNK | 0o777)
                archive.writestr(entry, os.fsencode(path.readlink()))
            elif path.is_dir():
                entry = zip_info(name + "/", stat.S_IFDIR | 0o755)
                entry.external_attr |= 0x10
                archive.writestr(entry, b"")
            elif path.is_file():
                executable = path.stat().st_mode & 0o111
                entry = zip_info(name, stat.S_IFREG | (0o755 if executable else 0o644))
                entry.compress_type = zipfile.ZIP_DEFLATED
                with path.open("rb") as source, archive.open(entry, mode="w") as target:
                    shutil.copyfileobj(source, target)
            else:
                raise ValueError(f"Unexpected file type: {path}")


def zip_info(name, mode):
    entry = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
    entry.create_system = 3
    entry.external_attr = mode << 16
    return entry


if __name__ == "__main__":
    main()
