#!/usr/bin/env python3
"""Recap Session 下载器：分别下载音频/视频，按 Panopto 剪辑信息裁切后再合成。"""

import json
import logging
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from tkinter import (
    BOTH,
    END,
    LEFT,
    RIGHT,
    VERTICAL,
    W,
    X,
    Y,
    Button,
    Frame,
    Label,
    Scrollbar,
    StringVar,
    Text,
    Tk,
    filedialog,
    ttk,
)


MAX_RETRIES = 3
RETRY_DELAY = 3
PERCENT_RE = re.compile(r"(\d+(?:\.\d+)?)%")
DURATION_RE = re.compile(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)")
OUT_TIME_RE = re.compile(r"out_time_ms=(\d+)")
SYNC_TOLERANCE_SEC = 0.05
EDITED_DURATION_TOLERANCE_SEC = 2.0
IS_WINDOWS = os.name == "nt"
YT_DLP_NAMES = (
    ["yt-dlp.exe", "yt-dlp", "yt-dlp_macos_legacy", "yt-dlp_macos"]
    if IS_WINDOWS
    else ["yt-dlp", "yt-dlp_macos_legacy", "yt-dlp_macos"]
)
FFMPEG_NAMES = ["ffmpeg.exe", "ffmpeg"] if IS_WINDOWS else ["ffmpeg"]
FFPROBE_NAMES = ["ffprobe.exe", "ffprobe"] if IS_WINDOWS else ["ffprobe"]


def app_path():
    """返回发布目录。开发时为脚本目录；打包后为二进制或 .app 所在文件夹。"""
    if getattr(sys, "frozen", False):
        exe_dir = os.path.dirname(os.path.abspath(sys.executable))
        contents_dir = os.path.dirname(exe_dir)
        bundle_dir = os.path.dirname(contents_dir)
        if (
            os.path.basename(exe_dir) == "MacOS"
            and os.path.basename(contents_dir) == "Contents"
            and bundle_dir.endswith(".app")
        ):
            return os.path.dirname(bundle_dir)
        return exe_dir
    return os.path.dirname(os.path.abspath(__file__))


def is_executable(path):
    if not path or not os.path.isfile(path):
        return False
    if IS_WINDOWS:
        return True
    return os.access(path, os.X_OK)


def tool_filenames(dialog_title):
    if IS_WINDOWS:
        return [(dialog_title, "*.exe"), ("全部文件", "*.*")]
    return [("全部文件", "*.*")]


def run_kwargs():
    """Windows 下隐藏外部工具黑窗口，并统一按 UTF-8 读取输出。"""
    kwargs = {
        "encoding": "utf-8",
        "errors": "replace",
    }
    if IS_WINDOWS:
        kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    return kwargs


def find_local_executable(names):
    """只在程序目录中查找本地工具。"""
    for name in names:
        candidate = os.path.join(app_path(), name)
        if is_executable(candidate):
            return candidate
    return None


def find_executable(names, extra_paths=None):
    """按名称和常见路径查找可执行文件，优先使用程序目录里的版本。"""
    local = find_local_executable(names)
    if local:
        return local
    search_dirs = []
    if extra_paths:
        search_dirs.extend(extra_paths)
    for name in names:
        for directory in search_dirs:
            candidate = os.path.join(directory, name)
            if is_executable(candidate):
                return candidate
        found = shutil.which(name)
        if found:
            return found
    return None


def default_yt_dlp():
    local = find_local_executable(YT_DLP_NAMES)
    if local or getattr(sys, "frozen", False):
        return local
    extra_paths = [] if IS_WINDOWS else ["/opt/homebrew/bin", "/usr/local/bin"]
    return find_executable(YT_DLP_NAMES, extra_paths=extra_paths)


def default_ffmpeg():
    local = find_local_executable(FFMPEG_NAMES)
    if local or getattr(sys, "frozen", False):
        return local
    extra_paths = [] if IS_WINDOWS else ["/opt/homebrew/bin", "/usr/local/bin"]
    return find_executable(FFMPEG_NAMES, extra_paths=extra_paths)


def default_links_path():
    return os.path.join(app_path(), "links.json")


def settings_path():
    return os.path.join(app_path(), "recap_settings.json")


