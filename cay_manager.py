#!/usr/bin/env python3
"""Cay Linux 管家 / Cay Linux Manager
给 Linux 新手的图形化一键配置工具：点按钮安装常用软件，不用敲命令。
A graphical one-click setup tool for Linux beginners.
"""
import json
import os
import shlex
import shutil
import subprocess
import threading
import urllib.request

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib  # noqa: E402

# pkexec 弹图形密码框需要 DBUS 会话地址；缺了会退回文本认证并直接报错。
_uid = os.getuid()
os.environ.setdefault("XDG_RUNTIME_DIR", f"/run/user/{_uid}")
os.environ.setdefault("DBUS_SESSION_BUS_ADDRESS",
                      f"unix:path=/run/user/{_uid}/bus")
os.environ.setdefault("DISPLAY", ":0")

VERSION = "1.1.0"
DOWNLOAD_DIR = os.path.expanduser("~/Downloads/cay-manager")
CONFIG_PATH = os.path.expanduser("~/.config/cay-linux-manager/config.json")
UPDATE_API = ("https://api.github.com/repos/chengzihang0531-ctrl/"
              "cay-linux-manager/releases/latest")

# ---------- 界面文案（中/英两套，切换不残留） ----------
STR = {
    "zh": dict(
        app="Cay Linux 管家", logo="Cay 管家", tagline="Linux 新手一键配置",
        settings="设置", search="搜索软件…", log_title="安装日志",
        installed="● 已安装", not_installed="○ 未安装",
        btn_install="安装", btn_done="已安装", btn_web="打开官网",
        welcome="欢迎使用 Cay Linux 管家。点「安装」即可，安装时会弹出密码框，输入你的开机密码。",
        open_web="打开官网下载页：{name}，下载 deb 包后双击即可安装",
        start="开始安装：{name}",
        preparing="正在准备软件源并安装，第一次会久一点…",
        downloading="正在下载官方安装包，请稍等…",
        dl_done="下载完成，正在安装…",
        dl_fail="下载失败，可能是网络问题。可以稍后再试。",
        done="✔ {name} 安装完成",
        note_prefix="提示：",
        not_detected="{name} 安装命令已执行，但未检测到，请查看上方日志",
        failed="✘ {name} 安装失败（退出码 {code}），请查看上方日志",
        auth_hint="提示：这通常是管理员密码没通过或取消了密码框。"
                  "点安装后会弹出密码框，请输入你的系统登录密码再确认。",
        error="出错：{exc}",
        search_results="搜索结果（{n}）",
        no_results="没有找到匹配的软件，换个关键词试试。",
        count_suffix="（{n}）",
        set_version="当前版本", set_check="检查更新", set_checking="正在检查更新…",
        set_latest="已是最新版本（v{v}）",
        set_new="发现新版本 v{v}",
        set_download="下载并安装新版本",
        set_auto="打开时自动检查更新",
        set_lang="界面语言",
        set_net_fail="检查更新失败：网络连接不上 GitHub，请稍后再试。({exc})",
        set_new_log="发现新版本 v{v}，到「设置」里可以一键更新。",
        set_updating="正在下载并安装 v{v}…",
    ),
    "en": dict(
        app="Cay Linux Manager", logo="Cay Manager",
        tagline="One-click setup for Linux beginners",
        settings="Settings", search="Search apps…", log_title="Install log",
        installed="● Installed", not_installed="○ Not installed",
        btn_install="Install", btn_done="Installed", btn_web="Open website",
        welcome="Welcome to Cay Linux Manager. Click Install; "
                "enter your login password when prompted.",
        open_web="Opening the official download page for {name}; "
                 "download the .deb and double-click to install.",
        start="Installing: {name}",
        preparing="Preparing package sources and installing; "
                  "the first time takes a while…",
        downloading="Downloading the official package, please wait…",
        dl_done="Download complete, installing…",
        dl_fail="Download failed, possibly a network issue. Try again later.",
        done="✔ {name} installed",
        note_prefix="Note: ",
        not_detected="{name} install command ran but was not detected; "
                     "see the log above.",
        failed="✘ {name} install failed (exit code {code}); see the log above.",
        auth_hint="Hint: this usually means the admin password was not "
                  "accepted or the prompt was cancelled. Click Install and "
                  "enter your system login password.",
        error="Error: {exc}",
        search_results="Search results ({n})",
        no_results="No matching apps. Try another keyword.",
        count_suffix=" ({n})",
        set_version="Current version", set_check="Check for updates",
        set_checking="Checking for updates…",
        set_latest="You are on the latest version (v{v})",
        set_new="New version available: v{v}",
        set_download="Download and install update",
        set_auto="Check for updates on startup",
        set_lang="Interface language",
        set_net_fail="Update check failed: could not reach GitHub. "
                     "Try again later. ({exc})",
        set_new_log="New version v{v} available; update it in Settings.",
        set_updating="Downloading and installing v{v}…",
    ),
}

