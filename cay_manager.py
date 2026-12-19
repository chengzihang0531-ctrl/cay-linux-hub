#!/usr/bin/env python3
"""Cay Linux 管家 — 给 Linux 新手的图形化一键配置工具。
点按钮安装常用软件与中文环境，不用敲命令。
"""
import os
import shlex
import shutil
import subprocess
import threading

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib, Pango  # noqa: E402

# pkexec 弹图形密码框需要 DBUS 会话地址；从桌面图标/远程启动时可能缺失，
# 缺了它会退回文本认证并直接报错，所以启动时补上。
_uid = os.getuid()
os.environ.setdefault("XDG_RUNTIME_DIR", f"/run/user/{_uid}")
os.environ.setdefault("DBUS_SESSION_BUS_ADDRESS",
                      f"unix:path=/run/user/{_uid}/bus")
os.environ.setdefault("DISPLAY", ":0")

APP_NAME = "Cay Linux 管家"
DOWNLOAD_DIR = os.path.expanduser("~/Downloads/cay-manager")

# type: apt = 系统软件源安装; deb = 官方 deb 下载安装
# check_pkg: 用 dpkg 检测的包名; check_cmd: 用命令存在检测
ITEMS = [
    # ---- 常用软件 ----
    dict(cat="常用软件", name="Google Chrome", desc="谷歌浏览器，日常上网、看视频",
         type="deb", url="https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb",
         file="google-chrome.deb", check_pkg="google-chrome-stable"),
    dict(cat="常用软件", name="微信", desc="微信 Linux 官方版，聊天、传文件",
         type="deb", url="https://dldir1v6.qq.com/weixin/Universal/Linux/WeChatLinux_x86_64.deb",
         file="wechat.deb", check_pkg="wechat"),
    dict(cat="常用软件", name="QQ", desc="QQ Linux 官方版（官网下载 deb 后双击安装）",
         type="web", url="https://im.qq.com/linuxqq/index.shtml",
         check_pkg="linuxqq"),
    dict(cat="常用软件", name="LibreOffice 办公套件", desc="文档、表格、演示，兼容 Office 文件",
         type="apt", pkgs=["libreoffice"], check_pkg="libreoffice-writer"),
    dict(cat="常用软件", name="VLC 播放器", desc="什么格式都能播的视频播放器",
         type="apt", pkgs=["vlc"], check_pkg="vlc"),
    dict(cat="常用软件", name="GIMP 修图", desc="免费图片编辑，功能接近 Photoshop",
         type="apt", pkgs=["gimp"], check_pkg="gimp"),
    dict(cat="常用软件", name="Visual Studio Code", desc="写代码用的编辑器",
         type="deb", url="https://code.visualstudio.com/sha/download?build=stable&os=linux-deb-x64",
         file="vscode.deb", check_pkg="code"),
    # ---- 中文环境 ----
    dict(cat="中文环境", name="Fcitx5 拼音输入法", desc="打中文必备，Ctrl+空格切换中英文",
         type="apt", pkgs=["fcitx5", "fcitx5-chinese-addons"],
         check_pkg="fcitx5", post=["im-config", "-n", "fcitx5"],
         note="装完注销重新登录，在「Fcitx 5 配置」里添加拼音"),
    dict(cat="中文环境", name="思源黑体", desc="中文显示更清晰，不缺字",
         type="apt", pkgs=["fonts-noto-cjk"], check_pkg="fonts-noto-cjk"),
    # ---- 系统工具 ----
    dict(cat="系统工具", name="Timeshift 系统备份", desc="给系统拍快照，出问题一键还原",
         type="apt", pkgs=["timeshift"], check_pkg="timeshift"),
    dict(cat="系统工具", name="htop 任务查看", desc="看 CPU、内存被谁占了",
         type="apt", pkgs=["htop"], check_pkg="htop"),
    dict(cat="系统工具", name="neofetch 系统信息", desc="一键显示系统配置信息",
         type="apt", pkgs=["neofetch"], check_pkg="neofetch"),
    dict(cat="系统工具", name="解压工具", desc="解压 zip、7z、rar 等压缩包",
         type="apt", pkgs=["p7zip-full", "unrar"],
         check_pkgs=["p7zip-full", "unrar"]),
]

CATEGORIES = ["常用软件", "中文环境", "系统工具"]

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
    """一条 pkexec 命令完成：开 universe 源 + 刷新索引 + 安装。
    新装的机器常常没开 universe（VLC、输入法等都在里面），不先处理会直接
    报 Unable to locate package。索引刷新失败也不中断，缓存里有的照样装。
    """
    script = (
        "export DEBIAN_FRONTEND=noninteractive; "
        "if command -v add-apt-repository >/dev/null 2>&1; then "
        "add-apt-repository -y --no-update universe; fi; "
        "apt-get update || true; "
        "apt-get install -y " + " ".join(shlex.quote(t) for t in targets)
    )
    return ["pkexec", "sh", "-c", script]


