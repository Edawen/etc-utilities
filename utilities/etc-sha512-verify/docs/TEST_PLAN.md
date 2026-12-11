# Test plan

Automated tests exercise hashing, manifest parsing, preservation, rejection and verification with mocked platform locking. On Windows, manually test Explorer drops on all controls, manual selection, multiple folders, repeat verification, modified files, Unicode filenames, malformed manifests, concurrent instances, locked files, About dialog and close during active hashing. Test Windows 10 and 11 before publishing. Linux tests cannot validate native Win32 integration.

## Windows CLI

Run `python -m unittest discover -s tests -v` on Windows. The CLI tests exercise stdout, stderr, exit codes, read-only checks, legacy manifests, and generation with the native mutex.

From PowerShell, run the launcher without arguments and confirm the GUI opens. Select a temporary file, confirm its baseline is added, then verify it through a native Explorer drop. Change the file and confirm the GUI reports a mismatch and keeps the original manifest. Repeat verification with an existing v0.2.0-style manifest.

Run the launcher with `--help`, `--version`, and a file operand redirected with `>`. Confirm that the redirected file has SHA-256 followed by SHA-512. Generate with `-g -q`, then use `--check --quiet` on matching and modified inputs. Check both output streams and `$LASTEXITCODE`, and confirm the check leaves all manifests intact. Run `--check` without a file to confirm usage diagnostics and exit code `2`.

## Installed Windows x64 candidate

On an available clean Windows x64 system without Python, run setup and launch from the Start menu shortcut. Open About and confirm the bundled GNU GPL v3 text displays. Repeat the CLI scenarios with the installed executable. Quiet mismatches should include the path, algorithm, and mismatch diagnostic on stderr with empty stdout and both digest values omitted. Verify the normal mismatch diagnostic still includes the saved and computed digests.

Uninstall from Windows Settings and confirm the app, shortcut, and uninstall registration are removed and the test data and manifests remain. Record the Windows version and any checks performed on a development machine instead of a clean system.