CATEGORIES = [
    ("common", "常用软件", "Common apps"),
    ("chinese", "中文环境", "Chinese environment"),
    ("office", "办公学习", "Office & study"),
    ("media", "影音创作", "Media & creation"),
    ("dev", "开发工具", "Development"),
    ("games", "游戏娱乐", "Games"),
    ("system", "系统工具", "System tools"),
]


def _item(cat, name_zh, name_en, desc_zh, desc_en, **kw):
    d = dict(cat=cat, name_zh=name_zh, name_en=name_en,
             desc_zh=desc_zh, desc_en=desc_en)
    d.update(kw)
    return d


# type: apt = 系统软件源; deb = 官方 deb 直链; web = 打开官网下载
ITEMS = [
    # ---- 常用软件 ----
    _item("common", "Google Chrome", "Google Chrome",
          "谷歌浏览器，日常上网、看视频", "Google's browser for everyday web use",
          type="deb", file="google-chrome.deb", check_pkg="google-chrome-stable",
          url="https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb"),
    _item("common", "Firefox 火狐浏览器", "Firefox",
          "开源浏览器，注重隐私", "Open-source, privacy-focused browser",
          type="apt", pkgs=["firefox"], check_cmd="firefox"),
    _item("common", "Chromium 浏览器", "Chromium",
          "Chrome 的开源版本", "The open-source base of Chrome",
          type="apt", pkgs=["chromium-browser"], check_cmd="chromium-browser"),
    _item("common", "微信", "WeChat",
          "微信 Linux 官方版，聊天、传文件", "Official WeChat for Linux",
          type="deb", file="wechat.deb", check_pkg="wechat",
          url="https://dldir1v6.qq.com/weixin/Universal/Linux/WeChatLinux_x86_64.deb"),
    _item("common", "QQ", "QQ",
          "QQ Linux 官方版（官网下载 deb 后双击安装）",
          "Official QQ for Linux (download the .deb from the website)",
          type="web", url="https://im.qq.com/linuxqq/index.shtml",
          check_pkg="linuxqq"),
    _item("common", "Telegram", "Telegram",
          "Telegram 官方版（官网下载后解压运行）",
          "Official Telegram (download from the website)",
          type="web", url="https://desktop.telegram.org/",
          check_cmd="telegram-desktop"),
    _item("common", "Discord", "Discord",
          "游戏语音和社区聊天", "Voice chat and communities for gamers",
          type="deb", file="discord.deb", check_pkg="discord",
          url="https://discord.com/api/download?platform=linux&format=deb"),
    _item("common", "Thunderbird 邮件", "Thunderbird Mail",
          "收发邮件、管理多个邮箱", "Email client for multiple accounts",
          type="apt", pkgs=["thunderbird"], check_cmd="thunderbird"),
    _item("common", "Obsidian 笔记", "Obsidian",
          "本地优先的双链笔记软件", "Local-first linked notes app",
          type="deb", file="obsidian.deb", check_pkg="obsidian",
          url="https://github.com/obsidianmd/obsidian-releases/releases/download/v1.15.1/obsidian_1.15.1_amd64.deb"),
    _item("common", "qBittorrent 下载", "qBittorrent",
          "下载种子和磁力链接", "Torrent and magnet link downloader",
          type="apt", pkgs=["qbittorrent"], check_pkg="qbittorrent"),
    _item("common", "Flameshot 截图", "Flameshot",
          "截图后直接标注、打码", "Screenshot tool with annotation",
          type="apt", pkgs=["flameshot"], check_pkg="flameshot"),
    # ---- 中文环境 ----
    _item("chinese", "Fcitx5 拼音输入法", "Fcitx5 Pinyin input",
          "打中文必备，Ctrl+空格切换中英文",
          "Chinese pinyin input; switch with Ctrl+Space",
          type="apt", pkgs=["fcitx5", "fcitx5-chinese-addons"],
          check_pkg="fcitx5", post=["im-config", "-n", "fcitx5"],
          note_zh="装完注销重新登录，在「Fcitx 5 配置」里添加拼音",
          note_en="Log out and back in, then add Pinyin in Fcitx 5 Configuration"),
    _item("chinese", "Rime 输入法", "Rime input",
          "可高度定制的中文输入法引擎",
          "Highly customizable Chinese input engine",
          type="apt", pkgs=["fcitx5-rime"], check_pkg="fcitx5-rime",
          note_zh="装完在「Fcitx 5 配置」里添加 Rime",
          note_en="Add Rime in Fcitx 5 Configuration after installing"),
    _item("chinese", "思源黑体", "Noto Sans CJK font",
          "中文显示更清晰，不缺字", "Clear Chinese font, no missing glyphs",
          type="apt", pkgs=["fonts-noto-cjk"], check_pkg="fonts-noto-cjk"),
    _item("chinese", "文泉驿微米黑", "WenQuanYi Micro Hei font",
          "轻量中文字体", "Lightweight Chinese font",
          type="apt", pkgs=["fonts-wqy-microhei"],
          check_pkg="fonts-wqy-microhei"),
    _item("chinese", "中文语言包", "Chinese language pack",
          "让系统和软件界面显示中文",
          "Chinese translations for the system and apps",
          type="apt", pkgs=["language-pack-zh-hans"],
          check_pkg="language-pack-zh-hans"),
    # ---- 办公学习 ----
    _item("office", "LibreOffice 办公套件", "LibreOffice",
          "文档、表格、演示，兼容 Office 文件",
          "Documents, spreadsheets and slides, Office-compatible",
          type="apt", pkgs=["libreoffice"], check_pkg="libreoffice-writer"),
    _item("office", "WPS Office", "WPS Office",
          "国产办公软件（官网下载 deb 后双击安装）",
          "Popular office suite (download the .deb from the website)",
          type="web", url="https://linux.wps.cn/", check_pkg="wps-office"),
    _item("office", "Okular PDF 阅读", "Okular PDF reader",
          "看 PDF、做标注", "Read and annotate PDFs",
          type="apt", pkgs=["okular"], check_pkg="okular"),
    _item("office", "Calibre 电子书", "Calibre e-books",
          "管理电子书、转换格式", "Manage e-books and convert formats",
          type="apt", pkgs=["calibre"], check_pkg="calibre"),
    _item("office", "Anki 记忆卡片", "Anki flashcards",
          "背单词、复习知识点的神器",
          "Spaced-repetition flashcards for studying",
          type="apt", pkgs=["anki"], check_pkg="anki"),
    _item("office", "Zotero 文献管理", "Zotero",
          "管理论文和参考文献（官网下载）",
          "Reference manager for papers (download from the website)",
          type="web", url="https://www.zotero.org/download/",
          check_cmd="zotero"),
    # ---- 影音创作 ----
    _item("media", "VLC 播放器", "VLC player",
          "什么格式都能播的视频播放器", "Plays almost any video format",
          type="apt", pkgs=["vlc"], check_pkg="vlc"),
    _item("media", "MPV 播放器", "MPV player",
          "轻量流畅的视频播放器", "Lightweight, smooth video player",
          type="apt", pkgs=["mpv"], check_pkg="mpv"),
    _item("media", "OBS Studio 直播录屏", "OBS Studio",
          "直播推流和录制屏幕", "Live streaming and screen recording",
          type="apt", pkgs=["obs-studio"], check_pkg="obs-studio"),
    _item("media", "Kdenlive 视频剪辑", "Kdenlive video editor",
          "免费的专业视频剪辑软件", "Free professional video editor",
          type="apt", pkgs=["kdenlive"], check_pkg="kdenlive"),
    _item("media", "Audacity 录音编辑", "Audacity",
          "录音和音频剪辑", "Record and edit audio",
          type="apt", pkgs=["audacity"], check_pkg="audacity"),
    _item("media", "Blender 3D 建模", "Blender 3D",
          "3D 建模、动画和渲染", "3D modeling, animation and rendering",
          type="apt", pkgs=["blender"], check_pkg="blender"),
    _item("media", "Inkscape 矢量绘图", "Inkscape",
          "画 Logo 和矢量插图", "Vector graphics and logo design",
          type="apt", pkgs=["inkscape"], check_pkg="inkscape"),
    _item("media", "Krita 绘画", "Krita painting",
          "数字绘画和插画", "Digital painting and illustration",
          type="apt", pkgs=["krita"], check_pkg="krita"),
    _item("media", "GIMP 修图", "GIMP",
          "免费图片编辑，功能接近 Photoshop",
          "Free image editor, close to Photoshop in features",
          type="apt", pkgs=["gimp"], check_pkg="gimp"),
    _item("media", "HandBrake 视频转码", "HandBrake",
          "压缩和转换视频格式", "Compress and convert videos",
          type="apt", pkgs=["handbrake"], check_pkg="handbrake"),
    _item("media", "Spotify 音乐", "Spotify",
          "在线听歌（官网按说明安装）",
          "Music streaming (install via the official guide)",
          type="web", url="https://www.spotify.com/download/linux/",
          check_pkg="spotify-client"),
    _item("media", "Rhythmbox 音乐播放", "Rhythmbox",
          "本地音乐库播放器", "Local music library player",
          type="apt", pkgs=["rhythmbox"], check_pkg="rhythmbox"),
    _item("media", "Shotwell 照片管理", "Shotwell",
          "整理和简单修整照片", "Organize and lightly edit photos",
          type="apt", pkgs=["shotwell"], check_pkg="shotwell"),
    # ---- 开发工具 ----
    _item("dev", "Visual Studio Code", "Visual Studio Code",
          "写代码用的编辑器", "Code editor by Microsoft",
          type="deb", file="vscode.deb", check_pkg="code",
          url="https://code.visualstudio.com/sha/download?build=stable&os=linux-deb-x64"),
    _item("dev", "Git 版本管理", "Git",
          "代码版本管理，程序员必备", "Version control, a must for developers",
          type="apt", pkgs=["git"], check_pkg="git"),
    _item("dev", "Docker 容器", "Docker",
          "用容器跑应用和服务", "Run apps and services in containers",
          type="apt", pkgs=["docker.io"], check_pkg="docker.io",
          note_zh="装完注销重新登录后生效",
          note_en="Log out and back in for it to take effect"),
    _item("dev", "Node.js + npm", "Node.js + npm",
          "跑 JavaScript 和前端项目", "Run JavaScript and front-end projects",
          type="apt", pkgs=["nodejs", "npm"], check_cmd="node"),
    _item("dev", "Python pip", "Python pip",
          "给 Python 安装第三方库", "Install third-party Python libraries",
          type="apt", pkgs=["python3-pip"], check_pkg="python3-pip"),
    _item("dev", "OpenJDK (Java)", "OpenJDK (Java)",
          "Java 开发和运行环境", "Java development and runtime",
          type="apt", pkgs=["default-jdk"], check_cmd="javac"),
    _item("dev", "FileZilla 传文件", "FileZilla",
          "FTP/SFTP 上传下载文件", "FTP/SFTP file transfers",
          type="apt", pkgs=["filezilla"], check_pkg="filezilla"),
    _item("dev", "Remmina 远程桌面", "Remmina remote desktop",
          "远程连接 Windows 和 Linux 桌面",
          "Remote desktop for Windows and Linux",
          type="apt", pkgs=["remmina"], check_pkg="remmina"),
    _item("dev", "VirtualBox 虚拟机", "VirtualBox",
          "在 Linux 里再装一个系统", "Run another OS inside Linux",
          type="apt", pkgs=["virtualbox"], check_pkg="virtualbox"),
    _item("dev", "Wine", "Wine",
          "在 Linux 上运行部分 Windows 软件",
          "Run some Windows software on Linux",
          type="apt", pkgs=["wine"], check_cmd="wine"),
    _item("dev", "Vim 编辑器", "Vim editor",
          "终端里的经典文本编辑器", "Classic terminal text editor",
          type="apt", pkgs=["vim"], check_pkg="vim"),
    _item("dev", "编译工具链", "Build tools",
          "gcc、make 等编译必备工具", "gcc, make and other build essentials",
          type="apt", pkgs=["build-essential"], check_pkg="build-essential"),
    # ---- 游戏娱乐 ----
    _item("games", "Steam 游戏平台", "Steam",
          "买游戏、玩游戏的平台", "Buy and play games",
          type="deb", file="steam.deb", check_cmd="steam",
          url="https://cdn.akamai.steamstatic.com/client/installer/steam.deb"),
    _item("games", "Lutris 游戏管理", "Lutris",
          "统一管理各平台游戏", "Manage games from all platforms in one place",
          type="apt", pkgs=["lutris"], check_pkg="lutris"),
    # ---- 系统工具 ----
    _item("system", "Timeshift 系统备份", "Timeshift backup",
          "给系统拍快照，出问题一键还原",
          "System snapshots; restore when something breaks",
          type="apt", pkgs=["timeshift"], check_pkg="timeshift"),
    _item("system", "htop 任务查看", "htop",
          "看 CPU、内存被谁占了", "See what is using CPU and memory",
          type="apt", pkgs=["htop"], check_pkg="htop"),
    _item("system", "neofetch 系统信息", "neofetch",
          "一键显示系统配置信息", "Show system info at a glance",
          type="apt", pkgs=["neofetch"], check_pkg="neofetch"),
    _item("system", "解压工具", "Archive tools",
          "解压 zip、7z、rar 等压缩包", "Extract zip, 7z, rar and more",
          type="apt", pkgs=["p7zip-full", "unrar"],
          check_pkgs=["p7zip-full", "unrar"]),
    _item("system", "归档管理器", "Archive manager",
          "图形界面压缩和解压文件", "Compress and extract files graphically",
          type="apt", pkgs=["file-roller"], check_pkg="file-roller"),
    _item("system", "GParted 分区工具", "GParted",
          "调整硬盘分区大小", "Resize and manage disk partitions",
          type="apt", pkgs=["gparted"], check_pkg="gparted"),
    _item("system", "BleachBit 清理", "BleachBit cleaner",
          "清理缓存和垃圾文件", "Clean caches and junk files",
          type="apt", pkgs=["bleachbit"], check_pkg="bleachbit"),
    _item("system", "Synaptic 软件包管理", "Synaptic",
          "图形化管理所有软件包", "Graphical package management",
          type="apt", pkgs=["synaptic"], check_pkg="synaptic"),
    _item("system", "GNOME 优化工具", "GNOME Tweaks",
          "调整桌面外观和行为", "Tweak desktop appearance and behavior",
          type="apt", pkgs=["gnome-tweaks"], check_pkg="gnome-tweaks"),
    _item("system", "防火墙 (gufw)", "Firewall (gufw)",
          "图形界面管理防火墙规则", "Manage firewall rules graphically",
          type="apt", pkgs=["gufw"], check_pkg="gufw"),
    _item("system", "Xfce 桌面增强包", "Xfce goodies",
          "给 Xfce 桌面补齐常用小工具", "Extra utilities for the Xfce desktop",
          type="apt", pkgs=["xfce4-goodies"], check_pkg="xfce4-goodies"),
]

