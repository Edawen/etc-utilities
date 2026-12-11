# Release procedure

Review changes, synchronize `etc_sha512_verify/version.py` and `pyproject.toml`, and run the [automated and Windows checks](TEST_PLAN.md).

Run `python tools/build_release.py` from the utility folder. It writes runtime, source, and documentation ZIPs plus `SHA256SUMS.txt` and `SHA512SUMS.txt` to `dist/`. Verify that both manifests cover all three ZIPs and that the packages exclude private identity files and local checksum manifests.

Tag the release commit with the utility name and version, for example `etc-sha512-verify-v0.2.0`. Attach the three ZIPs and both checksum files to the GitHub release for that tag.
