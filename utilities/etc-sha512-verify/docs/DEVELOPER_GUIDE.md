# Developer guide

Use Python 3.10+ and run unittest discovery from the project root. Core modules are separate from Tk and Win32 drop handling. Native integration is Windows-only. Use the internal ETC identity record to regenerate identity.py deliberately; do not publish the JSON. Keep version.py and pyproject.toml synchronized. Document changes in CHANGELOG and maintain tests. See DESIGN and TEST_PLAN.

See the [checksum CLI development design](CLI_DESIGN.md) for the proposed command-line interface and acceptance checks.