CSS = b"""
window { background-color: #f5f5f7; }
.sidebar { background-color: #ececf0; border-right: 1px solid #d9d9de; }
.sidebar button {
    background: transparent; border: none; box-shadow: none;
    padding: 10px 16px; margin: 2px 10px; border-radius: 8px;
    color: #333338; font-size: 14px;
}
.sidebar button:hover { background-color: #e0e0e6; }
.sidebar button.active { background-color: #ffffff; color: #1a1a1e; font-weight: bold; }
.title { font-size: 20px; font-weight: bold; color: #1a1a1e; }
.subtitle { font-size: 12px; color: #8a8a93; }
.card {
    background-color: #ffffff; border: 1px solid #e3e3e8;
    border-radius: 12px; padding: 14px 16px; margin: 6px 0;
}
.card-name { font-size: 15px; font-weight: bold; color: #1a1a1e; }
.card-desc { font-size: 12px; color: #6e6e78; }
.status-ok { font-size: 12px; color: #1d9e57; }
.status-no { font-size: 12px; color: #a0a0a8; }
.install-btn {
    background-color: #2563eb; color: #ffffff; border: none;
    border-radius: 8px; padding: 6px 18px; font-size: 13px;
    box-shadow: none; text-shadow: none;
}
.install-btn:hover { background-color: #1d4fd0; }
.install-btn:disabled { background-color: #c9d6f5; color: #ffffff; }
.done-btn {
    background-color: #eef1f6; color: #8a8a93; border: none;
    border-radius: 8px; padding: 6px 18px; font-size: 13px; box-shadow: none;
}
.logview { background-color: #1c1c20; color: #d6d6dc; font-family: monospace; font-size: 11px; }
"""


