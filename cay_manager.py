#!/usr/bin/env python3
"""Cay Linux Hub（原 Cay Linux 管家）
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

VERSION = "1.4.0"
DOWNLOAD_DIR = os.path.expanduser("~/Downloads/cay-manager")
CONFIG_PATH = os.path.expanduser("~/.config/cay-linux-manager/config.json")
UPDATE_API = ("https://api.github.com/repos/chengzihang0531-ctrl/"
              "cay-linux-hub/releases/latest")

# ---------- 界面文案（中/英两套，切换不残留） ----------
STR = {
    "zh": dict(
        app="Cay Linux Hub", logo="Cay Linux Hub", tagline="Linux 新手一键配置",
        settings="设置", search="搜索软件…", log_title="安装日志",
        installed="● 已安装", not_installed="○ 未安装",
        btn_install="安装", btn_done="已安装", btn_web="打开官网",
        welcome="欢迎使用 Cay Linux Hub。点「安装」即可，安装时会弹出密码框，输入你的开机密码。",
        open_web="打开官网下载页：{name}，按官网说明下载安装",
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
        set_distro="当前系统",
        support_full="完整支持", support_basic="基本支持",
        support_exp="实验性支持", support_none="暂不支持自动安装",
        btn_unsupported="暂不支持",
        unsupported_reason="该软件在当前系统上没有可自动安装的版本，可到官网查看",
        flatpak_via="通过 Flatpak 安装（跨发行版）",
        flatpak_missing="需要先安装 Flatpak 才能用此方式",
        distro_detected="检测到系统：{name}（{level}，包管理器 {pm}）",
        update_web="新版本需到 GitHub 发布页手动下载对应安装包",
        batch_selected="已选 {n} 项",
        batch_install="批量安装",
        batch_clear="清空选择",
        batch_select_cat="全选本类",
        batch_clear_cat="清空本类",
        batch_select_results="全选搜索结果",
        batch_clear_results="清空搜索结果",
        batch_title="确认批量安装",
        batch_intro="将按下面的分组依次安装。同组软件合并成一条命令，管理员密码尽量只弹一次；单个失败不会中断其他软件。",
        batch_group_native="系统软件源（合并安装）",
        batch_group_file="官方安装包（下载后合并安装）",
        batch_group_flatpak="Flatpak（合并安装）",
        batch_group_web="需到官网手动下载/打开网页版（不会自动打开浏览器）",
        batch_group_skip="跳过",
        batch_skip_installed="{name}（已安装）",
        batch_skip_unsupported="{name}（当前系统不支持自动安装）",
        batch_confirm="开始安装",
        batch_cancel="取消",
        batch_none="没有可自动安装的软件，请重新勾选。",
        batch_start="开始批量安装，共 {n} 项…",
        batch_current="正在安装：{name}",
        batch_progress="{done}/{total}",
        batch_cancel_btn="取消批量安装",
        batch_cancelling="正在取消：当前这一组装完就停…",
        batch_cancelled="已取消，剩余 {n} 项未安装。",
        batch_summary="批量安装完成：成功 {ok} 项，失败 {fail} 项，跳过 {skip} 项。",
        batch_ok_list="✔ 成功：{names}",
        batch_fail_list="✘ 失败：{names}",
        batch_skip_list="－ 跳过：{names}",
        batch_web_note="以下软件需要到官网手动下载，批量安装不会自动打开浏览器：{names}",
        batch_item_ok="✔ {name} 安装完成",
        batch_item_fail="✘ {name} 安装失败",
        batch_downloading="正在下载：{name}",
        site_link="官网",
    ),
    "en": dict(
        app="Cay Linux Hub", logo="Cay Linux Hub",
        tagline="One-click setup for Linux beginners",
        settings="Settings", search="Search apps…", log_title="Install log",
        installed="● Installed", not_installed="○ Not installed",
        btn_install="Install", btn_done="Installed", btn_web="Open website",
        welcome="Welcome to Cay Linux Hub. Click Install; "
                "enter your login password when prompted.",
        open_web="Opening the official download page for {name}; "
                 "follow the official instructions to install.",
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
        set_distro="Your system",
        support_full="Full support", support_basic="Basic support",
        support_exp="Experimental", support_none="Auto-install not supported yet",
        btn_unsupported="Not supported",
        unsupported_reason="No auto-installable build for your system; "
                           "check the official website",
        flatpak_via="Installs via Flatpak (cross-distro)",
        flatpak_missing="Flatpak must be installed first for this method",
        distro_detected="Detected system: {name} ({level}, package manager: {pm})",
        update_web="Download the package for your system from the GitHub release page",
        batch_selected="{n} selected",
        batch_install="Batch install",
        batch_clear="Clear selection",
        batch_select_cat="Select all in category",
        batch_clear_cat="Clear category",
        batch_select_results="Select all results",
        batch_clear_results="Clear results",
        batch_title="Confirm batch install",
        batch_intro="Apps will be installed group by group. Apps in the same group share one command so the admin password is asked once where possible; one failure does not stop the rest.",
        batch_group_native="System packages (installed together)",
        batch_group_file="Official packages (downloaded, then installed together)",
        batch_group_flatpak="Flatpak (installed together)",
        batch_group_web="Manual download / web version (browser will not open automatically)",
        batch_group_skip="Skipped",
        batch_skip_installed="{name} (already installed)",
        batch_skip_unsupported="{name} (auto-install not supported on this system)",
        batch_confirm="Start installing",
        batch_cancel="Cancel",
        batch_none="Nothing here can be auto-installed. Please change your selection.",
        batch_start="Starting batch install of {n} apps…",
        batch_current="Installing: {name}",
        batch_progress="{done}/{total}",
        batch_cancel_btn="Cancel batch",
        batch_cancelling="Cancelling: will stop after the current group…",
        batch_cancelled="Cancelled. {n} apps were not installed.",
        batch_summary="Batch install finished: {ok} succeeded, {fail} failed, {skip} skipped.",
        batch_ok_list="✔ Succeeded: {names}",
        batch_fail_list="✘ Failed: {names}",
        batch_skip_list="－ Skipped: {names}",
        batch_web_note="These need a manual download from the official website; batch install does not open the browser for them: {names}",
        batch_item_ok="✔ {name} installed",
        batch_item_fail="✘ {name} failed to install",
        batch_downloading="Downloading: {name}",
        site_link="Official site",
    ),
}

CATEGORIES = [
    ("common", "常用软件", "Common apps"),
    ("global", "国际常用", "Global apps"),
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
    _item("common", "Brave 浏览器", "Brave browser",
          "自带广告拦截的浏览器", "Browser with built-in ad blocking",
          type="flatpak", url="https://brave.com/download/",
          site="https://brave.com/", check_cmd="brave-browser"),
    _item("common", "Syncthing 文件同步", "Syncthing",
          "多台设备自动同步文件夹",
          "Automatically sync folders between your devices",
          type="apt", pkgs=["syncthing"], check_pkg="syncthing",
          site="https://syncthing.net/"),
    _item("common", "Vivaldi 浏览器", "Vivaldi browser",
          "可高度定制的浏览器", "Highly customizable browser",
          type="deb", file="vivaldi.deb", check_pkg="vivaldi-stable",
          url="https://downloads.vivaldi.com/stable/vivaldi-stable_amd64.deb",
          site="https://vivaldi.com/"),
    _item("common", "Microsoft Edge", "Microsoft Edge",
          "微软浏览器（官网下载 deb 后双击安装）",
          "Microsoft browser (download the .deb from the website)",
          type="web", url="https://www.microsoft.com/en-us/edge/download",
          site="https://www.microsoft.com/en-us/edge",
          check_cmd="microsoft-edge"),
    _item("common", "Bitwarden 密码管理", "Bitwarden",
          "跨平台密码管理器", "Cross-platform password manager",
          type="deb", file="bitwarden.deb", check_pkg="bitwarden",
          url="https://vault.bitwarden.com/download/?app=desktop&platform=linux&variant=deb",
          site="https://bitwarden.com/"),
    _item("common", "LocalSend 文件传输", "LocalSend",
          "局域网内手机电脑互传文件，像隔空投送",
          "Send files between phone and computer over LAN, like AirDrop",
          type="flatpak", url="https://localsend.org/download",
          site="https://localsend.org/"),
    _item("common", "Nextcloud 客户端", "Nextcloud client",
          "同步自建 Nextcloud 网盘文件",
          "Sync files with your Nextcloud server",
          type="apt", pkgs=["nextcloud-desktop"],
          check_pkg="nextcloud-desktop", site="https://nextcloud.com/"),
    _item("common", "钉钉", "DingTalk",
          "钉钉 Linux 官方版（官网下载 deb 后双击安装）",
          "Official DingTalk for Linux (download the .deb from the website)",
          type="web", url="https://www.dingtalk.com/download",
          site="https://www.dingtalk.com/"),
    _item("common", "飞书", "Feishu / Lark",
          "飞书 Linux 官方版（官网下载 deb 后双击安装）",
          "Official Feishu for Linux (download the .deb from the website)",
          type="web", url="https://www.feishu.cn/download",
          site="https://www.feishu.cn/"),
    _item("common", "腾讯会议", "Tencent Meeting",
          "腾讯会议 Linux 官方版（官网下载 deb 后双击安装）",
          "Official Tencent Meeting for Linux (download the .deb)",
          type="web", url="https://meeting.tencent.com/download/",
          site="https://meeting.tencent.com/"),
    _item("global", "WhatsApp 网页版", "WhatsApp Web",
          "官方无 Linux 桌面版，这是官方网页版入口",
          "No official Linux desktop app; this opens official WhatsApp Web",
          type="web", url="https://web.whatsapp.com/",
          site="https://www.whatsapp.com/"),
    _item("global", "Signal", "Signal",
          "注重隐私的加密聊天软件", "Private, encrypted messaging",
          type="flatpak", url="https://signal.org/download/",
          site="https://signal.org/", check_cmd="signal-desktop"),
    _item("global", "Element (Matrix)", "Element",
          "Matrix 协议聊天客户端，可自建服务器",
          "Matrix chat client; can use your own server",
          type="flatpak", url="https://element.io/download",
          site="https://element.io/", check_cmd="element-desktop"),
    _item("global", "Slack", "Slack",
          "团队协作聊天", "Team communication",
          type="flatpak", url="https://slack.com/downloads/linux",
          site="https://slack.com/", check_cmd="slack"),
    _item("global", "Zoom", "Zoom",
          "视频会议官方 Linux 版", "Official Zoom for Linux video meetings",
          type="deb", file="zoom.deb", check_pkg="zoom",
          url="https://zoom.us/client/latest/zoom_amd64.deb",
          site="https://zoom.us/"),
    _item("global", "Microsoft Teams 网页版", "Microsoft Teams (web)",
          "官方 Linux 桌面版已停，这是官方网页版入口",
          "Official Linux app discontinued; this opens Teams on the web",
          type="web", url="https://teams.microsoft.com/",
          site="https://www.microsoft.com/en-us/microsoft-teams/"),
    _item("global", "Notion 网页版", "Notion (web)",
          "官方无 Linux 版，这是官方网页版入口",
          "No official Linux app; this opens Notion on the web",
          type="web", url="https://www.notion.so/",
          site="https://www.notion.so/"),
    _item("global", "Proton Mail 网页版", "Proton Mail (web)",
          "加密邮箱官方网页版入口（不含 VPN）",
          "Encrypted email, official web version (no VPN)",
          type="web", url="https://mail.proton.me/",
          site="https://proton.me/mail"),
    _item("office", "Joplin 笔记", "Joplin notes",
          "开源笔记，可同步到网盘", "Open-source notes with sync",
          type="flatpak", url="https://joplinapp.org/",
          site="https://joplinapp.org/"),
    _item("office", "Logseq 笔记", "Logseq notes",
          "大纲式双链笔记", "Outliner-style linked notes",
          type="flatpak", url="https://logseq.com/",
          site="https://logseq.com/"),
    _item("office", "Typora", "Typora",
          "所见即所得 Markdown 编辑器", "WYSIWYG Markdown editor",
          type="flatpak", url="https://typora.io/",
          site="https://typora.io/"),
    _item("office", "MarkText", "MarkText",
          "免费开源 Markdown 编辑器",
          "Free open-source Markdown editor",
          type="flatpak", url="https://github.com/marktext/marktext",
          site="https://github.com/marktext/marktext"),
    _item("global", "YouTube", "YouTube",
          "打开 YouTube 网页版", "Open YouTube in your browser",
          type="web", url="https://www.youtube.com/",
          site="https://www.youtube.com/"),
    _item("global", "X (Twitter)", "X (Twitter)",
          "打开 X 网页版", "Open X in your browser",
          type="web", url="https://x.com/", site="https://x.com/"),
    _item("global", "Instagram", "Instagram",
          "打开 Instagram 网页版", "Open Instagram in your browser",
          type="web", url="https://www.instagram.com/",
          site="https://www.instagram.com/"),
    _item("global", "Netflix 网页版", "Netflix (web)",
          "打开 Netflix 网页版看剧", "Watch Netflix in your browser",
          type="web", url="https://www.netflix.com/",
          site="https://www.netflix.com/"),
    _item("global", "Disney+ 网页版", "Disney+ (web)",
          "打开 Disney+ 网页版看剧", "Watch Disney+ in your browser",
          type="web", url="https://www.disneyplus.com/",
          site="https://www.disneyplus.com/"),
    _item("office", "ONLYOFFICE 办公套件", "ONLYOFFICE",
          "界面像 Office 的办公套件",
          "Office suite with a Microsoft Office-like interface",
          type="deb", file="onlyoffice.deb",
          check_pkg="onlyoffice-desktopeditors",
          url="https://download.onlyoffice.com/install/desktop/editors/linux/onlyoffice-desktopeditors_amd64.deb",
          site="https://www.onlyoffice.com/"),
    _item("office", "Xmind 思维导图", "Xmind",
          "画思维导图", "Mind mapping",
          type="flatpak", url="https://xmind.app/",
          site="https://xmind.app/"),
    _item("office", "draw.io 画图", "draw.io",
          "画流程图、架构图", "Diagrams and flowcharts",
          type="flatpak", url="https://www.drawio.com/",
          site="https://www.drawio.com/"),
    _item("media", "Shotcut 视频剪辑", "Shotcut video editor",
          "免费视频剪辑，上手简单", "Free, easy video editor",
          type="apt", pkgs=["shotcut"], check_pkg="shotcut",
          site="https://shotcut.org/"),
    _item("media", "网易云音乐", "NetEase Cloud Music",
          "网易云音乐 Linux 官方版（官网下载）",
          "Official NetEase Cloud Music for Linux (website download)",
          type="web", url="https://music.163.com/",
          site="https://music.163.com/"),
    _item("media", "YesPlayMusic", "YesPlayMusic",
          "第三方网易云音乐播放器，界面清爽",
          "Third-party NetEase Cloud Music player with a clean UI",
          type="flatpak", url="https://github.com/qier222/YesPlayMusic",
          site="https://github.com/qier222/YesPlayMusic"),
    _item("dev", "Postman", "Postman",
          "调试 API 接口", "Test and debug APIs",
          type="flatpak", url="https://www.postman.com/",
          site="https://www.postman.com/"),
    _item("dev", "DBeaver 数据库", "DBeaver",
          "管理 MySQL、PostgreSQL 等数据库",
          "Manage MySQL, PostgreSQL and other databases",
          type="deb", file="dbeaver.deb", check_pkg="dbeaver-ce",
          url="https://dbeaver.io/files/dbeaver-ce_latest_amd64.deb",
          site="https://dbeaver.io/"),
    _item("dev", "RedisInsight", "RedisInsight",
          "Redis 图形化管理工具", "Graphical Redis manager",
          type="flatpak", url="https://redis.io/insight/",
          site="https://redis.io/insight/"),
    _item("games", "Heroic 游戏启动器", "Heroic Games Launcher",
          "在 Linux 上玩 Epic、GOG 游戏库的游戏",
          "Play your Epic and GOG library games on Linux",
          type="flatpak", url="https://heroicgameslauncher.com/",
          site="https://heroicgameslauncher.com/"),
    _item("system", "Motrix 下载器", "Motrix downloader",
          "下载工具，支持磁力、种子、HTTP",
          "Downloader for magnet, torrent and HTTP",
          type="flatpak", url="https://motrix.app/",
          site="https://motrix.app/"),
    _item("system", "aria2 下载工具", "aria2",
          "命令行下载工具，多线程加速",
          "Command-line downloader with multi-connection speed",
          type="apt", pkgs=["aria2"], check_pkg="aria2",
          site="https://aria2.github.io/"),
    _item("system", "Stacer 系统优化", "Stacer",
          "看系统状态、清理垃圾、管开机启动",
          "System monitor, cleaner and startup manager",
          type="apt", pkgs=["stacer"], check_pkg="stacer",
          site="https://github.com/oguzhaninan/Stacer"),
    _item("system", "Mission Center 任务管理器", "Mission Center",
          "像 Windows 任务管理器一样看 CPU、内存、显卡",
          "Windows Task Manager-style CPU, memory and GPU monitor",
          type="flatpak", url="https://missioncenter.io/",
          site="https://missioncenter.io/"),
    _item("system", "PeaZip 压缩工具", "PeaZip",
          "图形界面压缩解压，支持格式多",
          "Graphical archiver with many formats",
          type="flatpak", url="https://peazip.github.io/",
          site="https://peazip.github.io/"),
    _item("system", "Ventoy 启动盘工具", "Ventoy",
          "做多系统启动 U 盘（官网下载后运行）",
          "Make a multi-boot USB drive (download from the website)",
          type="web", url="https://www.ventoy.net/",
          site="https://www.ventoy.net/"),
]

# 每项软件的官方网站（卡片「官网 / Official site」链接，逐个核实官方域名）
SITE_URLS = {
    "Google Chrome": "https://www.google.com/chrome/",
    "Firefox": "https://www.mozilla.org/firefox/",
    "Chromium": "https://www.chromium.org/",
    "WeChat": "https://weixin.qq.com/",
    "QQ": "https://im.qq.com/linuxqq/index.shtml",
    "Telegram": "https://desktop.telegram.org/",
    "Discord": "https://discord.com/",
    "Thunderbird Mail": "https://www.thunderbird.net/",
    "Obsidian": "https://obsidian.md/",
    "qBittorrent": "https://www.qbittorrent.org/",
    "Flameshot": "https://flameshot.org/",
    "Fcitx5 Pinyin input": "https://fcitx-im.org/",
    "Rime input": "https://rime.im/",
    "Noto Sans CJK font": "https://fonts.google.com/noto",
    "WenQuanYi Micro Hei font": "https://wenq.org/",
    "Chinese language pack": "https://ubuntu.com/",
    "LibreOffice": "https://www.libreoffice.org/",
    "WPS Office": "https://linux.wps.cn/",
    "Okular PDF reader": "https://okular.kde.org/",
    "Calibre e-books": "https://calibre-ebook.com/",
    "Anki flashcards": "https://apps.ankiweb.net/",
    "Zotero": "https://www.zotero.org/",
    "VLC player": "https://www.videolan.org/vlc/",
    "MPV player": "https://mpv.io/",
    "OBS Studio": "https://obsproject.com/",
    "Kdenlive video editor": "https://kdenlive.org/",
    "Audacity": "https://www.audacityteam.org/",
    "Blender 3D": "https://www.blender.org/",
    "Inkscape": "https://inkscape.org/",
    "Krita painting": "https://krita.org/",
    "GIMP": "https://www.gimp.org/",
    "HandBrake": "https://handbrake.fr/",
    "Spotify": "https://www.spotify.com/download/linux/",
    "Rhythmbox": "https://wiki.gnome.org/Apps/Rhythmbox",
    "Shotwell": "https://wiki.gnome.org/Apps/Shotwell",
    "Visual Studio Code": "https://code.visualstudio.com/",
    "Git": "https://git-scm.com/",
    "Docker": "https://www.docker.com/",
    "Node.js + npm": "https://nodejs.org/",
    "Python pip": "https://pip.pypa.io/",
    "OpenJDK (Java)": "https://openjdk.org/",
    "FileZilla": "https://filezilla-project.org/",
    "Remmina remote desktop": "https://remmina.org/",
    "VirtualBox": "https://www.virtualbox.org/",
    "Wine": "https://www.winehq.org/",
    "Vim editor": "https://www.vim.org/",
    "Build tools": "https://gcc.gnu.org/",
    "Steam": "https://store.steampowered.com/",
    "Lutris": "https://lutris.net/",
    "Timeshift backup": "https://github.com/linuxmint/timeshift",
    "htop": "https://htop.dev/",
    "neofetch": "https://github.com/dylanaraps/neofetch",
    "Archive tools": "https://github.com/p7zip-project/p7zip",
    "Archive manager": "https://wiki.gnome.org/Apps/FileRoller",
    "GParted": "https://gparted.org/",
    "BleachBit cleaner": "https://www.bleachbit.org/",
    "Synaptic": "https://launchpad.net/synaptic",
    "GNOME Tweaks": "https://wiki.gnome.org/Apps/Tweaks",
    "Firewall (gufw)": "https://costales.github.io/projects/gufw/",
    "Xfce goodies": "https://goodies.xfce.org/",
}

# ---------- 发行版检测与多发行版适配 (v1.3.0) ----------
# 支持分级（诚实标注）：full=实机验证过；basic=同机制/包名已核对但未实机；
# exp=实验性；none=只能官网/源码。
_APT_IDS = {"ubuntu", "debian", "linuxmint", "pop", "elementary", "zorin",
            "neon", "kali", "raspbian", "deepin", "uos", "mx", "peppermint",
            "kubuntu", "xubuntu", "lubuntu", "ubuntu-mate", "ubuntustudio"}
_DNF_IDS = {"fedora", "rhel", "centos", "rocky", "almalinux", "ol", "nobara"}
_PACMAN_IDS = {"arch", "manjaro", "endeavouros", "garuda", "artix", "cachyos"}
_ZYPPER_IDS = {"opensuse-leap", "opensuse-tumbleweed", "opensuse", "sles",
               "sled", "suse"}


def detect_distro(os_release_path="/etc/os-release"):
    """返回 dict(id, name, family, pm, level)。family: apt/dnf/pacman/zypper/unknown。"""
    info = {}
    try:
        with open(os_release_path, encoding="utf-8") as fh:
            for line in fh:
                if "=" in line:
                    k, v = line.strip().split("=", 1)
                    info[k] = v.strip().strip('"')
    except OSError:
        pass
    did = (info.get("ID") or "").lower()
    like = (info.get("ID_LIKE") or "").lower().split()
    name = info.get("PRETTY_NAME") or info.get("NAME") or "Linux"
    family = "unknown"
    for fam, ids in (("apt", _APT_IDS), ("dnf", _DNF_IDS),
                     ("pacman", _PACMAN_IDS), ("zypper", _ZYPPER_IDS)):
        if did in ids or any(x in ids for x in like):
            family = fam
            break
    if family == "unknown":
        # 按包管理器二进制兜底
        for fam, binary in (("apt", "apt-get"), ("dnf", "dnf"),
                            ("pacman", "pacman"), ("zypper", "zypper")):
            if shutil.which(binary):
                family = fam
                break
    if did in ("ubuntu", "xubuntu", "kubuntu", "lubuntu", "ubuntu-mate"):
        level = "full"
    elif family == "apt":
        level = "basic"
    elif family in ("dnf", "pacman"):
        level = "basic"
    elif family == "zypper":
        level = "exp"
    else:
        level = "none"
    pm = {"apt": "apt", "dnf": "dnf", "pacman": "pacman",
          "zypper": "zypper"}.get(family, "-")
    return dict(id=did, name=name, family=family, pm=pm, level=level)


DISTRO = detect_distro()

# 各发行版包名映射（键 = name_en）。字段：
#   dnf/pacman/zypper: 包名列表；None = 该发行版无此包（走 Flatpak/官网）
#   flatpak: Flathub 应用 ID（跨发行版兜底）
#   rpm_url/rpm_file: 厂商官方 rpm 直链（Fedora/openSUSE）
#   apt_alt: {发行版ID: 包名列表} Debian 系内部差异
#   web_url: 非 apt 系时官网下载页（覆盖默认 url 的 deb 页）
PKG_MAP = {
    "Google Chrome": dict(
        rpm_url="https://dl.google.com/linux/direct/google-chrome-stable_current_x86_64.rpm",
        rpm_file="google-chrome.rpm", rpm_check="google-chrome-stable",
        flatpak="com.google.Chrome"),
    "Firefox": dict(dnf=["firefox"], pacman=["firefox"],
                    zypper=["MozillaFirefox"], flatpak="org.mozilla.firefox"),
    "Chromium": dict(dnf=["chromium"], pacman=["chromium"],
                     zypper=["chromium"], flatpak="org.chromium.Chromium",
                     apt_alt={"debian": ["chromium"],
                              "linuxmint": ["chromium"]},
                     cmds=["chromium"]),
    "WeChat": dict(prefer_web=True, flatpak="com.tencent.WeChat",
                   web_url="https://weixin.qq.com/"),
    "QQ": dict(prefer_web=True, flatpak="com.qq.QQ"),
    "Telegram": dict(dnf=["telegram-desktop"], pacman=["telegram-desktop"],
                     zypper=["telegram-desktop"],
                     flatpak="org.telegram.desktop"),
    "Discord": dict(pacman=["discord"], flatpak="com.discordapp.Discord"),
    "Thunderbird Mail": dict(dnf=["thunderbird"], pacman=["thunderbird"],
                             zypper=["MozillaThunderbird"]),
    "Obsidian": dict(pacman=["obsidian"], flatpak="md.obsidian.Obsidian"),
    "qBittorrent": dict(dnf=["qbittorrent"], pacman=["qbittorrent"],
                        zypper=["qbittorrent"],
                        flatpak="org.qbittorrent.qBittorrent"),
    "Flameshot": dict(dnf=["flameshot"], pacman=["flameshot"],
                      zypper=["flameshot"], flatpak="org.flameshot.Flameshot"),
    "Fcitx5 Pinyin input": dict(
        dnf=["fcitx5", "fcitx5-chinese-addons", "fcitx5-configtool",
             "fcitx5-autostart"],
        pacman=["fcitx5-im", "fcitx5-chinese-addons"],
        zypper=["fcitx5", "fcitx5-chinese-addons", "fcitx5-configtool"]),
    "Rime input": dict(dnf=["fcitx5-rime"], pacman=["fcitx5-rime"],
                       zypper=["fcitx5-rime"]),
    "Noto Sans CJK font": dict(dnf=["google-noto-sans-cjk-fonts"],
                               pacman=["noto-fonts-cjk"],
                               zypper=["google-noto-sans-cjk-fonts"]),
    "WenQuanYi Micro Hei font": dict(dnf=["wqy-microhei-fonts"],
                                     pacman=["wqy-microhei"],
                                     zypper=["wqy-microhei-fonts"]),
    "Chinese language pack": dict(
        dnf=["langpacks-zh_CN"],
        apt_alt={"debian": ["task-chinese-s"]},
        web_url="https://wiki.archlinux.org/title/Locale"),
    "LibreOffice": dict(dnf=["libreoffice"], pacman=["libreoffice-fresh"],
                        zypper=["libreoffice"],
                        flatpak="org.libreoffice.LibreOffice"),
    "WPS Office": dict(prefer_web=True, flatpak="com.wps.Office"),
    "Okular PDF reader": dict(dnf=["okular"], pacman=["okular"],
                              zypper=["okular"], flatpak="org.kde.okular"),
    "Calibre e-books": dict(dnf=["calibre"], pacman=["calibre"],
                            zypper=["calibre"],
                            flatpak="com.calibre_ebook.calibre"),
    "Anki flashcards": dict(pacman=["anki"], flatpak="net.ankiweb.Anki"),
    "Zotero": dict(pacman=["zotero"], flatpak="org.zotero.Zotero"),
    "VLC player": dict(dnf=["vlc"], pacman=["vlc"], zypper=["vlc"],
                       flatpak="org.videolan.VLC"),
    "MPV player": dict(pacman=["mpv"], zypper=["mpv"],
                       flatpak="io.mpv.Mpv"),
    "OBS Studio": dict(dnf=["obs-studio"], pacman=["obs-studio"],
                       zypper=["obs-studio"], flatpak="com.obsproject.Studio"),
    "Kdenlive video editor": dict(dnf=["kdenlive"], pacman=["kdenlive"],
                                  zypper=["kdenlive"],
                                  flatpak="org.kde.kdenlive"),
    "Audacity": dict(dnf=["audacity"], pacman=["audacity"],
                     zypper=["audacity"],
                     flatpak="org.audacityteam.Audacity"),
    "Blender 3D": dict(dnf=["blender"], pacman=["blender"],
                       zypper=["blender"], flatpak="org.blender.Blender"),
    "Inkscape": dict(dnf=["inkscape"], pacman=["inkscape"],
                     zypper=["inkscape"], flatpak="org.inkscape.Inkscape"),
    "Krita painting": dict(dnf=["krita"], pacman=["krita"],
                           zypper=["krita"], flatpak="org.kde.krita"),
    "GIMP": dict(dnf=["gimp"], pacman=["gimp"], zypper=["gimp"],
                 flatpak="org.gimp.GIMP"),
    "HandBrake": dict(pacman=["handbrake"], flatpak="fr.handbrake.ghb"),
    "Spotify": dict(pacman=["spotify-launcher"],
                    flatpak="com.spotify.Client"),
    "Rhythmbox": dict(dnf=["rhythmbox"], pacman=["rhythmbox"],
                      zypper=["rhythmbox"], flatpak="org.gnome.Rhythmbox3"),
    "Shotwell": dict(dnf=["shotwell"], pacman=["shotwell"],
                     zypper=["shotwell"], flatpak="org.gnome.Shotwell"),
    "Visual Studio Code": dict(
        pacman=["code"],
        rpm_url="https://code.visualstudio.com/sha/download?build=stable&os=linux-rpm-x64",
        rpm_file="vscode.rpm", rpm_check="code",
        flatpak="com.visualstudio.code"),
    "Git": dict(dnf=["git"], pacman=["git"], zypper=["git"]),
    "Docker": dict(dnf=["moby-engine"], pacman=["docker"],
                   zypper=["docker"]),
    "Node.js + npm": dict(dnf=["nodejs", "npm"], pacman=["nodejs", "npm"],
                          zypper=["nodejs", "npm"]),
    "Python pip": dict(dnf=["python3-pip"], pacman=["python-pip"],
                       zypper=["python3-pip"]),
    "OpenJDK (Java)": dict(dnf=["java-latest-openjdk-devel"],
                           pacman=["jdk-openjdk"],
                           zypper=["java-21-openjdk-devel"]),
    "FileZilla": dict(dnf=["filezilla"], pacman=["filezilla"],
                      zypper=["filezilla"],
                      flatpak="org.filezillaproject.Filezilla"),
    "Remmina remote desktop": dict(dnf=["remmina"], pacman=["remmina"],
                                   zypper=["remmina"],
                                   flatpak="org.remmina.Remmina"),
    "VirtualBox": dict(pacman=["virtualbox", "virtualbox-host-dkms"], zypper=["virtualbox"],
                       web_url="https://www.virtualbox.org/wiki/Linux_Downloads"),
    "Wine": dict(dnf=["wine"], pacman=["wine"], zypper=["wine"]),
    "Vim editor": dict(dnf=["vim-enhanced"], pacman=["vim"],
                       zypper=["vim"]),
    "Build tools": dict(dnf=["@c-development"], pacman=["base-devel"],
                        zypper=["patterns-devel-base-devel_basis"]),
    "Steam": dict(pacman=["steam"], flatpak="com.valvesoftware.Steam"),
    "Lutris": dict(dnf=["lutris"], pacman=["lutris"], zypper=["lutris"],
                   flatpak="net.lutris.Lutris"),
    "Timeshift backup": dict(dnf=["timeshift"], pacman=["timeshift"],
                             zypper=["timeshift"]),
    "htop": dict(dnf=["htop"], pacman=["htop"], zypper=["htop"]),
    "neofetch": dict(dnf=["fastfetch"], pacman=["fastfetch"],
                     zypper=["fastfetch"]),
    "Archive tools": dict(dnf=["7zip"], pacman=["7zip", "unrar"],
                          zypper=["7zip"]),
    "Archive manager": dict(dnf=["file-roller"], pacman=["file-roller"],
                            zypper=["file-roller"]),
    "GParted": dict(dnf=["gparted"], pacman=["gparted"],
                    zypper=["gparted"]),
    "BleachBit cleaner": dict(dnf=["bleachbit"], pacman=["bleachbit"],
                              zypper=["bleachbit"],
                              flatpak="org.bleachbit.BleachBit"),
    "Synaptic": dict(dnf=["dnfdragora"], zypper=["yast2-packager"],
                     web_url="https://wiki.archlinux.org/title/Pacman/Tips_and_tricks"),
    "GNOME Tweaks": dict(dnf=["gnome-tweaks"], pacman=["gnome-tweaks"],
                         zypper=["gnome-tweaks"]),
    "Firewall (gufw)": dict(dnf=["firewall-config"], pacman=["gufw"],
                            zypper=["firewall-config"]),
    "Xfce goodies": dict(dnf=["@xfce-apps", "@xfce-extra-plugins"],
                         pacman=["xfce4-goodies"],
                         zypper=["patterns-xfce-xfce"]),
    # v1.4.0 新增（Flatpak ID 均经 Flathub 核实；原生包只写有把握的）
    "Brave browser": dict(flatpak="com.brave.Browser"),
    "Vivaldi browser": dict(pacman=["vivaldi"],
                            flatpak="com.vivaldi.Vivaldi"),
    "Bitwarden": dict(pacman=["bitwarden"],
                      flatpak="com.bitwarden.desktop"),
    "LocalSend": dict(flatpak="org.localsend.localsend_app"),
    "Syncthing": dict(dnf=["syncthing"], pacman=["syncthing"],
                      zypper=["syncthing"]),
    "Nextcloud client": dict(
        dnf=["nextcloud-client"], pacman=["nextcloud-client"],
        flatpak="com.nextcloud.desktopclient.nextcloud"),
    "Signal": dict(pacman=["signal-desktop"], flatpak="org.signal.Signal"),
    "Element": dict(pacman=["element-desktop"], flatpak="im.riot.Riot"),
    "Slack": dict(flatpak="com.slack.Slack"),
    "Zoom": dict(flatpak="us.zoom.Zoom"),
    "Joplin notes": dict(flatpak="net.cozic.joplin_desktop"),
    "Logseq notes": dict(flatpak="com.logseq.Logseq"),
    "Typora": dict(flatpak="io.typora.Typora"),
    "MarkText": dict(flatpak="com.github.marktext.marktext"),
    "ONLYOFFICE": dict(flatpak="org.onlyoffice.desktopeditors"),
    "Xmind": dict(flatpak="net.xmind.XMind"),
    "draw.io": dict(flatpak="com.jgraph.drawio.desktop"),
    "Shotcut video editor": dict(pacman=["shotcut"],
                                 flatpak="org.shotcut.Shotcut"),
    "YesPlayMusic": dict(flatpak="io.github.qier222.YesPlayMusic"),
    "Postman": dict(flatpak="com.getpostman.Postman"),
    "DBeaver": dict(flatpak="io.dbeaver.DBeaverCommunity"),
    "RedisInsight": dict(flatpak="com.redis.RedisInsight"),
    "Heroic Games Launcher": dict(flatpak="com.heroicgameslauncher.hgl"),
    "Motrix downloader": dict(flatpak="net.agalwood.Motrix"),
    "aria2": dict(dnf=["aria2"], pacman=["aria2"], zypper=["aria2"]),
    "Stacer": dict(web_url="https://github.com/oguzhaninan/Stacer"),
    "Mission Center": dict(flatpak="io.missioncenter.MissionCenter"),
    "PeaZip": dict(flatpak="io.github.peazip.PeaZip"),
}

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
.batchbar {
    background-color: #ffffff; border: 1px solid #e3e3e8;
    border-radius: 12px; padding: 8px 12px; margin-top: 8px;
}
.batch-count { font-size: 13px; font-weight: bold; color: #1a1a1e; }
.batch-current { font-size: 12px; color: #6e6e78; }
.small-btn {
    background-color: #eef1f6; color: #333338; border: none;
    border-radius: 8px; padding: 5px 12px; font-size: 12px; box-shadow: none;
}
.small-btn:hover { background-color: #e0e6f2; }
.small-btn:disabled { color: #b0b0b8; }
.card checkbutton check {
    min-width: 18px; min-height: 18px;
    border: 2px solid #2563eb; border-radius: 5px;
    background-color: #ffffff; color: #ffffff;
}
.card checkbutton check:checked {
    background-color: #2563eb; color: #ffffff;
    -gtk-icon-source: -gtk-icontheme("object-select-symbolic");
}
.card checkbutton check:disabled { border-color: #c9d6f5; }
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


def _dpkg_installed(pkg):
    r = subprocess.run(["dpkg-query", "-W", "-f=${Status}", pkg],
                       capture_output=True, text=True)
    return "install ok installed" in r.stdout


def _rpm_installed(pkg):
    r = subprocess.run(["rpm", "-q", pkg], capture_output=True, text=True)
    return r.returncode == 0


def _pacman_installed(pkg):
    r = subprocess.run(["pacman", "-Q", pkg], capture_output=True, text=True)
    return r.returncode == 0


_flatpak_cache = None


def _flatpak_installed(app_id):
    global _flatpak_cache
    if not shutil.which("flatpak"):
        return False
    if _flatpak_cache is None:
        r = subprocess.run(["flatpak", "list", "--app",
                            "--columns=application"],
                           capture_output=True, text=True)
        _flatpak_cache = set(r.stdout.split())
    return app_id in _flatpak_cache


def _native_pkgs(item, family):
    """该发行版族的原生包名列表；None = 无原生包。"""
    m = PKG_MAP.get(item["name_en"], {})
    if family == "apt":
        alt = (m.get("apt_alt") or {})
        if DISTRO["id"] in alt:
            return alt[DISTRO["id"]]
        if item["type"] == "apt":
            return item.get("pkgs")
        return None
    return m.get(family)


def resolve_action(item):
    """决定当前系统上这个软件怎么装。
    返回 dict(kind, pkgs/url/file/flatpak)。kind:
    apt/deb/dnf/rpm/pacman/zypper/flatpak/web/none。"""
    fam = DISTRO["family"]
    m = PKG_MAP.get(item["name_en"], {})
    # 自更新等直链包：类型与当前包管理器匹配时直接装
    if item["type"] == "rpm" and fam in ("dnf", "zypper"):
        return dict(kind="rpm", url=item["url"], file=item["file"])
    if item["type"] == "flatpak":
        # 以 Flatpak 为主要安装方式的软件（各发行版通用）
        pkgs = _native_pkgs(item, fam) if fam not in ("apt", "unknown") \
            else None
        if pkgs:
            return dict(kind=fam, pkgs=pkgs)
        if m.get("flatpak") and shutil.which("flatpak"):
            return dict(kind="flatpak", flatpak=m["flatpak"])
        url = m.get("web_url") or item.get("url") or item.get("site")
        if url:
            return dict(kind="web", url=url)
        return dict(kind="none")
    if fam == "apt":
        if item["type"] == "apt":
            return dict(kind="apt", pkgs=_native_pkgs(item, "apt"))
        if item["type"] == "deb":
            return dict(kind="deb", url=item["url"], file=item["file"])
        return dict(kind="web", url=item["url"])
    # 非 apt 系：原生包优先，其次厂商 rpm，再 Flatpak，最后官网
    pkgs = _native_pkgs(item, fam) if fam != "unknown" else None
    if pkgs:
        return dict(kind=fam, pkgs=pkgs)
    if fam in ("dnf", "zypper") and m.get("rpm_url"):
        return dict(kind="rpm", url=m["rpm_url"], file=m["rpm_file"])
    url = m.get("web_url") or item.get("url")
    if not url and m.get("flatpak"):
        url = "https://flathub.org/apps/" + m["flatpak"]
    if m.get("prefer_web") and url:
        return dict(kind="web", url=url)
    if m.get("flatpak") and shutil.which("flatpak"):
        return dict(kind="flatpak", flatpak=m["flatpak"])
    if url:
        return dict(kind="web", url=url)
    return dict(kind="none")


def is_installed(item):
    fam = DISTRO["family"]
    m = PKG_MAP.get(item["name_en"], {})
    cmd = item.get("check_cmd")
    if cmd and shutil.which(cmd):
        return True
    for extra in m.get("cmds", []):
        if shutil.which(extra):
            return True
    if fam == "apt":
        pkgs = item.get("check_pkgs")
        if pkgs:
            return all(_dpkg_installed(p) for p in pkgs)
        pkg = item.get("check_pkg")
        if pkg and _dpkg_installed(pkg):
            return True
    elif fam in ("dnf", "zypper"):
        for p in (_native_pkgs(item, fam) or []):
            if _rpm_installed(p.split()[0]):
                return True
        pkg = m.get("rpm_check") or item.get("check_pkg")
        if pkg and _rpm_installed(pkg):
            return True
    elif fam == "pacman":
        for p in (_native_pkgs(item, fam) or []):
            if _pacman_installed(p):
                return True
    if m.get("flatpak") and _flatpak_installed(m["flatpak"]):
        return True
    return False


def apt_install_cmd(targets):
    """一条 pkexec 命令完成：开 universe 源 + 刷新索引 + 安装（apt 系）。"""
    script = (
        "export DEBIAN_FRONTEND=noninteractive; "
        "if command -v add-apt-repository >/dev/null 2>&1; then "
        "add-apt-repository -y --no-update universe; fi; "
        "apt-get update || true; "
        "apt-get install -y " + " ".join(shlex.quote(t) for t in targets)
    )
    return ["pkexec", "sh", "-c", script]


def native_install_cmd(kind, targets):
    """dnf/pacman/zypper 的 pkexec 安装命令。"""
    quoted = " ".join(shlex.quote(t) for t in targets)
    if kind == "dnf":
        script = "dnf install -y " + quoted
    elif kind == "pacman":
        script = "pacman -S --needed --noconfirm " + quoted
    elif kind == "zypper":
        script = "zypper --non-interactive install " + quoted
    elif kind == "rpm":
        mgr = "dnf install -y" if DISTRO["family"] == "dnf" \
            else "zypper --non-interactive install"
        script = mgr + " " + quoted
    else:
        raise ValueError(kind)
    return ["pkexec", "sh", "-c", script]


def flatpak_install_cmd(app_id):
    script = (
        "flatpak remote-add --user --if-not-exists flathub "
        "https://dl.flathub.org/repo/flathub.flatpakrepo; "
        "flatpak install --user -y flathub " + shlex.quote(app_id)
    )
    return ["sh", "-c", script]


# ---------- 批量安装 (v1.4.0) ----------
def plan_batch(items, installed_fn=is_installed, action_fn=None):
    """把勾选的软件分成批量安装的几组。纯逻辑，可单测。
    返回 dict(native=[(item,action)], file=[...], flatpak=[...],
              web=[...], skip=[(item, reason)])，reason: installed/unsupported。
    native = apt/dnf/pacman/zypper 原生包；file = deb/rpm 直链包。"""
    if action_fn is None:
        action_fn = resolve_action
    plan = dict(native=[], file=[], flatpak=[], web=[], skip=[])
    for item in items:
        if installed_fn(item):
            plan["skip"].append((item, "installed"))
            continue
        action = action_fn(item)
        kind = action["kind"]
        if kind in ("apt", "dnf", "pacman", "zypper"):
            plan["native"].append((item, action))
        elif kind in ("deb", "rpm"):
            plan["file"].append((item, action))
        elif kind == "flatpak":
            plan["flatpak"].append((item, action))
        elif kind == "web":
            plan["web"].append((item, action))
        else:
            plan["skip"].append((item, "unsupported"))
    return plan


def batch_native_cmd(kind, groups):
    """原生包批量：一条 pkexec 命令装全部，失败时在同一条命令里逐项重试，
    这样密码只弹一次，单个坏包也不拖垮整批。groups = [[pkg,...], ...]。"""
    flat = [p for g in groups for p in g]
    if kind == "apt":
        install = "apt-get install -y"
        head = ("export DEBIAN_FRONTEND=noninteractive; "
                "if command -v add-apt-repository >/dev/null 2>&1; then "
                "add-apt-repository -y --no-update universe; fi; "
                "apt-get update || true; ")
    elif kind == "dnf":
        install, head = "dnf install -y", ""
    elif kind == "pacman":
        install, head = "pacman -S --needed --noconfirm", ""
    elif kind == "zypper":
        install, head = "zypper --non-interactive install", ""
    else:
        raise ValueError(kind)
    all_q = " ".join(shlex.quote(p) for p in flat)
    script = head + install + " " + all_q
    if len(groups) > 1:
        retries = "; ".join(
            install + " " + " ".join(shlex.quote(p) for p in g)
            + " || echo CAY_BATCH_ITEM_FAILED:" + shlex.quote(g[0])
            for g in groups)
        script += " || { " + retries + "; }"
    return ["pkexec", "sh", "-c", script]


def batch_file_cmd(kind, paths):
    """deb/rpm 文件批量：一条 pkexec 命令装全部文件，失败逐个重试。"""
    if kind == "deb":
        install = "apt-get install -y"
        head = ("export DEBIAN_FRONTEND=noninteractive; "
                "apt-get update || true; ")
    elif DISTRO["family"] == "dnf":
        install, head = "dnf install -y", ""
    else:
        install, head = "zypper --non-interactive install", ""
    all_q = " ".join(shlex.quote(p) for p in paths)
    script = head + install + " " + all_q
    if len(paths) > 1:
        retries = "; ".join(
            install + " " + shlex.quote(p)
            + " || echo CAY_BATCH_ITEM_FAILED:" + shlex.quote(p)
            for p in paths)
        script += " || { " + retries + "; }"
    return ["pkexec", "sh", "-c", script]


def batch_flatpak_cmd(app_ids):
    """Flatpak 批量：一条命令装全部，失败逐个重试（用户级，无需密码）。"""
    all_q = " ".join(shlex.quote(a) for a in app_ids)
    script = (
        "flatpak remote-add --user --if-not-exists flathub "
        "https://dl.flathub.org/repo/flathub.flatpakrepo; "
        "flatpak install --user -y flathub " + all_q)
    if len(app_ids) > 1:
        retries = "; ".join(
            "flatpak install --user -y flathub " + shlex.quote(a)
            + " || echo CAY_BATCH_ITEM_FAILED:" + shlex.quote(a)
            for a in app_ids)
        script += " || { " + retries + "; }"
    return ["sh", "-c", script]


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
        self.selected = set()        # 批量勾选（name_en），切分类/搜索/语言都保留
        self.batch_cancel = False    # 批量取消标志：当前组装完停
        self.visible_items = []      # 当前列表显示的软件（全选本类用）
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

        # 分类工具条：全选本类 / 清空本类（搜索时变成全选/清空搜索结果）
        self.cat_toolbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        self.btn_select_cat = Gtk.Button(label=" ")
        self.btn_select_cat.get_style_context().add_class("small-btn")
        self.btn_select_cat.connect("clicked", self.on_select_visible)
        self.btn_clear_cat = Gtk.Button(label=" ")
        self.btn_clear_cat.get_style_context().add_class("small-btn")
        self.btn_clear_cat.connect("clicked", self.on_clear_visible)
        self.cat_toolbar.pack_start(self.btn_select_cat, False, False, 0)
        self.cat_toolbar.pack_start(self.btn_clear_cat, False, False, 6)
        right.pack_start(self.cat_toolbar, False, False, 6)

        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.card_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        scroll.add(self.card_box)
        right.pack_start(scroll, True, True, 0)

        # 底部常驻批量栏：已选 N 项 / 进度 / 取消 / 清空 / 批量安装
        batch_bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        batch_bar.get_style_context().add_class("batchbar")
        self.batch_count = Gtk.Label(label="", xalign=0)
        self.batch_count.get_style_context().add_class("batch-count")
        batch_bar.pack_start(self.batch_count, False, False, 0)
        self.batch_current = Gtk.Label(label="", xalign=0)
        self.batch_current.get_style_context().add_class("batch-current")
        self.batch_current.set_margin_start(12)
        self.batch_current.set_ellipsize(3)  # PANGO_ELLIPSIZE_END
        batch_bar.pack_start(self.batch_current, True, True, 0)
        self.batch_progress = Gtk.ProgressBar()
        self.batch_progress.set_size_request(140, -1)
        self.batch_progress.set_valign(Gtk.Align.CENTER)
        self.batch_progress.set_no_show_all(True)
        batch_bar.pack_start(self.batch_progress, False, False, 6)
        self.btn_batch_cancel = Gtk.Button(label=" ")
        self.btn_batch_cancel.get_style_context().add_class("small-btn")
        self.btn_batch_cancel.set_no_show_all(True)
        self.btn_batch_cancel.connect("clicked", self.on_batch_cancel)
        batch_bar.pack_start(self.btn_batch_cancel, False, False, 0)
        self.btn_batch_clear = Gtk.Button(label=" ")
        self.btn_batch_clear.get_style_context().add_class("small-btn")
        self.btn_batch_clear.connect("clicked", self.on_clear_selection)
        batch_bar.pack_start(self.btn_batch_clear, False, False, 6)
        self.btn_batch = Gtk.Button(label=" ")
        self.btn_batch.get_style_context().add_class("install-btn")
        self.btn_batch.connect("clicked", self.on_batch_install)
        batch_bar.pack_start(self.btn_batch, False, False, 0)
        right.pack_start(batch_bar, False, False, 0)

        self.log_label = Gtk.Label(xalign=0)
        self.log_label.get_style_context().add_class("subtitle")
        self.log_label.set_margin_top(10)
        right.pack_start(self.log_label, False, False, 4)
        log_scroll = Gtk.ScrolledWindow()
        log_scroll.set_size_request(-1, 92)
        log_scroll.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        self.log_view = Gtk.TextView()
        self.log_view.set_editable(False)
        self.log_view.get_style_context().add_class("logview")
        self.log_buf = self.log_view.get_buffer()
        log_scroll.add(self.log_view)
        right.pack_start(log_scroll, False, False, 0)

        self.apply_lang()
        self.log(self.s("welcome"))
        level_key = {"full": "support_full", "basic": "support_basic",
                     "exp": "support_exp",
                     "none": "support_none"}[DISTRO["level"]]
        self.log(self.s("distro_detected").format(
            name=DISTRO["name"], level=self.s(level_key), pm=DISTRO["pm"]))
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
        self.btn_batch.set_label(self.s("batch_install"))
        self.btn_batch_clear.set_label(self.s("batch_clear"))
        self.btn_batch_cancel.set_label(self.s("batch_cancel_btn"))
        self.update_batch_bar()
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
        self.visible_items = []
        if self.current_cat == "settings" and not query:
            self.cat_title.set_text(self.s("settings"))
            self.cat_toolbar.set_visible(False)
            self.card_box.pack_start(self.make_settings(), False, False, 0)
        elif query:
            self.cat_toolbar.set_visible(True)
            self.btn_select_cat.set_label(self.s("batch_select_results"))
            self.btn_clear_cat.set_label(self.s("batch_clear_results"))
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
            self.visible_items = hits
            for item in hits:
                self.card_box.pack_start(self.make_card(item),
                                         False, False, 0)
        else:
            self.cat_toolbar.set_visible(True)
            self.btn_select_cat.set_label(self.s("batch_select_cat"))
            self.btn_clear_cat.set_label(self.s("batch_clear_cat"))
            items = [i for i in ITEMS if i["cat"] == self.current_cat]
            self.visible_items = items
            self.cat_title.set_text(
                self.cat_name(self.current_cat)
                + self.s("count_suffix").format(n=len(items)))
            for item in items:
                self.card_box.pack_start(self.make_card(item),
                                         False, False, 0)
        self.btn_select_cat.set_sensitive(not self.busy)
        self.btn_clear_cat.set_sensitive(not self.busy)
        self.card_box.show_all()
        self.update_batch_bar()

    def make_card(self, item):
        installed = is_installed(item)
        card = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        card.get_style_context().add_class("card")

        # 批量勾选框：已安装也可勾，批量时跳过并在确认清单标注
        check = Gtk.CheckButton()
        check.set_active(item["name_en"] in self.selected)
        check.set_sensitive(not self.busy)
        check.set_valign(Gtk.Align.CENTER)
        check.set_margin_end(6)
        check.connect("toggled", self.on_toggle_select, item)
        card.pack_start(check, False, False, 0)

        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        name = Gtk.Label(label=self.item_name(item), xalign=0)
        name.get_style_context().add_class("card-name")
        action = resolve_action(item)
        desc_text = self.item_desc(item)
        if action["kind"] == "flatpak":
            desc_text += " · " + self.s("flatpak_via")
        elif item["type"] == "flatpak" and action["kind"] == "web":
            desc_text += " · " + self.s("flatpak_missing")
        elif action["kind"] == "none":
            desc_text += " · " + self.s("unsupported_reason")
        desc = Gtk.Label(label=desc_text, xalign=0)
        desc.get_style_context().add_class("card-desc")
        desc.set_line_wrap(True)
        texts.pack_start(name, False, False, 2)
        texts.pack_start(desc, False, False, 0)
        site = item.get("site") or SITE_URLS.get(item["name_en"])
        if site:
            link = Gtk.LinkButton(uri=site, label=self.s("site_link"))
            link.set_halign(Gtk.Align.START)
            link.set_relief(Gtk.ReliefStyle.NONE)
            link.connect("activate-link", self.on_site_link, site)
            texts.pack_start(link, False, False, 0)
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
        elif action["kind"] == "web":
            label = self.s("btn_web")
        elif action["kind"] == "none":
            label = self.s("btn_unsupported")
        else:
            label = self.s("btn_install")
        btn = Gtk.Button(label=label)
        btn.get_style_context().add_class(
            "done-btn" if installed or action["kind"] == "none"
            else "install-btn")
        btn.set_sensitive(not installed and action["kind"] != "none"
                          and (not self.busy or action["kind"] == "web"))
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
        level_key = {"full": "support_full", "basic": "support_basic",
                     "exp": "support_exp",
                     "none": "support_none"}[DISTRO["level"]]
        row(f"{self.s('set_distro')}：{DISTRO['name']} · "
            f"{self.s(level_key)} · {DISTRO['pm']}")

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
            if not deb_url:
                row(self.s("update_web"))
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
                UPDATE_API, headers={"User-Agent": "cay-linux-hub"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.load(resp)
            tag = data.get("tag_name", "")
            latest = tag.lstrip("v")
            notes = (data.get("body") or "").strip()
            want = ".deb" if DISTRO["family"] == "apt" else \
                ".rpm" if DISTRO["family"] in ("dnf", "zypper") else ""
            deb_url = ""
            if want:
                for asset in data.get("assets", []):
                    if asset.get("name", "").endswith(want):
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
        ext = "rpm" if DISTRO["family"] in ("dnf", "zypper") else "deb"
        item = dict(cat="settings", type=ext, url=deb_url,
                    file=f"cay-linux-hub_{version}_all.{ext}",
                    name_zh=f"Cay Linux Hub v{version}",
                    name_en=f"Cay Linux Hub v{version}",
                    desc_zh="", desc_en="", check_pkg="cay-linux-hub")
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

    def on_site_link(self, _btn, uri):
        subprocess.Popen(["xdg-open", uri])
        return True

    # ---------- 批量安装 ----------
    def on_toggle_select(self, check, item):
        if check.get_active():
            self.selected.add(item["name_en"])
        else:
            self.selected.discard(item["name_en"])
        self.update_batch_bar()

    def on_select_visible(self, _btn):
        for item in self.visible_items:
            self.selected.add(item["name_en"])
        self.refresh()

    def on_clear_visible(self, _btn):
        for item in self.visible_items:
            self.selected.discard(item["name_en"])
        self.refresh()

    def on_clear_selection(self, _btn):
        self.selected.clear()
        self.refresh()

    def update_batch_bar(self):
        self.batch_count.set_text(
            self.s("batch_selected").format(n=len(self.selected)))
        self.btn_batch.set_sensitive(bool(self.selected) and not self.busy)
        self.btn_batch_clear.set_sensitive(
            bool(self.selected) and not self.busy)

    def on_batch_cancel(self, _btn):
        self.batch_cancel = True
        self.btn_batch_cancel.set_sensitive(False)
        self.batch_current.set_text(self.s("batch_cancelling"))
        self.log(self.s("batch_cancelling"))

    def _batch_progress(self, done, total, current=""):
        def _set():
            self.batch_progress.set_fraction(done / total if total else 0)
            self.batch_progress.set_text(
                self.s("batch_progress").format(done=done, total=total))
            self.batch_progress.set_show_text(True)
            if current:
                self.batch_current.set_text(
                    self.s("batch_current").format(name=current))
            return False
        GLib.idle_add(_set)

    def on_batch_install(self, _btn):
        if self.busy or not self.selected:
            return
        items = [i for i in ITEMS if i["name_en"] in self.selected]
        plan = plan_batch(items)
        if not self.confirm_batch(plan):
            return
        self.busy = True
        self.batch_cancel = False
        self.batch_progress.set_visible(True)
        self.batch_progress.set_fraction(0)
        self.btn_batch_cancel.set_visible(True)
        self.btn_batch_cancel.set_sensitive(True)
        self.refresh()
        threading.Thread(target=self.batch_worker, args=(plan,),
                         daemon=True).start()

    def confirm_batch(self, plan):
        """确认弹窗：按分组列出清单。返回 True = 开始安装。"""
        installable = (len(plan["native"]) + len(plan["file"])
                       + len(plan["flatpak"]))
        dlg = Gtk.Dialog(title=self.s("batch_title"), transient_for=self,
                         modal=True)
        dlg.set_default_size(520, 420)
        dlg.add_button(self.s("batch_cancel"), Gtk.ResponseType.CANCEL)
        if installable:
            dlg.add_button(self.s("batch_confirm"), Gtk.ResponseType.OK)
            dlg.set_default_response(Gtk.ResponseType.OK)
        content = dlg.get_content_area()
        content.set_margin_start(16)
        content.set_margin_end(16)
        content.set_margin_top(12)
        content.set_margin_bottom(12)
        intro = Gtk.Label(label=self.s("batch_intro"), xalign=0)
        intro.set_line_wrap(True)
        content.pack_start(intro, False, False, 6)
        if not installable:
            none_lbl = Gtk.Label(label=self.s("batch_none"), xalign=0)
            none_lbl.set_line_wrap(True)
            content.pack_start(none_lbl, False, False, 6)
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        listing = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        groups = [
            ("batch_group_native",
             [self.item_name(i) for i, _a in plan["native"]]),
            ("batch_group_file",
             [self.item_name(i) for i, _a in plan["file"]]),
            ("batch_group_flatpak",
             [self.item_name(i) for i, _a in plan["flatpak"]]),
            ("batch_group_web",
             [self.item_name(i) for i, _a in plan["web"]]),
            ("batch_group_skip",
             [self.s("batch_skip_installed").format(
                 name=self.item_name(i)) if reason == "installed"
              else self.s("batch_skip_unsupported").format(
                 name=self.item_name(i))
              for i, reason in plan["skip"]]),
        ]
        for title_key, names in groups:
            if not names:
                continue
            head = Gtk.Label(
                label=f"{self.s(title_key)}（{len(names)}）", xalign=0)
            head.get_style_context().add_class("card-name")
            head.set_margin_top(10)
            listing.pack_start(head, False, False, 2)
            for name in names:
                lbl = Gtk.Label(label="· " + name, xalign=0)
                lbl.get_style_context().add_class("card-desc")
                lbl.set_line_wrap(True)
                listing.pack_start(lbl, False, False, 0)
        scroll.add(listing)
        content.pack_start(scroll, True, True, 0)
        dlg.show_all()
        response = dlg.run()
        dlg.destroy()
        return response == Gtk.ResponseType.OK and bool(installable)

    def batch_worker(self, plan):
        ok, failed, skipped = [], [], []
        for item, _reason in plan["skip"]:
            skipped.append(self.item_name(item))
        web_names = [self.item_name(i) for i, _a in plan["web"]]
        skipped.extend(web_names)
        total = (len(plan["native"]) + len(plan["file"])
                 + len(plan["flatpak"]))
        done = 0
        remaining = total
        try:
            self.log(self.s("batch_start").format(n=total))
            self._batch_progress(0, total)

            def finish_group(pairs):
                """一组命令跑完后逐项检测，记成功/失败，推进进度。"""
                nonlocal done, remaining
                global _flatpak_cache
                _flatpak_cache = None
                for item, _action in pairs:
                    name = self.item_name(item)
                    if is_installed(item):
                        ok.append(name)
                        self.log(self.s("batch_item_ok").format(name=name))
                        note = item.get("note_zh" if self.lang == "zh"
                                        else "note_en")
                        if note:
                            self.log(self.s("note_prefix") + note)
                    else:
                        failed.append(name)
                        self.log(self.s("batch_item_fail").format(name=name))
                done += len(pairs)
                remaining -= len(pairs)
                self._batch_progress(done, total)

            # 1) 原生包：一条 pkexec 命令合并装全部
            if plan["native"] and not self.batch_cancel:
                kind = plan["native"][0][1]["kind"]
                names = "、".join(self.item_name(i)
                                   for i, _a in plan["native"])
                self._batch_progress(done, total, names)
                self.log(self.s("preparing"))
                self.run_cmd(batch_native_cmd(
                    kind, [a["pkgs"] for _i, a in plan["native"]]))
                for item, _a in plan["native"]:
                    if item.get("post") and is_installed(item):
                        self.run_cmd(item["post"])
                finish_group(plan["native"])

            # 2) deb/rpm 直链包：逐个下载（可取消），再一条命令合并装
            if plan["file"] and not self.batch_cancel:
                os.makedirs(DOWNLOAD_DIR, exist_ok=True)
                downloaded, dl_failed = [], []
                for item, action in plan["file"]:
                    if self.batch_cancel:
                        break
                    name = self.item_name(item)
                    self._batch_progress(done, total, name)
                    self.log(self.s("batch_downloading").format(name=name))
                    path = os.path.join(DOWNLOAD_DIR, action["file"])
                    code = self.run_cmd(
                        ["curl", "-sS", "-L", "--fail", "-o", path,
                         action["url"]])
                    if code == 0:
                        downloaded.append((item, action, path))
                    else:
                        dl_failed.append((item, action))
                        self.log(self.s("dl_fail"))
                if downloaded and not self.batch_cancel:
                    kind = downloaded[0][1]["kind"]
                    names = "、".join(self.item_name(i)
                                       for i, _a, _p in downloaded)
                    self._batch_progress(done, total, names)
                    self.log(self.s("dl_done"))
                    self.run_cmd(batch_file_cmd(
                        kind, [p for _i, _a, p in downloaded]))
                if downloaded and self.batch_cancel:
                    # 下载完但还没装就取消了：算跳过，不算失败
                    for item, _a, _p in downloaded:
                        skipped.append(self.item_name(item))
                    done += len(downloaded)
                    remaining -= len(downloaded)
                    self._batch_progress(done, total)
                    downloaded = []
                pairs = [(i, a) for i, a, _p in downloaded] + dl_failed
                if pairs:
                    finish_group(pairs)

            # 3) Flatpak：一条命令合并装（用户级，无密码框）
            if plan["flatpak"] and not self.batch_cancel:
                names = "、".join(self.item_name(i)
                                   for i, _a in plan["flatpak"])
                self._batch_progress(done, total, names)
                self.log(self.s("preparing"))
                self.run_cmd(batch_flatpak_cmd(
                    [a["flatpak"] for _i, a in plan["flatpak"]]))
                finish_group(plan["flatpak"])

            if self.batch_cancel and remaining > 0:
                self.log(self.s("batch_cancelled").format(n=remaining))
                skipped.append(self.s("batch_cancelled").format(
                    n=remaining))
        except Exception as exc:  # noqa: BLE001
            self.log(self.s("error").format(exc=exc))
        finally:
            self.log(self.s("batch_summary").format(
                ok=len(ok), fail=len(failed), skip=len(skipped)))
            if ok:
                self.log(self.s("batch_ok_list").format(
                    names="、".join(ok)))
            if failed:
                self.log(self.s("batch_fail_list").format(
                    names="、".join(failed)))
            if skipped:
                self.log(self.s("batch_skip_list").format(
                    names="、".join(skipped)))
            if web_names:
                self.log(self.s("batch_web_note").format(
                    names="、".join(web_names)))

            def _reset():
                self.busy = False
                self.batch_cancel = False
                self.batch_progress.set_visible(False)
                self.btn_batch_cancel.set_visible(False)
                self.batch_current.set_text("")
                # 装成功的自动取消勾选，失败的留着方便重试
                ok_set = set(ok)
                for item in ITEMS:
                    if self.item_name(item) in ok_set:
                        self.selected.discard(item["name_en"])
                self.refresh()
                return False
            GLib.idle_add(_reset)

    # ---------- 安装 ----------
    def on_install(self, _btn, item):
        action = resolve_action(item)
        if action["kind"] == "web":
            self.log(self.s("open_web").format(name=self.item_name(item)))
            subprocess.Popen(["xdg-open", action["url"]])
            return
        if action["kind"] == "none":
            self.log(self.s("unsupported_reason"))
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
            action = resolve_action(item)
            kind = action["kind"]
            if kind == "apt":
                self.log(self.s("preparing"))
                code = self.run_cmd(apt_install_cmd(action["pkgs"]))
            elif kind in ("dnf", "pacman", "zypper"):
                self.log(self.s("preparing"))
                code = self.run_cmd(
                    native_install_cmd(kind, action["pkgs"]))
            elif kind == "flatpak":
                self.log(self.s("preparing"))
                code = self.run_cmd(flatpak_install_cmd(action["flatpak"]))
                global _flatpak_cache
                _flatpak_cache = None
            elif kind in ("deb", "rpm"):
                os.makedirs(DOWNLOAD_DIR, exist_ok=True)
                path = os.path.join(DOWNLOAD_DIR, action["file"])
                self.log(self.s("downloading"))
                code = self.run_cmd(
                    ["curl", "-sS", "-L", "--fail", "-o", path,
                     action["url"]])
                if code == 0:
                    self.log(self.s("dl_done"))
                    if kind == "deb":
                        code = self.run_cmd(apt_install_cmd([path]))
                    else:
                        code = self.run_cmd(
                            native_install_cmd("rpm", [path]))
                else:
                    self.log(self.s("dl_fail"))
            else:
                code = 1
                self.log(self.s("unsupported_reason"))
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
