# Checksum CLI development design

This design adds a terminal interface to ETC SHA-512 Verify. The app opens the existing Windows GUI when run without arguments. Options or file paths select the CLI. The GUI retains its SHA-512 workflow, including drag-and-drop, file selection, and automatic baseline creation for selected files without a saved checksum.

Both modes target Windows. The CLI follows Linux command-line conventions for short and long options, standard output, diagnostics, and exit status. Linux runtime support is outside the scope of this utility.

## Command line

```text
etc-sha512-verify [OPTIONS] FILE...
```

| Short | Long | Behavior |
| --- | --- | --- |
| `-g` | `--generate` | Save missing checksums beside each file. Preserve existing records and report a mismatch as a failure. |
| `-c` | `--check` | Verify the selected files against their saved checksums. Missing manifests, missing entries, and mismatches are failures. This mode performs no writes. |
| `-a` | `--algorithm` | Select `sha1`, `sha256`, `sha512`, or `both`. The default `both` means SHA-256 and SHA-512. |
| `-q` | `--quiet` | Suppress digests and other normal output. Send diagnostics to stderr and preserve the exit status. |
| `-h` | `--help` | Print usage and exit. |
| `-V` | `--version` | Print the application version and exit. |
| | `--` | End option parsing so paths can begin with a dash. |

The proposed Linux-style default for file operands is to **print checksums to stdout** without reading or writing manifests. Redirect stdout to save the output under a filename of your choice. This default removes the need for a separate print flag. SHA-1 is opt-in for compatibility with older published checksums. The help text should identify that purpose.

`--generate` and `--check` are mutually exclusive. Require at least one file operand in CLI mode, except for help and version. Treat paths as data files. Preserve argument order and allow a batch to finish checking independent files after an individual failure.

```text
etc-sha512-verify
etc-sha512-verify file.iso
etc-sha512-verify -a sha1 file.iso
etc-sha512-verify -g -q file.iso
etc-sha512-verify --check --algorithm sha512 file.iso
etc-sha512-verify -a sha256 -- "-draft.txt" > checksums.txt
```

## Manifest behavior

Use one manifest per algorithm in each selected file's folder.

| Algorithm | Manifest |
| --- | --- |
| SHA-1 | `SHA1SUMS.txt` |
| SHA-256 | `SHA256SUMS.txt` |
| SHA-512 | `SHA512SUMS.txt` |

Checks are file-first, matching the GUI's selection workflow. Given `--check path/to/file.iso`, the CLI looks beside that file for the selected algorithms' manifests and checks only that file. GNU checksum tools also offer a manifest-first workflow that checks the files listed in the supplied manifest. The file-first interface keeps a targeted check consistent with selecting a file in this utility.

Reuse the existing GNU-style records, manifest locking, and staged writes. Continue to read existing SHA-512 manifests with their current format and filenames. Validate the digest length for each algorithm. Reject folders, symbolic links, and checksum manifests as data operands. Generate mode adds missing baselines, retains an existing match, and leaves an existing mismatch intact. With `both`, report results for each algorithm and return failure if either operation fails.

## Output and exit status

Print labeled digest lines to stdout in a stable, script-friendly format. Keep diagnostic messages on stderr. Quiet mode suppresses stdout for checksum operations and leaves failure messages visible. Use the following exit codes.

| Code | Meaning |
| --- | --- |
| `0` | Every requested operation succeeded, or help or version was printed. |
| `1` | At least one file or checksum operation failed. |
| `2` | Invalid options, conflicting modes, or missing required file operands. |

## Implementation and verification

- Route arguments before importing Tk or the Win32 drop handler in CLI mode. Use Python's standard library and keep the existing GUI entry path intact. On Windows, support invocation through a console-capable Python entry point, such as `python .\etc-sha512-verify.pyw --help`. The installed command or launcher packaging can be finalized during implementation.
- Extend the shared checksum and manifest logic to handle multiple algorithms. Keep the GUI's default SHA-512 call path and existing results. Compute both default digests in one pass over each selected file where practical.
- Test known digest values for all three algorithms, both short and long options, a leading-dash filename, multiple folders, output redirection, quiet success and failure, and exit codes `0`, `1`, and `2`.
- Verify that default printing and explicit checking leave the filesystem unchanged. Check that generation preserves existing records, missing entries fail in check mode, and existing v0.2.0 SHA-512 manifests still work.
- Run the existing unit tests and a Windows GUI smoke test for no-argument startup, drag-and-drop, and the existing add, verify, and mismatch behavior.
