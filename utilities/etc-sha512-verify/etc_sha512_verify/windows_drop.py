# Copyright © 2026 Edward Teach Computing. All rights reserved.
# SPDX-License-Identifier: GPL-3.0-only
# Licensed under GNU GPL version 3 only; see LICENSE.
# Modified 2026-12-10: reorganized from standalone v0.1.4.

"""Native Explorer drag-and-drop integration."""

import ctypes
from ctypes import wintypes

WM_DROPFILES = 0x0233


WM_NCDESTROY = 0x0082


class WindowsDrop:
    """Receive native Explorer drops on the Tk wrapper window."""

    def __init__(self, root, batches):
        """Install the native callback on the Tk window's owning thread."""
        self.batches = batches
        self.shell = ctypes.WinDLL("shell32", use_last_error=True)
        self.controls = ctypes.WinDLL("comctl32", use_last_error=True)
        callback_type = ctypes.WINFUNCTYPE(
            ctypes.c_ssize_t, wintypes.HWND, wintypes.UINT, wintypes.WPARAM,
            wintypes.LPARAM, ctypes.c_size_t, ctypes.c_size_t,
        )
        self.controls.SetWindowSubclass.argtypes = (
            wintypes.HWND, callback_type, ctypes.c_size_t, ctypes.c_size_t,
        )
        self.controls.SetWindowSubclass.restype = wintypes.BOOL
        self.controls.RemoveWindowSubclass.argtypes = (
            wintypes.HWND, callback_type, ctypes.c_size_t,
        )
        self.controls.DefSubclassProc.argtypes = (
            wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM,
        )
        self.controls.DefSubclassProc.restype = ctypes.c_ssize_t
        self.shell.DragAcceptFiles.argtypes = (wintypes.HWND, wintypes.BOOL)
        self.shell.DragAcceptFiles.restype = None
        self.shell.DragQueryFileW.argtypes = (
            wintypes.HANDLE, wintypes.UINT, wintypes.LPWSTR, wintypes.UINT,
        )
        self.shell.DragQueryFileW.restype = wintypes.UINT
        self.shell.DragFinish.argtypes = (wintypes.HANDLE,)
        self.shell.DragFinish.restype = None
        # Register the wrapper and visible child windows. Explorer can land on
        # a native widget such as the results pane inside the wrapper.
        root.update_idletasks()
        widgets = [root]
        for widget in widgets:
            widgets.extend(widget.winfo_children())
        windows = dict.fromkeys(
            [int(root.wm_frame(), 0), *(widget.winfo_id() for widget in widgets)]
        )
        self.callback = callback_type(self.on_message)
        registered = []
        for window in windows:
            if not self.controls.SetWindowSubclass(window, self.callback, 1, 0):
                for installed in registered:
                    self.shell.DragAcceptFiles(installed, False)
                    self.controls.RemoveWindowSubclass(installed, self.callback, 1)
                raise OSError("Could not register the window for file drops")
            self.shell.DragAcceptFiles(window, True)
            registered.append(window)

    def on_message(self, window, message, w_param, l_param, subclass, reference):
        """Copy dropped paths and release the shell's handle before returning."""
        if message == WM_DROPFILES:
            try:
                count = self.shell.DragQueryFileW(w_param, 0xFFFFFFFF, None, 0)
                paths = []
                for index in range(count):
                    length = self.shell.DragQueryFileW(w_param, index, None, 0)
                    buffer = ctypes.create_unicode_buffer(length + 1)
                    if self.shell.DragQueryFileW(w_param, index, buffer, len(buffer)):
                        paths.append(buffer.value)
                if paths:
                    self.batches.put(paths)
            finally:
                self.shell.DragFinish(w_param)
            return 0
        if message == WM_NCDESTROY:
            self.shell.DragAcceptFiles(window, False)
            self.controls.RemoveWindowSubclass(window, self.callback, subclass)
        return self.controls.DefSubclassProc(window, message, w_param, l_param)
