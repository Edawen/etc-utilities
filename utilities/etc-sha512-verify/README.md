# ETC SHA-512 Verify 0.2.0

ETC SHA-512 Verify is a small Windows utility for creating SHA-512 checksums for files and checking them again later. It displays each checksum and uses a separate `SHA512SUMS.txt` file in each selected file’s folder.

## Run

Extract the ZIP and keep the launcher, `etc_sha512_verify` folder, and `LICENSE` together. The utility requires Windows and Python 3.10 or later with Tkinter (Tcl/Tk). Run `python -m tkinter` to check that Tkinter opens a test window. The utility uses Python’s standard library.

Double-click [`etc-sha512-verify.pyw`](etc-sha512-verify.pyw) if Python is associated with `.pyw` files, or run this command from the utility folder:

```powershell
python .\etc-sha512-verify.pyw
```

## Create or verify checksums

1. Drag one or more files from File Explorer into the window, or choose **Select files…**.
2. Read the result beside each filename.
   - **PASS [added]** means the utility saved a new checksum. Use a known-good file to create a baseline.
   - **PASS [verified]** means the computed checksum matches the saved checksum.
   - **FAIL** means the checksum differs or the utility could not complete the check. Choose **Details** for the reason. A mismatch leaves the saved checksum intact.

Select the same files again to verify them. The utility checks only the selected files. Adding entries requires write access to each selected file’s folder. Select regular files. The utility rejects folders, symbolic links, and the checksum list itself. A checksum created locally establishes a baseline for later checks. To verify a download against its publisher’s copy, use a checksum obtained from a trusted publisher.

See the [user guide](docs/USER_GUIDE.md). The **About** dialog includes the license text.

## Development

From the source package, run `python -m unittest discover -s tests -v`. The source package includes the developer guide and Windows test plan in `docs/`.

## License

[GNU General Public License v3.0 only](LICENSE) (`GPL-3.0-only`).
