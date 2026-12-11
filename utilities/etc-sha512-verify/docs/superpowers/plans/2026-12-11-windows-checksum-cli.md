# Windows checksum CLI implementation plan

> Use superpowers:executing-plans when implementation is authorized. The steps below use checkboxes to track progress.

**Goal.** Add a Windows command-line mode for printing, generating, and checking SHA-1, SHA-256, and SHA-512 checksums alongside the existing GUI.

**Architecture.** The launcher dispatches to the GUI with no arguments and to a standard-library CLI parser when given arguments. Both paths share the checksum and manifest code. The GUI continues to use its existing SHA-512 mode and result presentation.

**Stack.** Windows, Python 3.10 or later, `argparse`, `hashlib`, and the existing `unittest` suite.

**Design.** [CLI development design](../../CLI_DESIGN.md)

Paths in this plan are relative to `utilities/etc-sha512-verify/`.

## 1. Share hashing and manifest rules

**Files.** `etc_sha512_verify/checksum.py`, `etc_sha512_verify/manifest.py`, `tests/test_core.py`.

- [x] Run `python -m unittest discover -s tests -v` to record the eight existing test results before editing code.
- [x] Add tests for SHA-1, SHA-256, and SHA-512 using known digests for the same fixture. Assert that a SHA-256 plus SHA-512 request opens the file for hashing once. Extend manifest tests to cover all three digest lengths, reject an incorrect length, and verify that adding an entry preserves existing bytes.
- [x] Build the shared hashing operation around `hash_file_digests(path, algorithms)` returning a mapping of algorithm names to hex digests. Keep `hash_file(path)`, `check_files(selections)`, and the default SHA-512 manifest parser behavior available to the GUI and existing callers.
- [x] Give each supported algorithm its own digest length and manifest filename. Reuse the existing filename matching, mutex, staged writes, and detection of files that change during hashing.
- [x] Run the core suite. The new tests and existing SHA-512 tests must pass.

## 2. Implement and test CLI operations

**Files.** New `etc_sha512_verify/cli.py` and `tests/test_cli.py`. Extend `etc_sha512_verify/checksum.py` as needed to share file selection and manifest operations.

- [x] Add tests for a bare file argument, short and long flags, filenames after `--`, files from multiple folders, and mixed success and failure in one batch. Cover three different failures in check mode: missing manifest, missing record, and mismatch.
- [x] Implement `cli.main(argv)` with three modes. Bare file operands print digests without accessing manifests. `--generate` saves missing entries to the selected algorithms' per-folder manifests and reports a conflicting entry without replacing it. `--check` reads the same manifests and checks only the selected files without writing.
- [x] Emit one labeled digest line per successful file and algorithm, in input order with SHA-256 before SHA-512 when both are used. Send file and algorithm diagnostics to stderr. Make `--quiet` suppress checksum output while keeping diagnostics and exit status.
- [x] Define and test exit status 0 for success, 1 for an operation failure, and 2 for invalid usage. Cover missing file operands, an unknown algorithm, conflicting modes, and help and version commands. Verify that print mode succeeds even with an unrelated malformed manifest and that a failed check creates or changes no files.
- [x] Run the full unittest suite and confirm the CLI tests cover both stdout and stderr.

## 3. Connect the launcher and verify the Windows experience

**Files.** `etc-sha512-verify.pyw`, `README.md`, `docs/USER_GUIDE.md`, and `docs/TEST_PLAN.md`. Leave `application.py` on its existing GUI path.

- [x] Route no arguments to the existing GUI. Route all arguments to the CLI before importing Tk or the native drop handler. Propagate the CLI's exit status to the terminal.
- [x] Test the actual process entry point with `python .\etc-sha512-verify.pyw --help`, a file operand, `--version`, and `--check --quiet`. In PowerShell, redirect a checksum to a file and verify stdout, stderr, and the process exit code. A console-capable Python invocation provides terminal output from the existing launcher.
- [x] Add user-facing CLI examples for printing, checking, generating quietly, and selecting SHA-1 for legacy checks. Preserve the GUI setup and usage instructions.
- [ ] Run `python -m unittest discover -s tests -v` on Windows. Smoke-test no-argument GUI startup, file selection, native file drop, baseline creation, verification, and mismatch reporting against a v0.2.0-style manifest.
- [x] Review the code and documentation diff. Confirm that a CLI run can create or check its own manifests while the GUI continues reading the existing `SHA512SUMS.txt` format.

This plan covers implementation and verification. Any version change or release gets its own authorization.

## Local verification

The eight baseline tests and all 17 final tests passed on Windows 11. The PowerShell launcher checks passed for help, version, redirection, generation, checking, quiet output and exit codes 0, 1 and 2. The no-argument launcher opened a window and closed normally. The selection callback enrolled a file with a supplied dialog result. Native WM_DROPFILES messages exercised a matching v0.2.0-style manifest and a mismatch while preserving the manifest bytes. Interactive completion of the native picker and a physical File Explorer drag remain unverified.
