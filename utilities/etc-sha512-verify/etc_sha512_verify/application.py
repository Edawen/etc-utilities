# Copyright © 2026 Edward Teach Computing. All rights reserved.
# SPDX-License-Identifier: GPL-3.0-only
# Licensed under GNU GPL version 3 only; see LICENSE.
# Modified 2026-12-10: reorganized from standalone v0.1.4.

"""Tk interface and background worker coordination."""

from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
from queue import Empty, SimpleQueue
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
from .checksum import check_files
from .manifest import SUMS_NAME
from .windows_drop import WindowsDrop
from .identity import ETC_ORGANIZATION_NAME, ETC_COPYRIGHT_NOTICE
from .version import __version__

FAILURE_RED = "#aa2323"


FAILURE_DARK_RED = "#631414"


def abbreviated_paths(paths):
    """Collapse exact shared directory components while retaining the drive and suffixes."""
    paths = [path.absolute() for path in paths]
    # Compare whole components case-sensitively so distinct Windows directory
    # names are kept when the underlying directory is case-sensitive.
    components = os.path.commonprefix([path.parent.parts for path in paths])
    if len(components) < 2:
        return [str(path) for path in paths]
    shared = Path(*components)
    abbreviation = Path(shared.anchor) / "…"
    return [str(abbreviation / path.relative_to(shared)) for path in paths]


