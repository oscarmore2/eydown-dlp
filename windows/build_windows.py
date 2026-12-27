#!/usr/bin/env python3
"""在 Windows 上打包 Recap Session 下载器。"""

import os
import shutil
import subprocess
import sys


ROOT = os.path.dirname(os.path.abspath(__file__))
APP_NAME = "EY Recap Downloader"
SCRIPT = os.path.join(ROOT, "EY e-Learning Recap Session-GUI.py")
DIST_DIR = os.path.join(ROOT, "dist")
RELEASE_DIR = os.path.join(ROOT, "release")
SIDECARS = ["yt-dlp.exe", "ffmpeg.exe", "links.json"]


def require_windows():
    if os.name != "nt":
        raise SystemExit("请在 Windows 环境中运行 build_windows.py")


def require_sidecars():
    missing = [name for name in SIDECARS if not os.path.isfile(os.path.join(ROOT, name))]
    if missing:
        raise SystemExit("缺少文件: " + ", ".join(missing))


def build_exe():
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--windowed",
        "--onefile",
        "--name",
        APP_NAME,
        "--distpath",
        DIST_DIR,
        "--workpath",
        os.path.join(ROOT, "build"),
        "--specpath",
        ROOT,
        SCRIPT,
    ]
    subprocess.check_call(cmd, cwd=ROOT)


def assemble_release():
    if os.path.isdir(RELEASE_DIR):
        shutil.rmtree(RELEASE_DIR)
    os.makedirs(RELEASE_DIR, exist_ok=True)
    exe_name = APP_NAME + ".exe"
    shutil.copy2(os.path.join(DIST_DIR, exe_name), os.path.join(RELEASE_DIR, exe_name))
    for name in SIDECARS:
        shutil.copy2(os.path.join(ROOT, name), os.path.join(RELEASE_DIR, name))
    ffprobe = os.path.join(ROOT, "ffprobe.exe")
    if os.path.isfile(ffprobe):
        shutil.copy2(ffprobe, os.path.join(RELEASE_DIR, "ffprobe.exe"))
    print("Windows 发布目录:", RELEASE_DIR)


def main():
    require_windows()
    require_sidecars()
    build_exe()
    assemble_release()


if __name__ == "__main__":
    main()