def load_config():
    cfg = {"lang": "zh", "auto_check": True}
    try:
        with open(CONFIG_PATH, encoding="utf-8") as fh:
            cfg.update(json.load(fh))
    except (OSError, ValueError):
        pass
    if cfg.get("lang") not in ("zh", "en"):
        cfg["lang"] = "zh"
    return cfg


def save_config(cfg):
    try:
        os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
        with open(CONFIG_PATH, "w", encoding="utf-8") as fh:
            json.dump(cfg, fh, ensure_ascii=False)
    except OSError:
        pass


def _pkg_installed(pkg):
    r = subprocess.run(["dpkg-query", "-W", "-f=${Status}", pkg],
                       capture_output=True, text=True)
    return "install ok installed" in r.stdout


def is_installed(item):
    pkgs = item.get("check_pkgs")
    if pkgs:
        return all(_pkg_installed(p) for p in pkgs)
    pkg = item.get("check_pkg")
    if pkg and _pkg_installed(pkg):
        return True
    cmd = item.get("check_cmd")
    if cmd and shutil.which(cmd):
        return True
    return False


def apt_install_cmd(targets):
    """一条 pkexec 命令完成：开 universe 源 + 刷新索引 + 安装。"""
    script = (
        "export DEBIAN_FRONTEND=noninteractive; "
        "if command -v add-apt-repository >/dev/null 2>&1; then "
        "add-apt-repository -y --no-update universe; fi; "
        "apt-get update || true; "
        "apt-get install -y " + " ".join(shlex.quote(t) for t in targets)
    )
    return ["pkexec", "sh", "-c", script]