def load_settings():
    path = settings_path()
    if not os.path.isfile(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save_settings(data):
    with open(settings_path(), "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def find_ffprobe(ffmpeg_path=None):
    ffmpeg = ffmpeg_path or default_ffmpeg()
    search_dirs = []
    if ffmpeg:
        search_dirs.append(os.path.dirname(ffmpeg))
    search_dirs.append(app_path())
    for directory in search_dirs:
        for name in FFPROBE_NAMES:
            probe = os.path.join(directory, name)
            if is_executable(probe):
                return probe
    extra_paths = [] if IS_WINDOWS else ["/opt/homebrew/bin", "/usr/local/bin"]
    if getattr(sys, "frozen", False):
        return find_local_executable(FFPROBE_NAMES)
    return find_executable(FFPROBE_NAMES, extra_paths=extra_paths)


def parse_duration_text(text):
    match = DURATION_RE.search(text or "")
    if not match:
        return None
    hours, minutes, seconds = match.groups()
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def probe_duration(path, ffprobe_path=None, ffmpeg_path=None):
    """读取媒体时长，优先 ffprobe，否则用 ffmpeg 输出解析。"""
    if not path or not os.path.isfile(path):
        return None

    if ffprobe_path:
        result = subprocess.run(
            [
                ffprobe_path,
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                path,
            ],
            capture_output=True,
            text=True,
            **run_kwargs(),
        )
        try:
            value = float((result.stdout or "").strip())
            if value > 0:
                return value
        except ValueError:
            pass

    ffmpeg = ffmpeg_path or default_ffmpeg()
    if not ffmpeg:
        return None
    result = subprocess.run(
        [ffmpeg, "-i", path],
        capture_output=True,
        text=True,
        **run_kwargs(),
    )
    return parse_duration_text((result.stderr or "") + (result.stdout or ""))


def safe_filename(name):
    cleaned = re.sub(r"[\\/:*?\"<>|]+", "-", name).strip()
    cleaned = re.sub(r"\s+", "-", cleaned)
    return cleaned or "untitled"


def load_sessions(links_path=None):
    links_path = links_path or default_links_path()
    with open(links_path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    sessions = []
    for index, item in enumerate(data, start=1):
        session_name = item.get("session") or f"Session {index}"
        sessions.append(
            {
                "index": index,
                "session": session_name,
                "audio": item.get("audio") or None,
                "video": item.get("video") or None,
                "edit": item.get("edit") or None,
                "muxed": bool(item.get("muxed"))
                or (bool(item.get("video")) and not item.get("audio")),
                "filename": safe_filename(session_name),
            }
        )
    return sessions


def output_dir():
    path = os.path.join(app_path(), "downloads")
    os.makedirs(path, exist_ok=True)
    return path


def temp_dir_for(session):
    path = os.path.join(output_dir(), ".tmp", session["filename"])
    os.makedirs(path, exist_ok=True)
    return path


def final_output_path(session):
    ext = ".mp4" if session.get("video") else ".m4a"
    return os.path.join(output_dir(), session["filename"] + ext)


def file_ready(path):
    return os.path.isfile(path) and os.path.getsize(path) > 0


def find_downloaded_file(directory, prefix):
    matches = []
    for name in os.listdir(directory):
        if name.startswith(prefix) and not name.endswith((".part", ".ytdl", ".temp")):
            full = os.path.join(directory, name)
            if file_ready(full):
                matches.append(full)
    if not matches:
        return None
    matches.sort(key=lambda p: os.path.getmtime(p), reverse=True)
    return matches[0]


def _float(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def video_segments_from_edit(edit):
    video = (edit or {}).get("video") or {}
    segments = video.get("segments") or []
    cleaned = []
    for item in segments:
        start = _float(item.get("start"))
        end = _float(item.get("end"))
        if end - start >= 0.05:
            cleaned.append({"start": start, "end": end})
    return cleaned


def compute_clip_plan(edit, audio_duration=None, video_duration=None):
    """根据剪辑信息和实际文件时长，计算音视频各自的裁切窗口。

    Panopto 下载结果通常是：
    - 音频 HLS 已经是成片时长，从 0 开始
    - 画面 HLS 仍是完整录制，需要按 RelativeSegments 裁切
    """
    if not edit:
        return None

    duration = _float(edit.get("duration"))
    if duration <= 0:
        return None

    segments = video_segments_from_edit(edit)
    if not segments and video_duration:
        segments = [{"start": 0.0, "end": float(video_duration)}]
    if not segments:
        cut = edit.get("cut") or {}
        start = _float(cut.get("video_start"))
        end = _float(cut.get("video_end"), duration)
        if end > start:
            segments = [{"start": start, "end": end}]
    if not segments:
        return None

    audio_meta = edit.get("audio") or {}
    video_meta = edit.get("video") or {}
    audio_already_edited = (
        audio_duration is not None
        and abs(float(audio_duration) - duration) <= EDITED_DURATION_TOLERANCE_SEC
    )

    audio_clips = []
    if audio_already_edited or audio_duration is None:
        audio_clips.append({"start": 0.0, "end": duration})
    else:
        audio_abs = _float(audio_meta.get("absolute_start"))
        video_abs = _float(video_meta.get("absolute_start"), audio_abs)
        for segment in segments:
            wall_start = video_abs + segment["start"]
            audio_start = max(0.0, wall_start - audio_abs)
            audio_clips.append(
                {
                    "start": audio_start,
                    "end": audio_start + (segment["end"] - segment["start"]),
                }
            )

    return {
        "duration": duration,
        "audio_already_edited": bool(audio_already_edited or audio_duration is None),
        "audio_clips": audio_clips,
        "video_clips": segments,
    }


class RecapDownloaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Recap Session 下载器")
        self.root.geometry("980x760")
        self.root.minsize(820, 620)

        self.sessions = []
        self.row_ids = {}
        self.downloading = False
        self.stop_requested = False
        self._last_progress_ui = 0.0
        self._apply_saved_or_default_paths()

        self.status_var = StringVar(value="准备就绪")
        self.current_var = StringVar(value="当前任务：等待开始")
        self.overall_var = StringVar(value="总进度：0 / 0")
        self.yt_dlp_var = StringVar(value=self.yt_dlp_path or "未选择")
        self.ffmpeg_var = StringVar(value=self.ffmpeg_path or "未选择")
        self.links_var = StringVar(value=self.links_path or "未选择")

        self._build_ui()
        self._setup_logging()
        self._load_list()
        self._check_tools()

    def _build_ui(self):
        top = Frame(self.root)
        top.pack(fill=X, padx=12, pady=(12, 6))

        Label(top, text="课程列表", font=("Helvetica", 14, "bold")).pack(side=LEFT)
        self.tool_label = Label(top, text="", anchor=W)
        self.tool_label.pack(side=RIGHT)

        config_frame = Frame(self.root)
        config_frame.pack(fill=X, padx=12, pady=(0, 6))
        self.yt_dlp_btn = self._add_path_row(
            config_frame, "yt-dlp", self.yt_dlp_var, self.choose_yt_dlp
        )
        self.ffmpeg_btn = self._add_path_row(
            config_frame, "ffmpeg", self.ffmpeg_var, self.choose_ffmpeg
        )
        self.links_btn = self._add_path_row(
            config_frame, "links.json", self.links_var, self.choose_links
        )

        list_frame = Frame(self.root)
        list_frame.pack(fill=BOTH, expand=True, padx=12, pady=6)

        columns = ("index", "session", "streams", "status", "progress")
        self.tree = ttk.Treeview(
            list_frame, columns=columns, show="headings", selectmode="extended"
        )
        self.tree.heading("index", text="#")
        self.tree.heading("session", text="课程")
        self.tree.heading("streams", text="音视频")
        self.tree.heading("status", text="状态")
        self.tree.heading("progress", text="进度")
        self.tree.column("index", width=46, anchor="center")
        self.tree.column("session", width=360, anchor=W)
        self.tree.column("streams", width=110, anchor="center")
        self.tree.column("status", width=140, anchor="center")
        self.tree.column("progress", width=90, anchor="center")

        yscroll = Scrollbar(list_frame, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=yscroll.set)
        self.tree.pack(side=LEFT, fill=BOTH, expand=True)
        yscroll.pack(side=RIGHT, fill=Y)

        progress_frame = Frame(self.root)
        progress_frame.pack(fill=X, padx=12, pady=6)
        Label(progress_frame, textvariable=self.current_var, anchor=W).pack(fill=X)
        self.current_bar = ttk.Progressbar(progress_frame, maximum=100)
        self.current_bar.pack(fill=X, pady=(2, 8))
        Label(progress_frame, textvariable=self.overall_var, anchor=W).pack(fill=X)
        self.overall_bar = ttk.Progressbar(progress_frame, maximum=100)
        self.overall_bar.pack(fill=X, pady=(2, 0))

        btn_frame = Frame(self.root)
        btn_frame.pack(fill=X, padx=12, pady=8)
        self.start_btn = Button(btn_frame, text="开始下载", command=self.start_download_all)
        self.start_btn.pack(side=LEFT, padx=(0, 8))
        self.selected_btn = Button(
            btn_frame, text="下载选中", command=self.start_download_selected
        )
        self.selected_btn.pack(side=LEFT, padx=(0, 8))
        self.stop_btn = Button(
            btn_frame, text="停止", command=self.request_stop, state="disabled"
        )
        self.stop_btn.pack(side=LEFT, padx=(0, 8))
        Button(btn_frame, text="打开下载目录", command=self.open_download_dir).pack(
            side=LEFT, padx=(0, 8)
        )
        Button(btn_frame, text="刷新列表", command=self._load_list).pack(side=LEFT)

        log_frame = Frame(self.root)
        log_frame.pack(fill=BOTH, expand=True, padx=12, pady=(0, 8))
        Label(log_frame, text="下载日志", anchor=W).pack(fill=X)
        text_wrap = Frame(log_frame)
        text_wrap.pack(fill=BOTH, expand=True)
        self.log_box = Text(text_wrap, wrap="word", height=10)
        log_scroll = Scrollbar(text_wrap, command=self.log_box.yview)
        self.log_box.configure(yscrollcommand=log_scroll.set)
        self.log_box.pack(side=LEFT, fill=BOTH, expand=True)
        log_scroll.pack(side=RIGHT, fill=Y)

        Label(self.root, textvariable=self.status_var, anchor=W).pack(
            fill=X, padx=12, pady=(0, 10)
        )

    def _add_path_row(self, parent, title, variable, command):
        row = Frame(parent)
        row.pack(fill=X, pady=2)
        Label(row, text=title, width=10, anchor=W).pack(side=LEFT)
        Label(row, textvariable=variable, anchor=W).pack(
            side=LEFT, fill=X, expand=True, padx=(0, 8)
        )
        button = Button(row, text="选择", command=command)
        button.pack(side=RIGHT)
        return button

    def _apply_saved_or_default_paths(self):
        saved = load_settings()
        yt_dlp = saved.get("yt_dlp")
        ffmpeg = saved.get("ffmpeg")
        links = saved.get("links")
        self.yt_dlp_path = yt_dlp if is_executable(yt_dlp) else default_yt_dlp()
        self.ffmpeg_path = ffmpeg if is_executable(ffmpeg) else default_ffmpeg()
        self.links_path = links if links and os.path.isfile(links) else default_links_path()
        self.ffprobe_path = find_ffprobe(self.ffmpeg_path)
        self._save_current_settings()

    def _save_current_settings(self):
        save_settings(
            {
                "yt_dlp": self.yt_dlp_path,
                "ffmpeg": self.ffmpeg_path,
                "links": self.links_path,
            }
        )

    def _refresh_path_labels(self):
        self.yt_dlp_var.set(self.yt_dlp_path or "未选择")
        self.ffmpeg_var.set(self.ffmpeg_path or "未选择")
        self.links_var.set(self.links_path or "未选择")

    def choose_yt_dlp(self):
        path = filedialog.askopenfilename(
            title="选择 yt-dlp",
            initialdir=app_path(),
            filetypes=tool_filenames("yt-dlp"),
        )
        if not path:
            return
        if not is_executable(path):
            self.status_var.set("所选 yt-dlp 不可执行")
            return
        self.yt_dlp_path = path
        self._refresh_path_labels()
        self._save_current_settings()
        self._check_tools()
        self.log(f"已选择 yt-dlp: {path}")

    def choose_ffmpeg(self):
        path = filedialog.askopenfilename(
            title="选择 ffmpeg",
            initialdir=app_path(),
            filetypes=tool_filenames("ffmpeg"),
        )
        if not path:
            return
        if not is_executable(path):
            self.status_var.set("所选 ffmpeg 不可执行")
            return
        self.ffmpeg_path = path
        self.ffprobe_path = find_ffprobe(self.ffmpeg_path)
        self._refresh_path_labels()
        self._save_current_settings()
        self._check_tools()
        self.log(f"已选择 ffmpeg: {path}")

    def choose_links(self):
        path = filedialog.askopenfilename(
            title="选择 links.json",
            initialdir=app_path(),
            filetypes=[("JSON", "*.json"), ("全部文件", "*.*")],
        )
        if not path:
            return
        self.links_path = path
        self._refresh_path_labels()
        self._save_current_settings()
        self._load_list()
        self.log(f"已选择课程列表: {path}")

    def _setup_logging(self):
        logging.basicConfig(
            filename=os.path.join(app_path(), "download.log"),
            level=logging.INFO,
            format="%(asctime)s - %(message)s",
        )

    def log(self, message):
        logging.info(message)
        self.root.after(0, self._append_log, message)

    def _append_log(self, message):
        self.log_box.insert(END, message + "\n")
        self.log_box.see(END)

    def ui(self, func, *args):
        self.root.after(0, func, *args)

    def _check_tools(self):
        parts = []
        if self.yt_dlp_path:
            parts.append(f"yt-dlp: {self.yt_dlp_path}")
        else:
            parts.append("未找到 yt-dlp")
        if self.ffmpeg_path:
            parts.append(f"ffmpeg: {self.ffmpeg_path}")
        else:
            parts.append("未找到 ffmpeg")
        self.tool_label.config(text="  |  ".join(parts))
        self._refresh_path_labels()
        if not self.yt_dlp_path or not self.ffmpeg_path:
            self.status_var.set("缺少 yt-dlp 或 ffmpeg，请先选择本地工具")
        elif not self.links_path or not os.path.isfile(self.links_path):
            self.status_var.set("未找到 links.json，请选择课程列表文件")

    def _stream_label(self, session):
        has_audio = bool(session.get("audio"))
        has_video = bool(session.get("video"))
        if session.get("muxed"):
            label = "音视频一体"
        elif has_audio and has_video:
            label = "音频+视频"
        elif has_audio:
            label = "仅音频"
        elif has_video:
            label = "仅视频"
        else:
            label = "无链接"
        if session.get("edit"):
            label += " / 可剪辑"
        return label

    def refresh_session_edit(self, session):
        try:
            latest = {
                item["session"]: item for item in load_sessions(self.links_path)
            }
        except Exception as exc:
            self.log(f"重新读取剪辑信息失败: {exc}")
            return
        fresh = latest.get(session["session"])
        if not fresh:
            return
        session["edit"] = fresh.get("edit")
        session["audio"] = fresh.get("audio")
        session["video"] = fresh.get("video")
        session["muxed"] = fresh.get("muxed")

    def _load_list(self):
        try:
            self.sessions = load_sessions(self.links_path)
        except Exception as exc:
            self.status_var.set(f"读取 links.json 失败: {exc}")
            self.log(f"读取 links.json 失败: {exc}")
            return

        for item in self.tree.get_children():
            self.tree.delete(item)
        self.row_ids = {}

        for session in self.sessions:
            final_path = final_output_path(session)
            if file_ready(final_path):
                status, progress = "已完成", "100%"
            else:
                status, progress = "待下载", "0%"
            row_id = self.tree.insert(
                "",
                END,
                values=(
                    session["index"],
                    session["session"],
                    self._stream_label(session),
                    status,
                    progress,
                ),
            )
            self.row_ids[session["index"]] = row_id

        total = len(self.sessions)
        done = sum(1 for s in self.sessions if file_ready(final_output_path(s)))
        editable = sum(1 for s in self.sessions if s.get("edit"))
        self.overall_var.set(f"总进度：{done} / {total}")
        self.overall_bar["value"] = (done / total * 100) if total else 0
        self.status_var.set(f"已加载 {total} 个课程，完成 {done} 个，已有剪辑信息 {editable} 个")
        self.log(f"已加载 {total} 个课程，已有剪辑信息 {editable} 个")

    def set_row(self, session, status=None, progress=None):
        row_id = self.row_ids.get(session["index"])
        if not row_id:
            return
        values = list(self.tree.item(row_id, "values"))
        if status is not None:
            values[3] = status
        if progress is not None:
            values[4] = progress
        self.tree.item(row_id, values=values)
        self.tree.see(row_id)

    def set_current_progress(self, percent, text=None):
        self.current_bar["value"] = max(0, min(100, percent))
        if text:
            self.current_var.set(text)

    def set_overall_progress(self, done, total):
        self.overall_var.set(f"总进度：{done} / {total}")
        self.overall_bar["value"] = (done / total * 100) if total else 0

    def set_busy(self, busy):
        self.downloading = busy
        state = "disabled" if busy else "normal"
        self.start_btn.config(state=state)
        self.selected_btn.config(state=state)
        self.yt_dlp_btn.config(state=state)
        self.ffmpeg_btn.config(state=state)
        self.links_btn.config(state=state)
        self.stop_btn.config(state="normal" if busy else "disabled")

    def request_stop(self):
        self.stop_requested = True
        self.status_var.set("正在停止，当前任务结束后生效...")
        self.log("收到停止请求")

    def open_download_dir(self):
        path = output_dir()
        if sys.platform == "darwin":
            subprocess.Popen(["open", path])
        elif os.name == "nt":
            os.startfile(path)  # type: ignore[attr-defined]
        else:
            subprocess.Popen(["xdg-open", path])

    def start_download_all(self):
        self._start_download(self.sessions)

    def start_download_selected(self):
        selected = self.tree.selection()
        if not selected:
            self.status_var.set("请先选中要下载的课程")
            return
        indexes = {int(self.tree.item(row, "values")[0]) for row in selected}
        targets = [s for s in self.sessions if s["index"] in indexes]
        self._start_download(targets)

    def _start_download(self, sessions):
        if self.downloading:
            return
        if not self.yt_dlp_path:
            self.status_var.set("未找到 yt-dlp")
            return
        if not self.ffmpeg_path:
            self.status_var.set("未找到 ffmpeg，无法合成音视频")
            return
        if not sessions:
            self.status_var.set("没有可下载的课程")
            return

        self.stop_requested = False
        self.set_busy(True)
        thread = threading.Thread(
            target=self.download_sessions, args=(list(sessions),), daemon=True
        )
        thread.start()

    def download_sessions(self, sessions):
        total = len(sessions)
        done = 0
        self.log(f"开始下载，共 {total} 个课程")
        self.ui(self.status_var.set, f"开始下载，共 {total} 个课程")

        for session in sessions:
            if self.stop_requested:
                self.log("下载已停止")
                break
            ok = self.download_one(session)
            if ok:
                done += 1
            self.ui(self.set_overall_progress, done, total)

        self.ui(self.set_busy, False)
        if self.stop_requested:
            self.ui(self.status_var.set, f"已停止，完成 {done} / {total}")
            self.ui(self.set_current_progress, 0, "当前任务：已停止")
        else:
            self.ui(self.status_var.set, f"全部处理完成，成功 {done} / {total}")
            self.ui(self.set_current_progress, 100, "当前任务：全部完成")
            self.log(f"全部处理完成，成功 {done} / {total}")

    def download_one(self, session):
        final_path = final_output_path(session)
        if file_ready(final_path):
            self.ui(self.set_row, session, "已完成", "100%")
            self.log(f"跳过已完成: {session['session']}")
            return True

        self.ui(self.set_row, session, "下载中", "0%")
        self.ui(
            self.set_current_progress,
            0,
            f"当前任务：{session['session']}",
        )
        self.log(f"开始处理: {session['session']}")

        temp_dir = temp_dir_for(session)
        audio_path = None
        video_path = None

        try:
            has_audio = bool(session.get("audio"))
            has_video = bool(session.get("video"))
            muxed = bool(session.get("muxed"))

            if muxed:
                if not has_video:
                    raise RuntimeError("缺少可下载的视频链接")
                video_path = self.download_stream(
                    session,
                    session["video"],
                    temp_dir,
                    "video",
                    "视频",
                    base_percent=0,
                    span_percent=95,
                )
            else:
                if has_audio:
                    audio_path = self.download_stream(
                        session,
                        session["audio"],
                        temp_dir,
                        "audio",
                        "音频",
                        base_percent=0,
                        span_percent=20 if has_video else 90,
                    )
                if self.stop_requested:
                    raise RuntimeError("用户停止下载")
                if has_video:
                    video_path = self.download_stream(
                        session,
                        session["video"],
                        temp_dir,
                        "video",
                        "视频",
                        base_percent=20 if has_audio else 0,
                        span_percent=70 if has_audio else 90,
                    )
            if self.stop_requested:
                raise RuntimeError("用户停止下载")

            self.refresh_session_edit(session)
            if muxed:
                self.ui(self.set_row, session, "保存中", "96%")
                self.ui(
                    self.set_current_progress,
                    96,
                    f"当前任务：{session['session']}  正在保存完整视频",
                )
                self.log(f"{session['session']} 已包含音轨，直接保存下载结果")
            else:
                self.ui(self.set_row, session, "合成中", "92%")
                self.ui(
                    self.set_current_progress,
                    92,
                    f"当前任务：{session['session']}  正在按剪辑信息合成",
                )
            self.merge_streams(session, audio_path, video_path, final_path)
            self.cleanup_temp(temp_dir)

            self.ui(self.set_row, session, "已完成", "100%")
            self.ui(
                self.set_current_progress,
                100,
                f"当前任务：{session['session']}  已完成",
            )
            self.log(f"完成: {session['session']} -> {final_path}")
            return True
        except Exception as exc:
            self.ui(self.set_row, session, "失败", "0%")
            self.log(f"失败: {session['session']}，原因: {exc}")
            return False

    def download_stream(
        self, session, url, temp_dir, prefix, label, base_percent, span_percent
    ):
        existing = find_downloaded_file(temp_dir, prefix)
        if existing:
            self.log(f"{session['session']} {label} 已存在，跳过下载")
            percent = base_percent + span_percent
            self.ui(self.set_row, session, f"{label}已就绪", f"{percent:.0f}%")
            self.ui(
                self.set_current_progress,
                percent,
                f"当前任务：{session['session']}  {label}已就绪",
            )
            return existing

        output_tmpl = os.path.join(temp_dir, prefix + ".%(ext)s")
        cmd = [
            self.yt_dlp_path,
            "--newline",
            "--no-mtime",
            "--retries",
            "3",
            "--fragment-retries",
            "3",
            "-o",
            output_tmpl,
        ]
        if self.ffmpeg_path:
            cmd.extend(["--ffmpeg-location", os.path.dirname(self.ffmpeg_path)])
        cmd.append(url)

        last_error = None
        for attempt in range(1, MAX_RETRIES + 1):
            if self.stop_requested:
                raise RuntimeError("用户停止下载")
            self.log(f"{session['session']} 开始下载{label}，第 {attempt} 次")
            try:
                self.run_yt_dlp(cmd, session, label, base_percent, span_percent)
                downloaded = find_downloaded_file(temp_dir, prefix)
                if downloaded:
                    return downloaded
                last_error = f"{label}下载完成但未找到文件"
            except Exception as exc:
                last_error = str(exc)
            if attempt < MAX_RETRIES:
                self.log(
                    f"{session['session']} {label} 失败，{RETRY_DELAY} 秒后重试: {last_error}"
                )
                time.sleep(RETRY_DELAY)
        raise RuntimeError(last_error or f"{label}下载失败")

    def run_yt_dlp(self, cmd, session, label, base_percent, span_percent):
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            **run_kwargs(),
        )
        output_lines = []
        assert process.stdout is not None
        for raw_line in process.stdout:
            if self.stop_requested:
                process.terminate()
                raise RuntimeError("用户停止下载")
            line = raw_line.strip()
            if not line:
                continue
            output_lines.append(line)
            match = PERCENT_RE.search(line)
            if match and ("download" in line.lower() or "%" in line):
                now = time.time()
                stream_percent = float(match.group(1))
                if now - self._last_progress_ui < 0.2 and stream_percent < 100:
                    continue
                self._last_progress_ui = now
                overall = base_percent + span_percent * stream_percent / 100.0
                self.ui(self.set_row, session, f"下载{label}", f"{overall:.0f}%")
                self.ui(
                    self.set_current_progress,
                    overall,
                    f"当前任务：{session['session']}  {label} {stream_percent:.1f}%",
                )
        code = process.wait()
        output = "\n".join(output_lines[-20:])
        if code != 0 or "ERROR:" in output:
            raise RuntimeError(output or f"yt-dlp 退出码 {code}")

    def merge_streams(self, session, audio_path, video_path, final_path):
        os.makedirs(os.path.dirname(final_path), exist_ok=True)
        tmp_out = final_path + ".merging" + os.path.splitext(final_path)[1]

        if audio_path and video_path:
            if session.get("edit"):
                self.merge_with_edit(session, audio_path, video_path, tmp_out)
            else:
                self.log(
                    f"{session['session']} 还没有剪辑信息，先按原始轨道直接合成，时间可能不准"
                )
                self.merge_without_edit(audio_path, video_path, tmp_out)
        elif audio_path:
            shutil.copy2(audio_path, tmp_out)
        elif video_path:
            shutil.copy2(video_path, tmp_out)
        else:
            raise RuntimeError("没有可合成的音频或视频文件")

        if not file_ready(tmp_out):
            raise RuntimeError("合成结果为空")
        os.replace(tmp_out, final_path)

        expect_both = bool(session.get("muxed") or (audio_path and video_path))
        self.verify_merged_file(session, final_path, expect_both)

    def merge_without_edit(self, audio_path, video_path, tmp_out):
        cmd = [
            self.ffmpeg_path,
            "-y",
            "-i",
            video_path,
            "-i",
            audio_path,
            "-c",
            "copy",
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-shortest",
            tmp_out,
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, **run_kwargs())
        if result.returncode != 0:
            self.log("直接复制流合成失败，改为重新编码音频后再合成")
            cmd = [
                self.ffmpeg_path,
                "-y",
                "-i",
                video_path,
                "-i",
                audio_path,
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-shortest",
                tmp_out,
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, **run_kwargs())
        if result.returncode != 0:
            raise RuntimeError(result.stderr[-800:] or "ffmpeg 合成失败")

    def merge_with_edit(self, session, audio_path, video_path, tmp_out):
        audio_dur = probe_duration(audio_path, self.ffprobe_path, self.ffmpeg_path)
        video_dur = probe_duration(video_path, self.ffprobe_path, self.ffmpeg_path)
        plan = compute_clip_plan(session.get("edit"), audio_dur, video_dur)
        if not plan:
            raise RuntimeError("剪辑信息不完整，无法裁切合成")

        self.log(
            f"{session['session']} 原始时长: 视频 {video_dur or 0:.3f}s，"
            f"音频 {audio_dur or 0:.3f}s，成片 {plan['duration']:.3f}s"
        )
        if plan["audio_already_edited"]:
            self.log(f"{session['session']} 音频已是成片时长，从 0 秒开始使用")
        for index, clip in enumerate(plan["video_clips"], start=1):
            self.log(
                f"{session['session']} 画面片段 {index}: "
                f"{clip['start']:.3f}s -> {clip['end']:.3f}s"
            )
        for index, clip in enumerate(plan["audio_clips"], start=1):
            self.log(
                f"{session['session']} 音频片段 {index}: "
                f"{clip['start']:.3f}s -> {clip['end']:.3f}s"
            )

        cmd = self.build_edit_merge_command(
            audio_path, video_path, tmp_out, plan, reencode_video=True
        )
        self.run_ffmpeg_with_progress(cmd, session, plan["duration"])

        merged_dur = probe_duration(tmp_out, self.ffprobe_path, self.ffmpeg_path)
        if merged_dur and abs(merged_dur - plan["duration"]) > 0.75:
            raise RuntimeError(
                f"合成后时长异常: 期望约 {plan['duration']:.3f}s，实际 {merged_dur:.3f}s"
            )

    def build_edit_merge_command(
        self, audio_path, video_path, tmp_out, plan, reencode_video=True
    ):
        cmd = [self.ffmpeg_path, "-y"]
        video_clips = plan["video_clips"]
        audio_clips = plan["audio_clips"]

        for clip in video_clips:
            cmd.extend(
                [
                    "-ss",
                    f"{clip['start']:.6f}",
                    "-t",
                    f"{clip['end'] - clip['start']:.6f}",
                    "-i",
                    video_path,
                ]
            )
        for clip in audio_clips:
            cmd.extend(
                [
                    "-ss",
                    f"{clip['start']:.6f}",
                    "-t",
                    f"{clip['end'] - clip['start']:.6f}",
                    "-i",
                    audio_path,
                ]
            )

        video_count = len(video_clips)
        audio_count = len(audio_clips)
        filters = []
        if video_count == 1:
            video_map = "0:v:0"
        else:
            concat_in = "".join(f"[{i}:v:0]" for i in range(video_count))
            filters.append(f"{concat_in}concat=n={video_count}:v=1:a=0[v]")
            video_map = "[v]"
        if audio_count == 1:
            audio_map = f"{video_count}:a:0"
        else:
            concat_in = "".join(
                f"[{video_count + i}:a:0]" for i in range(audio_count)
            )
            filters.append(f"{concat_in}concat=n={audio_count}:v=0:a=1[a]")
            audio_map = "[a]"

        if filters:
            cmd.extend(["-filter_complex", ";".join(filters)])
        cmd.extend(["-map", video_map, "-map", audio_map])
        if reencode_video:
            cmd.extend(
                [
                    "-c:v",
                    "libx264",
                    "-preset",
                    "veryfast",
                    "-crf",
                    "18",
                    "-c:a",
                    "aac",
                    "-b:a",
                    "192k",
                ]
            )
        else:
            cmd.extend(["-c:v", "copy", "-c:a", "aac", "-b:a", "192k"])
        cmd.extend(["-t", f"{plan['duration']:.6f}", "-movflags", "+faststart", tmp_out])
        return cmd

    def run_ffmpeg_with_progress(self, cmd, session, duration):
        progress_cmd = cmd[:-1] + ["-progress", "pipe:1", "-nostats", cmd[-1]]
        process = subprocess.Popen(
            progress_cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            **run_kwargs(),
        )
        stderr_chunks = []

        def _read_stderr():
            assert process.stderr is not None
            stderr_chunks.append(process.stderr.read())

        reader = threading.Thread(target=_read_stderr, daemon=True)
        reader.start()

        assert process.stdout is not None
        for raw_line in process.stdout:
            if self.stop_requested:
                process.terminate()
                raise RuntimeError("用户停止下载")
            match = OUT_TIME_RE.search(raw_line)
            if not match or duration <= 0:
                continue
            now = time.time()
            if now - self._last_progress_ui < 0.3:
                continue
            self._last_progress_ui = now
            done_sec = int(match.group(1)) / 1_000_000.0
            percent = 92 + min(7.0, 7.0 * done_sec / duration)
            self.ui(self.set_row, session, "合成中", f"{percent:.0f}%")
            self.ui(
                self.set_current_progress,
                percent,
                f"当前任务：{session['session']}  合成 {done_sec:.0f}/{duration:.0f}s",
            )

        code = process.wait()
        reader.join(timeout=5)
        stderr = "".join(stderr_chunks)
        if code != 0:
            raise RuntimeError(stderr[-800:] or f"ffmpeg 退出码 {code}")

    def verify_merged_file(self, session, final_path, expect_both_streams):
        if not expect_both_streams:
            return
        probe_bin = self.ffprobe_path
        if probe_bin:
            probe = subprocess.run(
                [
                    probe_bin,
                    "-v",
                    "error",
                    "-show_entries",
                    "stream=codec_type",
                    "-of",
                    "csv=p=0",
                    final_path,
                ],
                capture_output=True,
                text=True,
                **run_kwargs(),
            )
            kinds = {line.strip() for line in probe.stdout.splitlines() if line.strip()}
        else:
            probe = subprocess.run(
                [self.ffmpeg_path, "-i", final_path],
                capture_output=True,
                text=True,
                **run_kwargs(),
            )
            text = (probe.stderr or "") + (probe.stdout or "")
            kinds = set()
            if "Video:" in text:
                kinds.add("video")
            if "Audio:" in text:
                kinds.add("audio")
        if "video" not in kinds or "audio" not in kinds:
            raise RuntimeError("合成后的文件缺少音频或视频轨道")

        edit = session.get("edit") or {}
        expected = _float(edit.get("duration"))
        actual = probe_duration(final_path, self.ffprobe_path, self.ffmpeg_path)
        if expected and actual:
            self.log(
                f"{session['session']} 成片时长 {actual:.3f}s，目标 {expected:.3f}s"
            )

    def cleanup_temp(self, temp_dir):
        try:
            shutil.rmtree(temp_dir, ignore_errors=True)
        except Exception:
            pass


def main():
    if IS_WINDOWS:
        try:
            from multiprocessing import freeze_support

            freeze_support()
        except Exception:
            pass
    root = Tk()
    RecapDownloaderApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
