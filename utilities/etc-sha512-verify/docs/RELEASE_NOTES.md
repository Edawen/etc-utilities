# ETC SHA-512 Verify 1.0.0 release candidate

This Windows x64 candidate adds a console interface and a self-contained executable. The setup wizard installs for the current Windows user, creates a Start menu shortcut, and registers the app for uninstall. The candidate is unsigned.

Double-click the executable or use the Start menu shortcut to open the SHA-512 GUI. File selection and drag-and-drop use the existing per-folder `SHA512SUMS.txt` format, including manifests created by v0.2.0.

In PowerShell, supply data filenames to print SHA-256 and SHA-512, or select an algorithm explicitly. Generate mode adds missing baselines and detects file changes during a manifest-lock wait. Check mode is read-only and looks for manifests beside each selected file. Quiet mode keeps failure diagnostics on stderr and omits both digest values from mismatch messages. SHA-1 remains available for legacy checksums.

See the [user guide](USER_GUIDE.md) for installation, CLI examples, and uninstall, and the [release procedure](RELEASE_PROCEDURE.md) for build and checksum verification steps.
