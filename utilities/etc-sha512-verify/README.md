# ETC SHA-512 Verify

ETC SHA-512 Verify is a small Windows utility for creating SHA-512 checksums for files and checking them again later. It displays each computed checksum and saves new checksums in a `SHA512SUMS.txt` file beside the selected files.

## Run

Use Windows with Python 3.10 or later and Tkinter (Tcl/Tk). Run `python -m tkinter` to check that Tkinter opens a test window. The utility uses Python’s standard library.

Double-click [`etc-sha512-verify.pyw`](etc-sha512-verify.pyw) if Python is associated with `.pyw` files, or run this command from the utility folder:

```powershell
python .\etc-sha512-verify.pyw
```

## Create or verify checksums

1. Drag one or more files from File Explorer into the window, or choose **Select files…**.
2. Read the result beside each filename.
   - **PASS [added]** means the utility saved a new checksum. Select a known-good file when creating its baseline.
   - **PASS [verified]** means the computed checksum matches the saved checksum.
   - **FAIL** means the checksum differs or the utility could not complete the check. Choose **Details** for the reason. A mismatch leaves the saved checksum intact.

Select the same files again whenever you want to verify them. Only the selected files are checked. Each folder has its own `SHA512SUMS.txt`, and adding entries requires write access to that folder. Select regular files. The utility rejects folders, symbolic links and the checksum list itself.

## License

[GNU General Public License v3.0 only](LICENSE) (`GPL-3.0-only`).