class ChecksumWindow:
    """Display results and route file selections to the background worker."""

    def __init__(self, root):
        """Build the drop window and start polling for drops and results."""
        self.root = root
        self.batches = SimpleQueue()
        self.executor = ThreadPoolExecutor(max_workers=1)
        self.active = None
        self.failures = []
        self.failure_timer = None
        root.title(f"ETC SHA-512 Verify {__version__}")
        root.geometry("720x400")
        root.minsize(550, 240)
        header = ttk.Frame(root, padding=(12, 10))
        header.pack(fill="x")
        ttk.Label(header, text="Drop files here from File Explorer").pack(side="left")
        ttk.Button(header, text="About", command=self.show_about).pack(side="right")
        ttk.Button(header, text="Select files…", command=self.select_files).pack(side="right")
        self.footer = ttk.Frame(root, padding=(12, 4))
        self.footer.pack(side="bottom", fill="x")
        ttk.Label(self.footer, text=ETC_COPYRIGHT_NOTICE).pack(side="left")
        self.failure_notice = tk.Button(
            self.footer, command=self.show_failure_details, relief="flat",
            foreground=FAILURE_RED, activeforeground=FAILURE_RED, font="TkDefaultFont",
        )
        self.status = ttk.Label(
            root, text=f"Uses {SUMS_NAME} in each file’s folder.", padding=(12, 5), wraplength=500,
        )
        self.status.pack(side="top", fill="x")
        frame = ttk.Frame(root, padding=(12, 0, 12, 3))
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
        self.output = tk.Text(frame, wrap="none", state="disabled", font="TkFixedFont")
        self.output.grid(row=0, column=0, sticky="nsew")
        vertical_scroll = ttk.Scrollbar(frame, orient="vertical", command=self.output.yview)
        vertical_scroll.grid(row=0, column=1, sticky="ns")
        horizontal_scroll = ttk.Scrollbar(frame, orient="horizontal", command=self.output.xview)
        horizontal_scroll.grid(row=1, column=0, sticky="ew")
        self.output.configure(
            xscrollcommand=horizontal_scroll.set,
            yscrollcommand=vertical_scroll.set,
        )
        self.output.tag_configure("pass", foreground="#17692c")
        self.output.tag_configure("fail", foreground=FAILURE_RED)
        self.drop = WindowsDrop(root, self.batches)
        self.timer = root.after(75, self.poll)
        root.protocol("WM_DELETE_WINDOW", self.close)

    def show_about(self):
        """Display copyright, warranty notice and the external GPL license."""
        dialog = tk.Toplevel(self.root)
        dialog.title("About ETC SHA-512 Verify")
        dialog.transient(self.root)
        dialog.geometry("680x480")
        ttk.Label(dialog, text=f"ETC SHA-512 Verify {__version__}\n{ETC_COPYRIGHT_NOTICE}\nGNU GPL version 3 only. No warranty. Redistribution is permitted under the GPL.", wraplength=620, padding=12).pack(fill="x")
        details = scrolledtext.ScrolledText(dialog, wrap="word", padx=10, pady=10)
        details.pack(fill="both", expand=True)
        app_root = Path(__file__).resolve().parent.parent
        try:
            license_text = (app_root / "LICENSE").read_text(encoding="utf-8")
        except OSError:
            license_text = "LICENSE is missing. See https://www.gnu.org/licenses/gpl-3.0.html"
        if getattr(sys, "frozen", False):
            notices = app_root / "runtime-notices" / "LICENSE.txt"
            if notices.is_file():
                license_text += "\n\nBundled runtime notices\n\n" + notices.read_text(encoding="utf-8")
        details.insert("1.0", license_text)
        details.configure(state="disabled")
        ttk.Button(dialog, text="Close", command=dialog.destroy).pack(pady=8)

    def select_files(self):
        """Offer the file dialog as another way to supply a batch."""
        paths = filedialog.askopenfilenames(parent=self.root, title="Select files to check")
        if paths:
            self.batches.put(paths)

    def poll(self):
        """Start one batch at a time and render completed results on the GUI thread."""
        if self.active is not None and self.active.done():
            try:
                self.show_results(self.active.result())
            except Exception as error:
                self.status.configure(text=f"Check could not finish: {error}", foreground=FAILURE_RED)
            self.active = None
        if self.active is None:
            try:
                paths = self.batches.get_nowait()
            except Empty:
                pass
            else:
                self.status.configure(text=f"Checking {len(paths)} file(s)…", foreground="")
                self.active = self.executor.submit(check_files, paths)
        self.timer = self.root.after(75, self.poll)

    def show_results(self, results):
        """Append one row per file and surface failures outside the scrollable results."""
        paths = abbreviated_paths([result.path for result in results])
        self.output.configure(state="normal")
        for result, path in zip(results, paths):
            self.output.insert("end", f"{result.status} {result.digest}", result.status.lower())
            self.output.insert("end", f"  {path}  [{result.detail}]\n", ())
        self.output.configure(state="disabled")
        self.output.see("end")
        self.output.xview_moveto(0)
        self.report_failures([result for result in results if result.status == "FAIL"])

    def report_failures(self, failures):
        """Show the first reason and a link to all failures from the current drop."""
        self.stop_failure_pulse()
        self.failures = failures
        if not failures:
            self.failure_notice.pack_forget()
            self.status.configure(text="Ready. Results show whether each checksum was added or verified.", foreground="")
            return

        first_reason = failures[0].detail
        if first_reason.startswith("expected "):
            first_reason = "SHA-512 digest mismatch."
        self.status.configure(text=f"FAIL: {first_reason}", foreground=FAILURE_RED)
        count = "1 failure" if len(failures) == 1 else f"{len(failures)} failures"
        self.failure_notice.configure(text=f"{count} · Details")
        self.failure_notice.pack(side="right")
        self.pulse_failure_notice(6)

    def pulse_failure_notice(self, remaining):
        """Briefly alternate red shades, then leave the notice steadily visible."""
        color = FAILURE_DARK_RED if remaining % 2 else FAILURE_RED
        self.failure_notice.configure(foreground=color)
        self.failure_timer = None
        if remaining:
            self.failure_timer = self.root.after(450, self.pulse_failure_notice, remaining - 1)

    def stop_failure_pulse(self):
        """Cancel a pending color change when the notice is replaced or closed."""
        if self.failure_timer is not None:
            self.root.after_cancel(self.failure_timer)
            self.failure_timer = None

    def show_failure_details(self):
        """Open readable, scrollable failure reasons with their full filenames."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Verification failures")
        dialog.transient(self.root)
        dialog.geometry("620x280")
        details = scrolledtext.ScrolledText(dialog, wrap="word", padx=12, pady=10)
        details.pack(fill="both", expand=True)
        for result in self.failures:
            details.insert("end", f"{result.detail}\n{result.path}\n\n")
        details.configure(state="disabled")

    def close(self):
        """Stop polling and let an active checksum write finish safely."""
        self.root.after_cancel(self.timer)
        self.stop_failure_pulse()
        self.executor.shutdown(wait=False, cancel_futures=True)
        self.root.destroy()


def main():
    """Launch the Windows application using standard Python and Tk."""
    if sys.platform != "win32":
        raise SystemExit("ETC SHA-512 Verify requires Windows.")
    root = tk.Tk()
    try:
        ChecksumWindow(root)
    except (OSError, ValueError) as error:
        root.withdraw()
        messagebox.showerror("ETC SHA-512 Verify", str(error), parent=root)
        root.destroy()
        return
    root.mainloop()