class Manager(Gtk.Window):
    def __init__(self):
        super().__init__(title=APP_NAME)
        self.set_default_size(880, 600)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.busy = False
        self.current_cat = CATEGORIES[0]
        self.cat_buttons = {}

        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(
            self.get_screen(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

        root = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        self.add(root)

        # 左侧栏
        sidebar = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        sidebar.get_style_context().add_class("sidebar")
        sidebar.set_size_request(170, -1)
        logo = Gtk.Label(label="Cay 管家", xalign=0)
        logo.get_style_context().add_class("title")
        logo.set_margin_start(18)
        logo.set_margin_top(18)
        logo.set_margin_bottom(4)
        sidebar.pack_start(logo, False, False, 0)
        sub = Gtk.Label(label="Linux 新手一键配置", xalign=0)
        sub.get_style_context().add_class("subtitle")
        sub.set_margin_start(18)
        sub.set_margin_bottom(16)
        sidebar.pack_start(sub, False, False, 0)
        for cat in CATEGORIES:
            btn = Gtk.Button(label=cat)
            btn.get_child().set_xalign(0)
            btn.connect("clicked", self.on_cat, cat)
            sidebar.pack_start(btn, False, False, 0)
            self.cat_buttons[cat] = btn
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

        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.card_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        scroll.add(self.card_box)
        right.pack_start(scroll, True, True, 0)

        log_label = Gtk.Label(label="安装日志", xalign=0)
        log_label.get_style_context().add_class("subtitle")
        log_label.set_margin_top(10)
        right.pack_start(log_label, False, False, 4)
        log_scroll = Gtk.ScrolledWindow()
        log_scroll.set_size_request(-1, 110)
        log_scroll.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        self.log_view = Gtk.TextView()
        self.log_view.set_editable(False)
        self.log_view.get_style_context().add_class("logview")
        self.log_buf = self.log_view.get_buffer()
        log_scroll.add(self.log_view)
        right.pack_start(log_scroll, False, False, 0)

        self.log("欢迎使用 Cay Linux 管家。点「安装」即可，安装时会弹出密码框，输入你的开机密码。")
        self.show_category(self.current_cat)

    # ---------- 界面 ----------
    def on_cat(self, _btn, cat):
        self.show_category(cat)

    def show_category(self, cat):
        self.current_cat = cat
        self.cat_title.set_text(cat)
        for name, btn in self.cat_buttons.items():
            ctx = btn.get_style_context()
            if name == cat:
                ctx.add_class("active")
            else:
                ctx.remove_class("active")
        for child in self.card_box.get_children():
            self.card_box.remove(child)
        for item in ITEMS:
            if item["cat"] == cat:
                self.card_box.pack_start(self.make_card(item), False, False, 0)
        self.card_box.show_all()

    def make_card(self, item):
        installed = is_installed(item)
        card = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        card.get_style_context().add_class("card")

        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        name = Gtk.Label(label=item["name"], xalign=0)
        name.get_style_context().add_class("card-name")
        desc = Gtk.Label(label=item["desc"], xalign=0)
        desc.get_style_context().add_class("card-desc")
        desc.set_line_wrap(True)
        texts.pack_start(name, False, False, 2)
        texts.pack_start(desc, False, False, 0)
        card.pack_start(texts, True, True, 0)

        status = Gtk.Label(label="● 已安装" if installed else "○ 未安装")
        status.get_style_context().add_class("status-ok" if installed else "status-no")
        status.set_margin_end(14)
        card.pack_start(status, False, False, 0)

        label = "已安装" if installed else ("打开官网" if item["type"] == "web" else "安装")
        btn = Gtk.Button(label=label)
        btn.get_style_context().add_class("done-btn" if installed else "install-btn")
        btn.set_sensitive(not installed
                          and (not self.busy or item["type"] == "web"))
        btn.set_valign(Gtk.Align.CENTER)
        btn.connect("clicked", self.on_install, item)
        card.pack_start(btn, False, False, 0)
        return card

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
            mark = self.log_buf.create_mark(None, self.log_buf.get_end_iter(), False)
            self.log_view.scroll_mark_onscreen(mark)
            return False
        GLib.idle_add(_append)

    # ---------- 安装 ----------
    def on_install(self, _btn, item):
        if item["type"] == "web":
            self.log(f"打开官网下载页：{item['name']}，下载 deb 包后双击即可安装")
            subprocess.Popen(["xdg-open", item["url"]])
            return
        if self.busy:
            return
        self.busy = True
        self.show_category(self.current_cat)
        threading.Thread(target=self.install_worker, args=(item,), daemon=True).start()

    def run_cmd(self, cmd):
        """运行命令并实时把输出写进日志，返回退出码。"""
        self.log("$ " + " ".join(cmd))
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True)
        for line in proc.stdout:
            self.log(line)
        proc.wait()
        return proc.returncode

    def install_worker(self, item):
        try:
            self.log(f"开始安装：{item['name']}")
            if item["type"] == "apt":
                self.log("正在准备软件源并安装，第一次会久一点…")
                code = self.run_cmd(apt_install_cmd(item["pkgs"]))
            else:  # deb
                os.makedirs(DOWNLOAD_DIR, exist_ok=True)
                path = os.path.join(DOWNLOAD_DIR, item["file"])
                self.log("正在下载官方安装包，请稍等…")
                # -sS：关掉进度条（它的回车符会把日志刷爆），只留错误
                code = self.run_cmd(
                    ["curl", "-sS", "-L", "--fail", "-o", path, item["url"]])
                if code == 0:
                    self.log("下载完成，正在安装…")
                    code = self.run_cmd(apt_install_cmd([path]))
                else:
                    self.log("下载失败，可能是网络问题。可以稍后再试。")
            if code == 0 and item.get("post"):
                self.run_cmd(item["post"])
            if code == 0 and is_installed(item):
                self.log(f"✔ {item['name']} 安装完成")
                if item.get("note"):
                    self.log("提示：" + item["note"])
            elif code == 0:
                self.log(f"{item['name']} 安装命令已执行，但未检测到，请查看上方日志")
            else:
                self.log(f"✘ {item['name']} 安装失败（退出码 {code}），请查看上方日志")
                if code in (126, 127):
                    self.log("提示：这通常是管理员密码没通过或取消了密码框。"
                             "点安装后会弹出密码框，请输入你的系统登录密码再确认。")
        except Exception as exc:  # noqa: BLE001
            self.log(f"出错：{exc}")
        finally:
            self.busy = False
            GLib.idle_add(self.show_category, self.current_cat)


def main():
    win = Manager()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
