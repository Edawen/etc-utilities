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

class CoreTests(unittest.TestCase):
    """Exercise manifest and hashing behavior without native Windows calls."""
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
