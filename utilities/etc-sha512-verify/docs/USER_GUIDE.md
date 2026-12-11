# User guide

## Install and uninstall

Run `ETC-SHA512-Verify-v1.0.0-windows-x64-setup.exe`. The installer defaults to `%LOCALAPPDATA%\Programs\ETC SHA-512 Verify` and creates a Start menu shortcut for the current user. The executable includes its Python and Tcl/Tk runtime.

To remove the app, use **Settings > Apps > Installed apps > ETC SHA-512 Verify > Uninstall**. Uninstall removes the application and shortcut. Manifests saved beside your data files stay in place.

## Graphical interface

Open **ETC SHA-512 Verify** from the Start menu or double-click `etc-sha512-verify.exe`. Drop regular files or choose **Select files**. **PASS [verified]** matches an existing record. **PASS [added]** creates a baseline. **FAIL** indicates a mismatch or operational failure. Use **Details** for failure reasons. Manifests are written beside selected files, and adding entries requires write access. **About** displays the bundled GPL v3 license.

## Command line

In PowerShell, set `$verify` to the installed executable. Adjust the path if you changed the installation folder. Running the executable without arguments opens the graphical interface.

```powershell
$verify = "$env:LOCALAPPDATA\Programs\ETC SHA-512 Verify\etc-sha512-verify.exe"
& $verify ".\sample.iso"
& $verify -g -q ".\sample.iso"
& $verify --check --algorithm sha512 ".\sample.iso"
& $verify -a sha1 ".\sample.iso"
& $verify -a sha256 -- "-draft.txt" > checksums.txt
```

| Options | Behavior |
| --- | --- |
| `-g`, `--generate` | Save missing checksums. Keep existing records and report mismatches. |
| `-c`, `--check` | Check each selected data file against its saved checksums. This mode is read-only. Missing manifests, missing entries, and mismatches count as failures. |
| `-a`, `--algorithm` | Choose `sha1`, `sha256`, `sha512`, or `both`. The default `both` selects SHA-256 and SHA-512. Use SHA-1 for legacy checksums. |
| `-q`, `--quiet` | Suppress digest lines and omit the expected and computed digests from mismatch diagnostics. Errors still go to stderr. |
| `-h`, `--help` | Show usage. |
| `-V`, `--version` | Show the application version. |
| `--` | Treat all following arguments as filenames, including names that start with a dash. |

With file operands alone, the CLI prints each digest to stdout as the algorithm label, a space, the hexadecimal digest, two spaces, and the supplied filename. Printing skips manifest access. For generation and checking, select regular data files as operands. Each algorithm uses a separate manifest beside the file, named `SHA1SUMS.txt`, `SHA256SUMS.txt`, or `SHA512SUMS.txt`. Use `--algorithm sha512` to check a file against an existing v0.2.0 SHA-512 manifest. The two modes are mutually exclusive.

PowerShell exposes the exit code through `$LASTEXITCODE`. Code `0` means success, `1` means at least one operation failed, and `2` means invalid usage. A failed operand does not stop the CLI from processing later files.
