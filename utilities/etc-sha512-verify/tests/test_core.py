# Copyright © 2026 Edward Teach Computing. All rights reserved.
# SPDX-License-Identifier: GPL-3.0-only
# Licensed under GNU GPL version 3 only; see LICENSE.
# Modified 2026-12-10: reorganized from standalone v0.1.4.

"""Regression tests for platform-independent checksum behavior."""
import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from contextlib import nullcontext
from etc_sha512_verify.checksum import hash_file, check_files, CheckResult
from etc_sha512_verify.manifest import parse_sums, append_sums

ALGORITHMS = ("sha1", "sha256", "sha512")

class CoreTests(unittest.TestCase):
    """Exercise manifest and hashing behavior without native Windows calls."""

    def test_hash_algorithms_in_one_pass(self):
        """Compare all algorithms against the known bytes and count opens."""
        from etc_sha512_verify.checksum import hash_file_digests

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data.txt"
            path.write_bytes(b"abc")
            with patch.object(Path, "open", autospec=True, side_effect=Path.open) as opened:
                actual = hash_file_digests(path, ALGORITHMS)
            opened.assert_called_once_with(path, "rb")
            self.assertEqual(actual, {name: hashlib.new(name, b"abc").hexdigest()
                                      for name in ALGORITHMS})

    def test_manifest_algorithms(self):
        """Preserve the original bytes and enforce each algorithm's digest length."""
        with tempfile.TemporaryDirectory() as directory:
            for name, length in zip(ALGORITHMS, (40, 64, 128)):
                with self.subTest(algorithm=name):
                    path = Path(directory) / f"{name.upper()}SUMS.txt"
                    old = f"{'A' * length} *old.txt\r\n".encode()
                    path.write_bytes(old)
                    new = CheckResult(path.parent / "new.txt", "PASS", "b" * length)
                    append_sums(path, old, [new])
                    self.assertEqual(path.read_bytes(), old + f"{new.digest} *new.txt\r\n".encode())
                    self.assertEqual(parse_sums(path.read_bytes(), name),
                                     {"old.txt": "a" * length, "new.txt": new.digest})
                    with self.assertRaises(ValueError):
                        parse_sums(f"{'a' * (length - 1)} *old.txt".encode(), name)

    def test_hash(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'a'; p.write_bytes(b'abc')
            self.assertEqual(hash_file(p), hashlib.sha512(b'abc').hexdigest())

    def test_parse(self):
        digest = 'a' * 128
        self.assertEqual(parse_sums(f'{digest} *a.txt\r\n'.encode()), {'a.txt': digest})

    def test_invalid(self):
        with self.assertRaises(ValueError):
            parse_sums(b'bad')

    def test_duplicate(self):
        row = ('a' * 128 + ' *a.txt\n').encode()
        with self.assertRaises(ValueError):
            parse_sums(row + row)

    def test_append_preserves_bytes(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'SHA512SUMS.txt'
            old = ('a' * 128 + ' *old.txt').encode(); p.write_bytes(old)
            append_sums(p, old, [CheckResult(Path(d)/'new.txt', 'PASS', 'b'*128)])
            self.assertEqual(p.read_bytes(), old + b'\n' + ('b'*128+' *new.txt\n').encode())

    def test_enroll(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'a.txt'; p.write_bytes(b'abc')
            with patch('etc_sha512_verify.checksum.folder_lock', return_value=nullcontext()):
                result = check_files([p])[0]
            self.assertEqual((result.status, result.detail), ('PASS', 'added'))
            self.assertIn('a.txt', parse_sums((p.parent/'SHA512SUMS.txt').read_bytes()))

    def test_manifest_self_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'SHA512SUMS.txt'; p.touch()
            self.assertEqual(check_files([p])[0].status, 'FAIL')

    def test_verify_and_mismatch(self):
        # Windows path matching is intentionally native; mock only that lookup here.
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'a.txt'; p.write_bytes(b'abc')
            with patch('etc_sha512_verify.checksum.folder_lock', return_value=nullcontext()), patch('etc_sha512_verify.checksum.expected_digest', return_value=hashlib.sha512(b'abc').hexdigest()):
                self.assertEqual(check_files([p])[0].detail, 'verified')
                p.write_bytes(b'changed')
                self.assertEqual(check_files([p])[0].status, 'FAIL')
