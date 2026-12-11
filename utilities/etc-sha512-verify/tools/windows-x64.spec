# Build one console-capable executable. Hide only a console owned by the app.
from pathlib import Path
from runpy import run_path
import sys

from PyInstaller.utils.win32.versioninfo import (
    FixedFileInfo, StringFileInfo, StringStruct, StringTable, VarFileInfo,
    VarStruct, VSVersionInfo,
)

root = Path(SPECPATH).resolve().parent
version = run_path(str(root / "etc_sha512_verify" / "version.py"))["__version__"]
version_tuple = (*map(int, version.split(".")), 0)
file_version = VSVersionInfo(
    ffi=FixedFileInfo(filevers=version_tuple, prodvers=version_tuple),
    kids=[
        StringFileInfo([StringTable("040904b0", [
            StringStruct("CompanyName", "Edward Teach Computing"),
            StringStruct("FileDescription", "ETC SHA-512 Verify"),
            StringStruct("FileVersion", version),
            StringStruct("OriginalFilename", "etc-sha512-verify.exe"),
            StringStruct("ProductName", "ETC SHA-512 Verify"),
            StringStruct("ProductVersion", version),
        ])]),
        VarFileInfo([VarStruct("Translation", [1033, 1200])]),
    ],
)

analysis = Analysis(
    [str(root / "etc-sha512-verify.pyw")],
    pathex=[str(root)],
    datas=[
        (str(root / "LICENSE"), "."),
        (str(Path(sys.base_prefix) / "LICENSE.txt"), "runtime-notices"),
    ],
)
application = EXE(
    PYZ(analysis.pure),
    analysis.scripts,
    analysis.binaries,
    analysis.datas,
    name="etc-sha512-verify",
    icon=str(root / "assets" / "etc-sha512-verify.ico"),
    version=file_version,
    console=True,
    hide_console="hide-early",
    upx=False,
)
