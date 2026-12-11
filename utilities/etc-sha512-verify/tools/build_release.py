# Copyright © 2026 Edward Teach Computing. All rights reserved.
# SPDX-License-Identifier: GPL-3.0-only

"""Build the Windows installer, allowlisted ZIPs and release checksums."""

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
from sysconfig import get_platform
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from etc_sha512_verify.version import __version__

RELEASE_NAME = f"ETC-SHA512-Verify-v{__version__}"


def find_iscc():
    """Look for the Inno compiler on PATH and in standard installation folders."""
    command = shutil.which("ISCC.exe")
    if command:
        return Path(command)
    for variable in ("LOCALAPPDATA", "ProgramFiles(x86)", "ProgramFiles"):
        directory = os.environ.get(variable)
        if directory:
            root = Path(directory)
            if variable == "LOCALAPPDATA":
                root /= "Programs"
            candidate = root / "Inno Setup 6" / "ISCC.exe"
            if candidate.is_file():
                return candidate
    return None


def build_archives(output):
    """Package known project inputs and verify both completed ZIPs."""
    docs = [ROOT / name for name in ("LICENSE", "README.md", "CHANGELOG.md", "TODO.md")]
    docs += sorted((ROOT / "docs").glob("*.md"))
    source = docs + [ROOT / name for name in (
        ".gitignore", "pyproject.toml", "etc-sha512-verify.pyw",
        "assets/etc-sha512-verify.ico", "installer/windows-x64.iss", "tools/windows-x64.spec",
    )]
    for folder in ("etc_sha512_verify", "tests", "tools"):
        source.extend(sorted((ROOT / folder).glob("*.py")))
    archives = []
    for suffix, files in (("source", source), ("docs", docs)):
        path = output / f"{RELEASE_NAME}-{suffix}.zip"
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
            for entry in files:
                archive.write(entry, entry.relative_to(ROOT))
        with zipfile.ZipFile(path) as archive:
            if archive.testzip() is not None:
                raise ValueError(f"Corrupt ZIP archive: {path}")
        archives.append(path)
    return archives


def write_checksums(output, files):
    """Write GNU-style SHA-256 and SHA-512 manifests for the three release files."""
    for algorithm in ("sha256", "sha512"):
        rows = []
        for path in files:
            digest = hashlib.new(algorithm)
            with path.open("rb") as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(block)
            rows.append(f"{digest.hexdigest()} *{path.name}\n")
        (output / f"{algorithm.upper()}SUMS.txt").write_bytes("".join(rows).encode("ascii"))


def main():
    """Build in a temporary folder, then copy the completed set to dist."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iscc", type=Path, help="path to the Inno Setup compiler")
    args = parser.parse_args()
    if sys.implementation.name != "cpython" or get_platform() != "win-amd64":
        parser.error("build with Windows x64 CPython")
    iscc = args.iscc or find_iscc()
    if iscc is None or not iscc.is_file():
        parser.error("install Inno Setup 6.3 or later, or provide --iscc")
    dist = ROOT / "dist"
    with tempfile.TemporaryDirectory(prefix="etc-sha512-release-") as temp:
        output = Path(temp)
        subprocess.run([
            sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean",
            "--distpath", str(output), "--workpath", str(output / "work"),
            str(ROOT / "tools" / "windows-x64.spec"),
        ], cwd=ROOT, check=True)
        exe = output / "etc-sha512-verify.exe"
        subprocess.run([
            str(iscc.resolve()), f"/DAppVersion={__version__}", f"/DAppExe={exe}",
            f"/O{output}", str(ROOT / "installer" / "windows-x64.iss"),
        ], cwd=ROOT, check=True)
        setup = output / f"{RELEASE_NAME}-windows-x64-setup.exe"
        files = [setup, *build_archives(output)]
        write_checksums(output, files)
        standalone = dist / "standalone"
        standalone.mkdir(parents=True, exist_ok=True)
        shutil.copy2(exe, standalone)
        for path in (*files, output / "SHA256SUMS.txt", output / "SHA512SUMS.txt"):
            shutil.copy2(path, dist)
        print(f"Release files written to {dist}")


if __name__ == "__main__":
    main()
