# Copyright © 2026 Edward Teach Computing. All rights reserved.
# SPDX-License-Identifier: GPL-3.0-only

"""Parse and execute Windows checksum commands without loading the GUI."""

import argparse
from pathlib import Path
import sys

from .checksum import ChecksumMismatch, hash_file_snapshot, process_digest, resolve_data_file
from .manifest import ALGORITHM_LABELS, SUMS_NAMES
from .version import __version__


def main(argv):
    """Process file operands in order and return the checksum command status."""
    parser = argparse.ArgumentParser(
        prog="etc-sha512-verify", allow_abbrev=False,
        description="Print, save or verify checksums for selected files.",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("-g", "--generate", action="store_true",
                      help="save missing checksums beside each file")
    mode.add_argument("-c", "--check", action="store_true",
                      help="verify each file against its saved checksums without writing")
    parser.add_argument("-a", "--algorithm", choices=(*ALGORITHM_LABELS, "both"), default="both",
                        help="select a digest (default: both, SHA-256 and SHA-512; SHA-1 is for legacy checksums)")
    parser.add_argument("-q", "--quiet", action="store_true", help="suppress successful checksum output")
    parser.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("files", metavar="FILE", nargs="*", help="regular data files")
    # parse_intermixed_args reparses positionals. Keep literal operands out of
    # both parsing passes so a filename after -- always stays a filename.
    boundary = argv.index("--") if "--" in argv else len(argv)
    options = parser.parse_intermixed_args(argv[:boundary])
    files = options.files + list(argv[boundary + 1:])
    if not files:
        parser.error("at least one FILE is required")
    algorithms = ("sha256", "sha512") if options.algorithm == "both" else (options.algorithm,)
    manifest_names = {name.casefold() for name in SUMS_NAMES.values()}

    status = 0
    for operand in files:
        try:
            path = resolve_data_file(Path(operand))
            if path.name.casefold() in manifest_names:
                raise ValueError("a checksum manifest cannot be used as a data file")
            digests, signature = hash_file_snapshot(path, algorithms)
        except (OSError, ValueError, RuntimeError) as error:
            print(f"{operand}: {error}", file=sys.stderr)
            status = 1
            continue
        for algorithm, digest in digests.items():
            label = ALGORITHM_LABELS[algorithm]
            try:
                if options.generate or options.check:
                    process_digest(
                        path, algorithm, digest,
                        generation_signature=signature if options.generate else None,
                    )
            except (OSError, ValueError) as error:
                detail = str(error)
                if isinstance(error, ChecksumMismatch) and not options.quiet:
                    detail += f" (expected {error.expected}, got {error.actual})"
                print(f"{operand} [{label}]: {detail}", file=sys.stderr)
                status = 1
                continue
            if not options.quiet:
                print(f"{label} {digest}  {operand}")
    return status
