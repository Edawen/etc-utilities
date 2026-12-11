# Copyright © 2026 Edward Teach Computing. All rights reserved.
# SPDX-License-Identifier: GPL-3.0-only
# Licensed under GNU GPL version 3 only; see LICENSE.
# Modified 2026-12-10: reorganized from standalone v0.1.4.

"""Hash files and coordinate per-folder verification."""

from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import stat
from .manifest import SUMS_NAME, parse_sums, expected_digest, read_sums, append_sums
from .windows_lock import folder_lock

@dataclass(frozen=True)
class CheckResult:
    """One selected file's outcome, computed digest, and explanatory text."""

    path: Path
    status: str
    digest: str = "-"
    detail: str = ""


def file_signature(info):
    """Return the identity and observable content version of an open file."""
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns


def hash_file(path):
    """Stream a regular file and reject detectable changes during the read."""
    digest = hashlib.sha512()
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        if not stat.S_ISREG(before.st_mode):
            raise ValueError("Drop regular files only")
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
        after = os.fstat(stream.fileno())
    # Compare identity, size, and write time on the open file and at its path.
    if (
        file_signature(before) != file_signature(after)
        or file_signature(after) != file_signature(path.stat())
    ):
        raise OSError("File changed during hashing; drop it again when it is stable")
    return digest.hexdigest()


def check_folder(path, indexed_files, results):
    """Verify or enroll the selected files under one folder's checksum list."""
    pending = {}
    try:
        with folder_lock(path):
            original = read_sums(path)
            entries = parse_sums(original or b"")
            for index, file in indexed_files:
                try:
                    expected = expected_digest(file, entries)
                    actual = hash_file(file)
                except (OSError, ValueError) as error:
                    results[index] = CheckResult(file, "FAIL", detail=str(error))
                    continue
                if expected is None:
                    pending[index] = CheckResult(file, "PASS", actual, "added")
                elif actual == expected:
                    results[index] = CheckResult(file, "PASS", actual, "verified")
                else:
                    results[index] = CheckResult(file, "FAIL", actual, f"expected {expected}")
            if pending:
                # Only mark a newly hashed file as added after the write works.
                append_sums(path, original, pending.values())
                results.update(pending)
    except (OSError, ValueError) as error:
        for index, file in indexed_files:
            if index not in results:
                calculated = pending[index].digest if index in pending else "-"
                results[index] = CheckResult(file, "FAIL", calculated, str(error))


def check_files(selections):
    """Process each distinct dropped file in display order and group writes by folder."""
    by_manifest = {}
    results = {}
    seen = set()
    for index, selection in enumerate(selections):
        path = Path(selection)
        try:
            if path.is_symlink():
                raise ValueError("Symbolic links are not supported")
            path = path.resolve(strict=True)
            if not path.is_file():
                raise ValueError("Drop regular files only")
            if path.name.casefold() == SUMS_NAME.casefold():
                raise ValueError(f"{SUMS_NAME} cannot contain its own checksum")
        except (OSError, ValueError) as error:
            results[index] = CheckResult(path, "FAIL", detail=str(error))
            continue
        if str(path) in seen:
            continue
        seen.add(str(path))
        by_manifest.setdefault(str(path.parent / SUMS_NAME), []).append((index, path))
    for manifest, indexed_files in by_manifest.items():
        check_folder(Path(manifest), indexed_files, results)
    return [results[index] for index in sorted(results)]
