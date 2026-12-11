# Build and verify a Windows x64 candidate

Use Windows x64 with x64 CPython 3.10 or later, its Tcl/Tk component, and Inno Setup 6.3 or later. From the utility source directory, create an isolated build environment and run the build.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install PyInstaller==6.22.3
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe tools\build_release.py
```

If Inno Setup is installed outside its standard locations and `ISCC.exe` is absent from PATH, pass `--iscc 'C:\path\to\ISCC.exe'`. The build reads the version from `etc_sha512_verify/version.py`. Keep `pyproject.toml`, the changelog, and release notes in sync when updating it.

PyInstaller uses `tools/windows-x64.spec` to build a single console-capable executable with Python, Tcl/Tk, the application icon, and the license shown in About. The bootloader requests early hiding for a console it owns. `installer/windows-x64.iss` uses the same ICO under `assets/` and builds a per-user installer. The script stages build outputs in a temporary folder before copying them to `dist/`.

For version 1.0.0, the release set contains the following files.

- `ETC-SHA512-Verify-v1.0.0-windows-x64-setup.exe`
- `ETC-SHA512-Verify-v1.0.0-source.zip`
- `ETC-SHA512-Verify-v1.0.0-docs.zip`
- `SHA256SUMS.txt` and `SHA512SUMS.txt`, each covering the installer and both ZIPs

The standalone build for local testing is at `dist/standalone/etc-sha512-verify.exe`. The candidate is unsigned. Archives use project-file allowlists that omit the private identity JSON, local manifests, caches, and build outputs.

Compare each line in both checksum manifests against PowerShell's `Get-FileHash -Algorithm SHA256` or `Get-FileHash -Algorithm SHA512`, respectively. Open both ZIPs and verify the source archive contains the ICO, build scripts and installer configuration. Follow the [Windows test plan](TEST_PLAN.md), including installation and uninstall on a clean Windows x64 environment when available. Keep the candidate local until publication is approved.
