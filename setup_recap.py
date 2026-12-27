#!/usr/bin/env python3
"""Build the Recap Session macOS app with py2app."""

import os
import sys

from setuptools import setup

CONDA_LIB = os.path.join(sys.prefix, "lib")
# conda Python 扩展通过 @rpath 加载这些库；py2app 默认不会打进包里。
CONDA_DYLIBS = [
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

APP = ["EY e-Learning Recap Session-GUI.py"]
OPTIONS = {
    "argv_emulation": False,
    "includes": [
        "tkinter",
        "tkinter.ttk",
        "tkinter.filedialog",
    ],
    "frameworks": [os.path.join(CONDA_LIB, name) for name in CONDA_DYLIBS],
    "plist": {
        "CFBundleName": "EY Recap Downloader",
        "CFBundleDisplayName": "EY Recap Downloader",
        "CFBundleIdentifier": "com.eydown.recap",
        "CFBundleShortVersionString": "1.0.0",
        "NSHighResolutionCapable": True,
    },
}

setup(
    name="EY Recap Downloader",
    app=APP,
    options={"py2app": OPTIONS},
    setup_requires=["py2app"],
)
