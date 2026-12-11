# Copyright © 2026 Edward Teach Computing. All rights reserved.
# SPDX-License-Identifier: GPL-3.0-only
# Licensed under GNU GPL version 3 only; see LICENSE.
# Modified 2026-12-10: reorganized from standalone v0.1.4.

"""Native Windows mutex for cooperating instances."""

from contextlib import contextmanager
import ctypes
from ctypes import wintypes
import hashlib
import os
from .manifest import SUMS_NAME

@contextmanager
def folder_lock(path):
    """Serialize read-update operations by instances of this Windows application."""
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateMutexW.argtypes = (wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR)
    kernel.CreateMutexW.restype = wintypes.HANDLE
    kernel.WaitForSingleObject.argtypes = (wintypes.HANDLE, wintypes.DWORD)
    kernel.WaitForSingleObject.restype = wintypes.DWORD
    kernel.ReleaseMutex.argtypes = (wintypes.HANDLE,)
    kernel.CloseHandle.argtypes = (wintypes.HANDLE,)
    key = hashlib.sha256(os.path.normcase(str(path)).encode("utf-8")).hexdigest()
    handle = kernel.CreateMutexW(None, False, f"Local\\ETC_SHA512_{key}")
    if not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        result = kernel.WaitForSingleObject(handle, 15_000)
        if result == 258:
            raise TimeoutError(f"Another application instance is using {SUMS_NAME}; try again")
        if result not in (0, 128):  # Signaled or abandoned by a closed process.
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            yield
        finally:
            kernel.ReleaseMutex(handle)
    finally:
        kernel.CloseHandle(handle)
