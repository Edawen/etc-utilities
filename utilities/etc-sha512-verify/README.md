# ETC SHA-512 Verify 1.0.0

ETC SHA-512 Verify is a small Windows utility for creating SHA-512 checksums for files and checking them again later. It displays each checksum and uses a separate `SHA512SUMS.txt` file in each selected file’s folder.

## Install and launch on Windows x64

Run `ETC-SHA512-Verify-v1.0.0-windows-x64-setup.exe` and follow the setup wizard. Setup installs for the current Windows user. Open **ETC SHA-512 Verify** from the Start menu, or double-click `etc-sha512-verify.exe` in the installation folder. The executable includes Python and Tcl/Tk.

To uninstall, open **Settings > Apps > Installed apps**, find **ETC SHA-512 Verify**, and choose **Uninstall**. Checksum manifests saved beside your data files remain available.

## Create or verify checksums

1. Drag one or more files from File Explorer into the window, or choose **Select files…**.
2. Read the result beside each filename.
   - **PASS [added]** means the utility saved a new checksum. Use a known-good file to create a baseline.
   - **PASS [verified]** means the computed checksum matches the saved checksum.
   - **FAIL** means the checksum differs or the utility could not complete the check. Choose **Details** for the reason. A mismatch leaves the saved checksum intact.

Select the same files again to verify them. The utility checks only the selected files. Adding entries requires write access to each selected file’s folder. Select regular files. The utility rejects folders, symbolic links, and the checksum list itself. A checksum created locally establishes a baseline for later checks. To verify a download against its publisher’s copy, use a checksum obtained from a trusted publisher.

See the [user guide](docs/USER_GUIDE.md). The **About** dialog includes the license text.

## Command line

In PowerShell, use the installed executable and pass one or more files. It prints SHA-256 and SHA-512 by default.

```powershell
$verify = "$env:LOCALAPPDATA\Programs\ETC SHA-512 Verify\etc-sha512-verify.exe"
& $verify ".\sample.iso"
& $verify --generate --quiet ".\sample.iso"
& $verify --check ".\sample.iso"
```

Checking is read-only and looks for manifests beside each selected file. See the [command-line user guide](docs/USER_GUIDE.md#command-line) for algorithm selection, short options, and exit codes.

## Development

From the source tree, run `python .\etc-sha512-verify.pyw` with Python 3.10 or later and Tcl/Tk, or double-click the script if Windows associates `.pyw` files with Python. Run `python -m unittest discover -s tests -v` for the automated suite. See the [build instructions](docs/RELEASE_PROCEDURE.md) and [release notes](docs/RELEASE_NOTES.md).

## License

[GNU General Public License v3.0 only](LICENSE) (`GPL-3.0-only`).