def _version_tuple(v):
    parts = []
    for p in v.lstrip("v").split("."):
        digits = "".join(c for c in p if c.isdigit())
        parts.append(int(digits) if digits else 0)
    return tuple(parts)


class Manager(Gtk.Window):
    def __init__(self):
        self.cfg = load_config()
        self.lang = self.cfg["lang"]
        super().__init__(title=self.s("app"))
        self.set_default_size(880, 600)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.busy = False
        self.current_cat = CATEGORIES[0][0]
        self.cat_buttons = {}
        self.update_info = None      # (version, notes, deb_url)
        self.update_status = ""      # 设置页状态文字（已本地化时重算）
        self.update_state = "idle"   # idle/checking/latest/new/error

        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(
            self.get_screen(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

        root = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        self.add(root)

        # 左侧栏
        sidebar = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        sidebar.get_style_context().add_class("sidebar")
        sidebar.set_size_request(190, -1)
        self.logo = Gtk.Label(xalign=0)
        self.logo.get_style_context().add_class("title")
        self.logo.set_margin_start(18)
        self.logo.set_margin_top(18)
        self.logo.set_margin_bottom(4)
        sidebar.pack_start(self.logo, False, False, 0)
        self.tagline = Gtk.Label(xalign=0)
        self.tagline.get_style_context().add_class("subtitle")
        self.tagline.set_margin_start(18)
        self.tagline.set_margin_bottom(16)
        self.tagline.set_line_wrap(True)
        sidebar.pack_start(self.tagline, False, False, 0)

        cat_scroll = Gtk.ScrolledWindow()
        cat_scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        cat_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        for key, _zh, _en in CATEGORIES:
            btn = Gtk.Button(label=" ")
            btn.get_child().set_xalign(0)
            btn.connect("clicked", self.on_cat, key)
            cat_box.pack_start(btn, False, False, 0)
            self.cat_buttons[key] = btn
        cat_scroll.add(cat_box)
        sidebar.pack_start(cat_scroll, True, True, 0)

        # 侧边栏底部：语言快捷切换 + 设置入口
        lang_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        lang_box.set_margin_start(10)
        lang_box.set_margin_end(10)
        self.btn_zh = Gtk.Button(label="中文")
        self.btn_en = Gtk.Button(label="English")
        self.btn_zh.connect("clicked", lambda _b: self.set_lang("zh"))
        self.btn_en.connect("clicked", lambda _b: self.set_lang("en"))
        lang_box.pack_start(self.btn_zh, True, True, 2)
        lang_box.pack_start(self.btn_en, True, True, 2)
        sidebar.pack_start(lang_box, False, False, 4)
        self.btn_settings = Gtk.Button(label=" ")
        self.btn_settings.get_child().set_xalign(0)
        self.btn_settings.connect("clicked", self.on_cat, "settings")
        sidebar.pack_start(self.btn_settings, False, False, 8)
        root.pack_start(sidebar, False, False, 0)

        # 右侧
        right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        right.set_margin_start(18)
        right.set_margin_end(18)
        right.set_margin_top(16)
        right.set_margin_bottom(12)
        root.pack_start(right, True, True, 0)

        self.cat_title = Gtk.Label(label="", xalign=0)
        self.cat_title.get_style_context().add_class("title")
        right.pack_start(self.cat_title, False, False, 6)

        self.search = Gtk.SearchEntry()
        self.search.connect("search-changed", lambda _e: self.refresh())
        right.pack_start(self.search, False, False, 8)

        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.card_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        scroll.add(self.card_box)
        right.pack_start(scroll, True, True, 0)

        self.log_label = Gtk.Label(xalign=0)
        self.log_label.get_style_context().add_class("subtitle")
        self.log_label.set_margin_top(10)
        right.pack_start(self.log_label, False, False, 4)
        log_scroll = Gtk.ScrolledWindow()
        log_scroll.set_size_request(-1, 110)
        log_scroll.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        self.log_view = Gtk.TextView()
        self.log_view.set_editable(False)
        self.log_view.get_style_context().add_class("logview")
        self.log_buf = self.log_view.get_buffer()
        log_scroll.add(self.log_view)
        right.pack_start(log_scroll, False, False, 0)

        self.apply_lang()
        self.log(self.s("welcome"))
        if self.cfg.get("auto_check", True):
            threading.Thread(target=self.check_update,
                             args=(True,), daemon=True).start()

    # ---------- 语言 ----------
    def s(self, key):
        return STR[self.lang][key]

    def cat_name(self, key):
        for k, zh, en in CATEGORIES:
            if k == key:
                return zh if self.lang == "zh" else en
        return self.s("settings")

    def item_name(self, item):
        return item["name_zh"] if self.lang == "zh" else item["name_en"]

    def item_desc(self, item):
        return item["desc_zh"] if self.lang == "zh" else item["desc_en"]

    def set_lang(self, lang):
        if lang == self.lang:
            return
        self.lang = lang
        self.cfg["lang"] = lang
        save_config(self.cfg)
        self.apply_lang()

    def apply_lang(self):
        self.set_title(self.s("app"))
        self.logo.set_text(self.s("logo"))
        self.tagline.set_text(self.s("tagline"))
        for key, btn in self.cat_buttons.items():
            n = sum(1 for i in ITEMS if i["cat"] == key)
            btn.set_label(self.cat_name(key)
                          + self.s("count_suffix").format(n=n))
        self.btn_settings.set_label(self.s("settings"))
        for btn, lang in ((self.btn_zh, "zh"), (self.btn_en, "en")):
            ctx = btn.get_style_context()
            if lang == self.lang:
                ctx.add_class("active")
            else:
                ctx.remove_class("active")
        self.search.set_placeholder_text(self.s("search"))
        self.log_label.set_text(self.s("log_title"))
        self.refresh()

    # ---------- 界面 ----------
    def on_cat(self, _btn, cat):
        self.current_cat = cat
        self.search.set_text("")
        self.refresh()

    def refresh(self):
        for name, btn in list(self.cat_buttons.items()) + \
                [("settings", self.btn_settings)]:
            ctx = btn.get_style_context()
            if name == self.current_cat:
                ctx.add_class("active")
            else:
                ctx.remove_class("active")
        for child in self.card_box.get_children():
            self.card_box.remove(child)
        query = self.search.get_text().strip().lower()
        if self.current_cat == "settings" and not query:
            self.cat_title.set_text(self.s("settings"))
            self.card_box.pack_start(self.make_settings(), False, False, 0)
        elif query:
            hits = [i for i in ITEMS
                    if query in i["name_zh"].lower()
                    or query in i["name_en"].lower()
                    or query in i["desc_zh"].lower()
                    or query in i["desc_en"].lower()]
            self.cat_title.set_text(
                self.s("search_results").format(n=len(hits)))
            if not hits:
                lbl = Gtk.Label(label=self.s("no_results"), xalign=0)
                lbl.get_style_context().add_class("subtitle")
                self.card_box.pack_start(lbl, False, False, 8)
            for item in hits:
                self.card_box.pack_start(self.make_card(item),
                                         False, False, 0)
        else:
            items = [i for i in ITEMS if i["cat"] == self.current_cat]
            self.cat_title.set_text(
                self.cat_name(self.current_cat)
                + self.s("count_suffix").format(n=len(items)))
            for item in items:
                self.card_box.pack_start(self.make_card(item),
                                         False, False, 0)
        self.card_box.show_all()

    def make_card(self, item):
        installed = is_installed(item)
        card = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        card.get_style_context().add_class("card")

        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        name = Gtk.Label(label=self.item_name(item), xalign=0)
        name.get_style_context().add_class("card-name")
        desc = Gtk.Label(label=self.item_desc(item), xalign=0)
        desc.get_style_context().add_class("card-desc")
        desc.set_line_wrap(True)
        texts.pack_start(name, False, False, 2)
        texts.pack_start(desc, False, False, 0)
        card.pack_start(texts, True, True, 0)

        status = Gtk.Label(
            label=self.s("installed") if installed
            else self.s("not_installed"))
        status.get_style_context().add_class(
            "status-ok" if installed else "status-no")
        status.set_margin_end(14)
        status.set_valign(Gtk.Align.CENTER)
        card.pack_start(status, False, False, 0)

        if installed:
            label = self.s("btn_done")
        elif item["type"] == "web":
            label = self.s("btn_web")
        else:
            label = self.s("btn_install")
        btn = Gtk.Button(label=label)
        btn.get_style_context().add_class(
            "done-btn" if installed else "install-btn")
        btn.set_sensitive(not installed
                          and (not self.busy or item["type"] == "web"))
        btn.set_valign(Gtk.Align.CENTER)
        btn.connect("clicked", self.on_install, item)
        card.pack_start(btn, False, False, 0)
        return card

    # ---------- 设置 / 更新 ----------
    def make_settings(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)

        def row(title, widget=None):
            card = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
            card.get_style_context().add_class("card")
            lbl = Gtk.Label(label=title, xalign=0)
            lbl.get_style_context().add_class("card-name")
            lbl.set_line_wrap(True)
            card.pack_start(lbl, True, True, 0)
            if widget is not None:
                widget.set_valign(Gtk.Align.CENTER)
                card.pack_start(widget, False, False, 0)
            box.pack_start(card, False, False, 0)
            return card

        row(f"{self.s('set_version')}：v{VERSION}")

        status_text = {
            "idle": "", "checking": self.s("set_checking"),
            "latest": self.s("set_latest").format(v=VERSION),
            "new": self.s("set_new").format(
                v=self.update_info[0]) if self.update_info else "",
            "error": self.update_status,
        }[self.update_state]
        check_btn = Gtk.Button(label=self.s("set_check"))
        check_btn.get_style_context().add_class("install-btn")
        check_btn.set_sensitive(self.update_state != "checking"
                                and not self.busy)
        check_btn.connect(
            "clicked",
            lambda _b: threading.Thread(
                target=self.check_update, args=(False,),
                daemon=True).start())
        row(status_text or self.s("set_check"), check_btn)

        if self.update_state == "new" and self.update_info:
            _v, notes, deb_url = self.update_info
            if notes:
                note_lbl = Gtk.Label(label=notes[:300], xalign=0)
                note_lbl.get_style_context().add_class("card-desc")
                note_lbl.set_line_wrap(True)
                note_lbl.set_margin_start(16)
                note_lbl.set_margin_end(16)
                box.pack_start(note_lbl, False, False, 4)
            if deb_url:
                dl_btn = Gtk.Button(label=self.s("set_download"))
                dl_btn.get_style_context().add_class("install-btn")
                dl_btn.set_sensitive(not self.busy)
                dl_btn.connect("clicked", self.on_self_update)
                row(self.s("set_new").format(v=_v), dl_btn)

        auto = Gtk.Switch()
        auto.set_active(bool(self.cfg.get("auto_check", True)))
        auto.connect("notify::active", self.on_auto_toggle)
        row(self.s("set_auto"), auto)

        lang_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        b_zh = Gtk.Button(label="中文")
        b_en = Gtk.Button(label="English")
        for b, lang in ((b_zh, "zh"), (b_en, "en")):
            b.get_style_context().add_class(
                "install-btn" if lang == self.lang else "done-btn")
            b.connect("clicked", lambda _b, l=lang: self.set_lang(l))
            lang_box.pack_start(b, False, False, 2)
        row(self.s("set_lang"), lang_box)
        return box

    def on_auto_toggle(self, switch, _param):
        self.cfg["auto_check"] = switch.get_active()
        save_config(self.cfg)

    def check_update(self, silent):
        if not silent:
            self.update_state = "checking"
            GLib.idle_add(self.refresh)
        try:
            req = urllib.request.Request(
                UPDATE_API, headers={"User-Agent": "cay-linux-manager"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.load(resp)
            tag = data.get("tag_name", "")
            latest = tag.lstrip("v")
            notes = (data.get("body") or "").strip()
            deb_url = ""
            for asset in data.get("assets", []):
                if asset.get("name", "").endswith(".deb"):
                    deb_url = asset.get("browser_download_url", "")
                    break
            if _version_tuple(latest) > _version_tuple(VERSION):
                self.update_info = (latest, notes, deb_url)
                self.update_state = "new"
                self.log(self.s("set_new_log").format(v=latest))
            else:
                self.update_info = None
                self.update_state = "latest"
                if not silent:
                    self.log(self.s("set_latest").format(v=VERSION))
        except Exception as exc:  # noqa: BLE001
            self.update_state = "error"
            self.update_status = self.s("set_net_fail").format(exc=exc)
            if not silent:
                self.log(self.update_status)
        GLib.idle_add(self.refresh)

    def on_self_update(self, _btn):
        if self.busy or not self.update_info:
            return
        version, _notes, deb_url = self.update_info
        item = dict(cat="settings", type="deb", url=deb_url,
                    file=f"cay-linux-manager_{version}_all.deb",
                    name_zh=f"Cay Linux 管家 v{version}",
                    name_en=f"Cay Linux Manager v{version}",
                    desc_zh="", desc_en="", check_pkg="cay-linux-manager")
        self.log(self.s("set_updating").format(v=version))
        self.busy = True
        self.refresh()
        threading.Thread(target=self.install_worker, args=(item,),
                         daemon=True).start()

    # ---------- 日志 ----------
    def log(self, text):
        try:
            log_path = os.path.expanduser("~/.cache/cay-manager.log")
            os.makedirs(os.path.dirname(log_path), exist_ok=True)
            with open(log_path, "a", encoding="utf-8") as fh:
                fh.write(text.rstrip("\n") + "\n")
        except OSError:
            pass

        def _append():
            end = self.log_buf.get_end_iter()
            self.log_buf.insert(end, text.rstrip("\n") + "\n")
            mark = self.log_buf.create_mark(
                None, self.log_buf.get_end_iter(), False)
            self.log_view.scroll_mark_onscreen(mark)
            return False
        GLib.idle_add(_append)

    # ---------- 安装 ----------
    def on_install(self, _btn, item):
        if item["type"] == "web":
            self.log(self.s("open_web").format(name=self.item_name(item)))
            subprocess.Popen(["xdg-open", item["url"]])
            return
        if self.busy:
            return
        self.busy = True
        self.refresh()
        threading.Thread(target=self.install_worker, args=(item,),
                         daemon=True).start()

    def run_cmd(self, cmd):
        self.log("$ " + " ".join(cmd))
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True)
        for line in proc.stdout:
            self.log(line)
        proc.wait()
        return proc.returncode

    def install_worker(self, item):
        name = self.item_name(item)
        try:
            self.log(self.s("start").format(name=name))
            if item["type"] == "apt":
                self.log(self.s("preparing"))
                code = self.run_cmd(apt_install_cmd(item["pkgs"]))
            else:  # deb
                os.makedirs(DOWNLOAD_DIR, exist_ok=True)
                path = os.path.join(DOWNLOAD_DIR, item["file"])
                self.log(self.s("downloading"))
                code = self.run_cmd(
                    ["curl", "-sS", "-L", "--fail", "-o", path,
                     item["url"]])
                if code == 0:
                    self.log(self.s("dl_done"))
                    code = self.run_cmd(apt_install_cmd([path]))
                else:
                    self.log(self.s("dl_fail"))
            if code == 0 and item.get("post"):
                self.run_cmd(item["post"])
            if code == 0 and is_installed(item):
                self.log(self.s("done").format(name=name))
                note = item.get("note_zh" if self.lang == "zh"
                                else "note_en")
                if note:
                    self.log(self.s("note_prefix") + note)
            elif code == 0:
                self.log(self.s("not_detected").format(name=name))
            else:
                self.log(self.s("failed").format(name=name, code=code))
                if code in (126, 127):
                    self.log(self.s("auth_hint"))
        except Exception as exc:  # noqa: BLE001
            self.log(self.s("error").format(exc=exc))
        finally:
            self.busy = False
            GLib.idle_add(self.refresh)


def main():
    win = Manager()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
