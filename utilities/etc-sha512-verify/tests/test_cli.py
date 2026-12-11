# Copyright © 2026 Edward Teach Computing. All rights reserved.
# SPDX-License-Identifier: GPL-3.0-only

"""Exercise the CLI's streams, exit codes and Windows manifest operations."""

from contextlib import redirect_stderr, redirect_stdout
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import os
from pathlib import Path
import tempfile
from threading import Event
import unittest
from unittest.mock import patch

from etc_sha512_verify.cli import main
from etc_sha512_verify.version import __version__
from etc_sha512_verify.windows_lock import folder_lock


class CliTests(unittest.TestCase):
    """Use temporary fixtures and real per-folder manifests."""

    def setUp(self):
        """Create an isolated folder and a known data file."""
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name)
        self.file = self.folder / "sample.txt"
        self.file.write_bytes(b"abc")

    def invoke(self, *args):
        """Capture both streams and normalize argparse exits to status codes."""
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                status = main([str(arg) for arg in args])
            except SystemExit as exit:
                status = exit.code
        return status, out.getvalue(), err.getvalue()

    def snapshot(self):
        """Capture filenames, contents and write times to detect changes."""
        return {path: (path.read_bytes(), path.stat().st_mtime_ns)
                for path in self.folder.iterdir() if path.is_file()}

    def test_default_print_ignores_manifests(self):
        """Print both digests in order without reading or updating manifests."""
        (self.folder / "SHA512SUMS.txt").write_bytes(b"malformed")
        before = self.snapshot()
        with patch("etc_sha512_verify.checksum.read_sums", side_effect=AssertionError):
            status, out, err = self.invoke(self.file)
        self.assertEqual((status, err), (0, ""))
        self.assertEqual(out.splitlines(), [
            f"SHA-256 {hashlib.sha256(b'abc').hexdigest()}  {self.file}",
            f"SHA-512 {hashlib.sha512(b'abc').hexdigest()}  {self.file}",
        ])
        self.assertEqual(self.snapshot(), before)

    def test_dash_operand_and_legacy_algorithm(self):
        """Accept a leading dash once option parsing ends."""
        file = self.folder / "-draft.txt"
        file.write_bytes(b"abc")
        original = os.getcwd()
        try:
            os.chdir(self.folder)
            result = self.invoke("-a", "sha1", "--", file.name)
        finally:
            os.chdir(original)
        self.assertEqual(result, (0, f"SHA-1 {hashlib.sha1(b'abc').hexdigest()}  -draft.txt\n", ""))

    def test_generate_and_check_multiple_folders(self):
        """Use the native lock and continue after a failed operand."""
        other = self.folder / "other" / "file.txt"
        other.parent.mkdir()
        other.write_bytes(b"second")
        missing = self.folder / "missing.txt"
        status, out, err = self.invoke("--generate", other, missing, self.file)
        self.assertEqual(status, 1)
        self.assertIn(str(missing), err)
        self.assertEqual([line.split("  ", 1)[1] for line in out.splitlines()],
                         [str(other), str(other), str(self.file), str(self.file)])
        for folder in (other.parent, self.folder):
            self.assertTrue((folder / "SHA256SUMS.txt").is_file())
            self.assertTrue((folder / "SHA512SUMS.txt").is_file())
        self.assertEqual(self.invoke(other, "-c", "--quiet", self.file), (0, "", ""))

    def test_check_failures_are_read_only(self):
        """Report missing manifests, missing entries and mismatches separately."""
        manifest = self.folder / "SHA512SUMS.txt"
        for data, diagnostic in (
            (None, "manifest is missing"),
            (f"{'a' * 128} *other.txt\r\n".encode(), "no saved entry"),
            (f"{'a' * 128} *{self.file.name}\r\n".encode(), "mismatch"),
        ):
            with self.subTest(diagnostic=diagnostic):
                if data is not None:
                    manifest.write_bytes(data)
                before = self.snapshot()
                status, out, err = self.invoke("--check", "--algorithm", "sha512", "-q", self.file)
                self.assertEqual((status, out), (1, ""))
                self.assertIn(diagnostic, err)
                self.assertIn("SHA-512", err)
                self.assertEqual(self.snapshot(), before)

    def test_legacy_manifest_and_generation_preservation(self):
        """Verify legacy GNU rows and preserve both matching and conflicting records."""
        manifest = self.folder / "SHA512SUMS.txt"
        digest = hashlib.sha512(b"abc").hexdigest().upper()
        manifest.write_bytes(f"\ufeff{digest}  {self.file.name}\r\n{digest} *old.txt".encode())
        original = manifest.read_bytes()
        self.assertEqual(self.invoke("-c", "-a", "sha512", "-q", self.file), (0, "", ""))
        self.assertEqual(self.invoke("-g", "-a", "sha512", "-q", self.file), (0, "", ""))
        self.assertEqual(manifest.read_bytes(), original)
        self.file.write_bytes(b"changed")
        status, out, err = self.invoke("-g", "-q", self.file)
        self.assertEqual((status, out), (1, ""))
        self.assertIn("mismatch", err)
        self.assertEqual(manifest.read_bytes(), original)
        self.assertTrue((self.folder / "SHA256SUMS.txt").is_file())

    def test_generate_rejects_file_changed_while_manifest_is_locked(self):
        """Change the input after hashing while a competing writer holds the lock."""
        manifest = self.folder / "SHA256SUMS.txt"
        original = f"{'a' * 64} *other.txt\r\n".encode()
        manifest.write_bytes(original)
        lock_requested = Event()

        def signal_lock_request(path):
            """Signal that generation finished hashing and is requesting its lock."""
            if path == manifest:
                lock_requested.set()
            return folder_lock(path)

        with patch("etc_sha512_verify.checksum.folder_lock", side_effect=signal_lock_request):
            with ThreadPoolExecutor(max_workers=1) as worker:
                with folder_lock(manifest):
                    result = worker.submit(self.invoke, "--generate", self.file)
                    self.assertTrue(lock_requested.wait(timeout=5))
                    self.file.write_bytes(b"changed after hashing")
                status, out, err = result.result(timeout=5)

        self.assertEqual((status, out), (1, ""))
        self.assertIn(str(self.file), err)
        self.assertIn("changed", err)
        self.assertEqual(manifest.read_bytes(), original)
        self.assertFalse((self.folder / "SHA512SUMS.txt").exists())

    def test_quiet_mismatches_hide_both_digests(self):
        """Keep the mismatch diagnostic while hiding both digests only in quiet mode."""
        manifest = self.folder / "SHA512SUMS.txt"
        expected = hashlib.sha512(b"original").hexdigest()
        actual = hashlib.sha512(self.file.read_bytes()).hexdigest()
        manifest.write_text(f"{expected} *{self.file.name}\n", encoding="utf-8")
        before = self.snapshot()
        for mode in ("--check", "--generate"):
            for quiet in (False, True):
                with self.subTest(mode=mode, quiet=quiet):
                    flags = ["--quiet"] if quiet else []
                    status, out, err = self.invoke(mode, "-a", "sha512", *flags, self.file)
                    self.assertEqual((status, out), (1, ""))
                    for text in (str(self.file), "SHA-512", "mismatch"):
                        self.assertIn(text, err)
                    for digest in (expected, actual):
                        if quiet:
                            self.assertNotIn(digest, err)
                        else:
                            self.assertIn(digest, err)
                    self.assertEqual(self.snapshot(), before)

    def test_reject_non_data_operands(self):
        """Reject folders and all built-in manifest names as data."""
        manifest = self.folder / "sha1sums.txt"
        manifest.touch()
        status, out, err = self.invoke(self.folder, manifest)
        self.assertEqual((status, out), (1, ""))
        self.assertIn("regular file", err)
        self.assertIn("checksum manifest", err)

    def test_usage_help_and_version(self):
        """Return status two for invalid usage and zero for information flags."""
        for args in ((), ("-g",), ("--alg", "sha512", self.file),
                     ("-a", "md5", self.file), ("-g", "-c", self.file)):
            with self.subTest(args=args):
                status, out, err = self.invoke(*args)
                self.assertEqual((status, out), (2, ""))
                self.assertIn("usage:", err)
        for flag in ("-h", "--help", "-V", "--version"):
            status, out, err = self.invoke(flag)
            self.assertEqual((status, err), (0, ""))
            self.assertIn(__version__ if "V" in flag or "version" in flag else "legacy", out)
