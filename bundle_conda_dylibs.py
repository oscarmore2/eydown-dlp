#!/usr/bin/env python3
"""把 conda 动态库拷进 py2app 包，并放到扩展模块的 rpath 目录。"""

import os
import shutil
import subprocess
import sys

APP_NAME = "EY Recap Downloader.app"
DYLIB_NAMES = [
    "libffi.8.dylib",
    "libtcl8.6.dylib",
    "libtk8.6.dylib",
    "libssl.3.dylib",
    "libcrypto.3.dylib",
    "libbz2.dylib",
    "liblzma.5.dylib",
    "libexpat.1.dylib",
    "libz.1.dylib",
]


def real_dylib(path):
    return os.path.realpath(path)


def copy_dylib(src, dest_dir, name):
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, name)
    shutil.copy2(real_dylib(src), dest)
    os.chmod(dest, 0o755)
    return dest


def bundle_dylibs(app_path, conda_lib):
    contents = os.path.join(app_path, "Contents")
    destinations = [
        os.path.join(contents, "Frameworks"),
        os.path.join(contents, "Resources", "lib"),
        os.path.join(contents, "lib"),
    ]
    copied = []
    for name in DYLIB_NAMES:
        src = os.path.join(conda_lib, name)
        if not os.path.exists(src):
            raise FileNotFoundError(f"找不到 conda 动态库: {src}")
        for dest_dir in destinations:
            copied.append(copy_dylib(src, dest_dir, name))
    return copied


def adhoc_sign(app_path):
    subprocess.check_call(
        ["codesign", "--force", "--deep", "--sign", "-", app_path]
    )


def main():
    root = os.path.dirname(os.path.abspath(__file__))
    app_path = os.path.join(root, "dist", APP_NAME)
    if len(sys.argv) > 1:
        app_path = sys.argv[1]
    conda_lib = os.path.join(sys.prefix, "lib")
    if not os.path.isdir(app_path):
        raise SystemExit(f"找不到应用包: {app_path}")
    copied = bundle_dylibs(app_path, conda_lib)
    adhoc_sign(app_path)
    print(f"已拷贝 {len(copied)} 个动态库到 {app_path}")


if __name__ == "__main__":
    main()
