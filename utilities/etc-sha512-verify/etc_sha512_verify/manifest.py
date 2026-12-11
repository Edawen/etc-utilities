# Copyright © 2026 Edward Teach Computing. All rights reserved.
# SPDX-License-Identifier: GPL-3.0-only
# Licensed under GNU GPL version 3 only; see LICENSE.
# Modified 2026-12-10: reorganized from standalone v0.1.4.

"""Read and update GNU-style checksum manifests."""

from codecs import BOM_UTF8
import ntpath
import os
import re
import tempfile
from pathlib import Path

ALGORITHM_LABELS = {"sha1": "SHA-1", "sha256": "SHA-256", "sha512": "SHA-512"}
SUMS_NAMES = {name: f"{name.upper()}SUMS.txt" for name in ALGORITHM_LABELS}
SUMS_NAME = SUMS_NAMES["sha512"]
SUM_LINES = {
    name: re.compile(rf"([0-9a-fA-F]{{{length}}}) [ *](.+)")
    for name, length in (("sha1", 40), ("sha256", 64), ("sha512", 128))
}


GNU_ESCAPES = {"\\": "\\", "n": "\n", "r": "\r"}


def parse_sums(data, algorithm="sha512"):
    """Read UTF-8 GNU-style checksums, preserving unrelated entries on append."""
    entries = {}
    name = SUMS_NAMES[algorithm]
    pattern = SUM_LINES[algorithm]
    for number, line in enumerate(data.decode("utf-8-sig").split("\n"), 1):
        line = line.removesuffix("\r")
        if not line.strip():
            continue
        escaped = line.startswith("\\")
        match = pattern.fullmatch(line[1:] if escaped else line)
        if not match:
            raise ValueError(f"{name} has an invalid {ALGORITHM_LABELS[algorithm]} entry on line {number}")
        digest, filename = match.groups()
        if escaped:
            # GNU checksum tools place a leading backslash before an escaped row.
            parts = re.findall(r"\\(.)|([^\\]+)", filename)
            if any(escape and escape not in GNU_ESCAPES for escape, _ in parts):
                raise ValueError(f"{name} has an invalid escape on line {number}")
            if sum(len(text) + (2 if escape else 0) for escape, text in parts) != len(filename):
                raise ValueError(f"{name} has an incomplete escape on line {number}")
            filename = "".join(GNU_ESCAPES[escape] if escape else text for escape, text in parts)
        if "\x00" in filename:
            raise ValueError(f"{name} has a NUL in the filename on line {number}")
        key = ntpath.normpath(filename)
        if key in entries:
            raise ValueError(f"{name} has duplicate entries for {filename!r}")
        entries[key] = digest.lower()
    return entries


def expected_digest(path, entries, manifest_name=SUMS_NAME):
    """Find the record for a dropped file without merging distinct case variants."""
    file_path = str(path)
    matching_names = []
    for name in entries:
        candidate = ntpath.normpath(ntpath.join(str(path.parent), name))
        if candidate == file_path:
            matching_names.append(name)
        elif candidate.casefold() == file_path.casefold():
            # Windows directories can opt into case sensitivity. Check actual
            # file identity before accepting a different case spelling.
            try:
                if path.samefile(candidate):
                    matching_names.append(name)
            except FileNotFoundError:
                continue
    if len(matching_names) > 1:
        raise ValueError(f"{manifest_name} has conflicting names for this file")
    return entries[matching_names[0]] if matching_names else None


def read_sums(path):
    """Return the saved bytes, or None if there is no list to preserve."""
    if path.is_symlink():
        raise OSError(f"{path.name} is a symbolic link")
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return None


def append_sums(path, old, entries):
    """Publish the original bytes plus new GNU-style rows using a staged file."""
    previous = old or b""
    newline = b"\r\n" if b"\r\n" in previous else b"\n"
    rows = [f"{result.digest} *{result.path.name}".encode("utf-8") for result in entries]
    # Preserve the existing list verbatim. If its final row has no line break,
    # add a separator before the first new row.
    separator = b""
    if previous not in (b"", BOM_UTF8) and not previous.endswith(b"\n"):
        separator = newline
    staged = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=f".{path.stem.lower()}-", delete=False) as stream:
            staged = Path(stream.name)
            stream.write(previous + separator + newline.join(rows) + newline)
            stream.flush()
            os.fsync(stream.fileno())
        if read_sums(path) != old:
            raise OSError(f"{path.name} changed during the check; drop the files again")
        # Windows rename refuses to replace a file created by another tool.
        if old is None:
            staged.rename(path)
        else:
            staged.replace(path)
    finally:
        if staged is not None:
            staged.unlink(missing_ok=True)
