# Changelog

## 1.0.0 (release candidate)

- Added a Windows CLI for printing, generating, and checking SHA-256 and SHA-512 checksums, with explicit SHA-1 selection for legacy use.
- Added read-only file-first checks, quiet diagnostics, and scriptable exit codes. Generation revalidates files under the manifest lock before saving a baseline.
- Preserved no-argument GUI launch and v0.2.0 SHA-512 manifest compatibility.
- Added a self-contained Windows x64 executable and per-user installer with a Start menu shortcut and uninstall support.

## 0.2.0 — 2026-12-10
- Split standalone v0.1.4 into documented modules and thin launcher.
- External GPL v3 license; About dialog with license text.
- Public identity constants replace optional runtime identity override.
- Added tests, documentation and release tooling.
- Preserved checksum behavior and Windows drag-and-drop.

## 0.1.4
- Imported standalone baseline; earlier history was not supplied.
