# ETC Utilities

**Edward Teach Computing (ETC)**

A public collection of independently maintained utility programs, applications and scripts developed by Edward Teach Computing.

## Utility catalog

- [ETC SHA-512 Verify](utilities/etc-sha512-verify/README.md) (1.0.0) — Windows GUI and command-line utility for creating and verifying file checksums. [Release downloads](https://github.com/Edawen/etc-utilities/releases/tag/etc-sha512-verify-v1.0.0)

## Repository organization

The intended directory structure is:

```text
etc-utilities/
  README.md
  LICENSE
  utilities/
    <utility-name>/
      README.md
      CHANGELOG.md
      TODO.md
      docs/
      tests/
      (source code and dependency files)
  shared/
  docs/
```

Each utility has its own directory and may use any suitable programming language. Shared components belong in `shared/` and repository-wide documentation belongs in `docs/`. Directories will be created as needed.

## Development and documentation

- Use descriptive, lowercase, hyphen-separated utility directory names.
- Maintain independent source code, dependencies, installation and usage instructions, changelogs, and tests as applicable.
- Document source files, modules, functions, methods and non-obvious implementation details.
- Record requirements, design decisions and handoff information where appropriate.
- Keep unrelated utility changes separate when practical.

## Versioning and distribution

Each utility uses independent semantic versioning (MAJOR.MINOR.PATCH), including prerelease identifiers when applicable.

- Git tag: `<utility-name>-v1.0.0`
- Distribution archive: `<utility-name>-v1.0.0.zip`
- Release checksums: SHA-256 and SHA-512.

GitHub releases share a repository-wide listing; release names and tags must identify the corresponding utility. Packages should contain the files and documentation needed to install and use that utility independently. Public releases should contain only material approved for public distribution.

## Security and licensing

Never commit API keys, passwords, access tokens, private keys, credentials, or secret configuration files. Use local excluded configuration or an appropriate secret store. Internal ETC tooling and confidential configuration do not belong in this repository.

Original software in this repository is licensed under the GNU General Public License, version 3 only (`GPL-3.0-only`). See [LICENSE](LICENSE) for the complete license text. Third-party components remain subject to their respective license terms.

---

Copyright © 2026 Edward Teach Computing.
