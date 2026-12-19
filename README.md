# Cay Linux Hub

> 原 Cay Linux 管家，v1.2.0 起改名为 Cay Linux Hub。/ Formerly Cay Linux Manager, renamed to Cay Linux Hub in v1.2.0.

给 Linux 新手的图形化一键配置工具：点按钮安装常用软件和中文环境，不用敲命令。

A graphical one-click setup tool for Linux beginners: install common apps and a Chinese environment with button clicks, no terminal commands needed.

## 功能 / Features

共 60 个常用软件，7 个分类，带搜索框 / 60 popular apps in 7 categories, with search:

- **常用软件 / Common apps (11)**：Google Chrome、Firefox、Chromium、微信 WeChat、QQ、Telegram、Discord、Thunderbird、Obsidian、qBittorrent、Flameshot
- **中文环境 / Chinese environment (5)**：Fcitx5 拼音 (Pinyin)、Rime、思源黑体 (Noto Sans CJK)、文泉驿 (WenQuanYi)、中文语言包 (Chinese language pack)
- **办公学习 / Office & study (6)**：LibreOffice、WPS Office、Okular、Calibre、Anki、Zotero
- **影音创作 / Media & creation (13)**：VLC、MPV、OBS Studio、Kdenlive、Audacity、Blender、Inkscape、Krita、GIMP、HandBrake、Spotify、Rhythmbox、Shotwell
- **开发工具 / Development (12)**：Visual Studio Code、Git、Docker、Node.js、Python pip、OpenJDK、FileZilla、Remmina、VirtualBox、Wine、Vim、编译工具链 (build tools)
- **游戏娱乐 / Games (2)**：Steam、Lutris
- **系统工具 / System tools (11)**：Timeshift、htop、neofetch、解压工具 (archive tools)、归档管理器 (archive manager)、GParted、BleachBit、Synaptic、GNOME 优化工具 (Tweaks)、防火墙 (gufw)、Xfce 增强包 (goodies)

**中英文切换 / Chinese & English UI**：侧边栏底部或「设置」里一键切换，立即生效并记住选择，下次打开保持。Switch instantly from the sidebar or Settings; your choice is remembered.

**更新设置 / Updates**：「设置」里可查看当前版本、一键检查更新并下载安装新版本；打开时自动检查（可关闭）。Check the current version and update in one click from Settings; automatic check on startup can be turned off.

每个项目真实检测安装状态（dpkg），安装走系统软件源或官方 deb 包，需要管理员权限时通过 pkexec 弹出图形密码框，安装日志实时显示在窗口底部。

Every item shows its real installation status (checked via dpkg). Installs use your system package sources or official .deb packages; when admin rights are needed, a graphical password prompt (pkexec) appears. Install logs stream live at the bottom of the window.

## 系统要求 / Requirements

- Ubuntu / Xubuntu 24.04 或同类 Debian 系发行版 (or similar Debian-based distro)
- Python 3 + PyGObject（GTK 3），Ubuntu/Xubuntu 自带，无需额外安装 (preinstalled on Ubuntu/Xubuntu)

## 使用说明 / Usage

### 方式一：deb 包安装（推荐）/ Option 1: .deb package (recommended)

到本仓库的 **Releases** 页面下载 `cay-linux-hub_1.2.0_all.deb`，双击安装（或右键用软件安装器打开），装完在开始菜单/应用列表里点「Cay Linux Hub」图标打开。卸载在软件中心里搜 cay-linux-hub 删除即可。

Go to this repo's **Releases** page, download `cay-linux-hub_1.2.0_all.deb`, double-click to install, then launch "Cay Linux Hub" from your app menu. To uninstall, remove `cay-linux-hub` in your software center.

也可以用命令安装 / Or install from the terminal:

```bash
wget https://github.com/chengzihang0531-ctrl/cay-linux-hub/releases/download/v1.2.0/cay-linux-hub_1.2.0_all.deb
sudo apt install ./cay-linux-hub_1.2.0_all.deb
cay-linux-hub
```

### 方式二：源码运行 / Option 2: Run from source

### 1. 下载 / Download

在 GitHub 仓库页面点 **Code → Download ZIP**，解压到任意文件夹；或用 git 克隆：

On the GitHub repo page, click **Code → Download ZIP** and extract it anywhere, or clone with git:

```bash
git clone https://github.com/chengzihang0531-ctrl/cay-linux-hub.git
cd cay-linux-hub
```

### 2. 运行 / Run

```bash
python3 cay_manager.py
```

### 3. 安装软件 / Install apps

1. 左侧选择分类，或在顶部搜索框输入软件名。
2. 找到想装的项目，状态显示「○ 未安装」的点 **安装** 按钮。
3. 弹出密码框时输入你的系统登录密码（管理员权限，密码只交给系统验证，本工具不会保存）。
4. 看窗口底部日志滚动，装完状态自动变成「● 已安装」。

1. Pick a category on the left, or search by name at the top.
2. Find the item you want; if it shows "○ Not installed", click **Install**.
3. Enter your system login password when prompted (admin rights; the password goes to the system for verification only and is never stored by this tool).
4. Watch the log at the bottom; when done, the status flips to "● Installed".

### 4. 常见问题 / FAQ

- **装完输入法不能打中文？** 注销重新登录（或重启），打开「Fcitx 5 配置」，把「拼音」加入输入法列表，之后按 Ctrl+空格 切换中英文。
  **Chinese input not working after install?** Log out and back in (or reboot), open "Fcitx 5 Configuration", add "Pinyin" to the input method list, then switch with Ctrl+Space.
- **QQ 为什么是打开官网？** 腾讯官方 deb 直链已失效，按钮会打开 QQ Linux 官网，下载 deb 后双击安装即可。
  **Why does QQ open a website?** Tencent's official .deb direct link is dead, so the button opens the QQ Linux website; download the .deb there and double-click to install.
- **deb 包下载到哪了？** `~/Downloads/cay-manager/`，装完可以删。
  **Where do .deb files go?** `~/Downloads/cay-manager/`; safe to delete after installing.
- **安装失败怎么办？** 看窗口底部日志的最后几行报错，多半是网络问题，换个网络重试；还不行就把日志贴到 GitHub Issues。
  **Install failed?** Check the last lines of the log at the bottom of the window; it is usually a network issue, so retry on another connection, or paste the log into a GitHub Issue.

## 说明 / Notes

- 微信/QQ/VS Code/Chrome 使用官方下载地址，版本随官方更新。
  WeChat/QQ/VS Code/Chrome are downloaded from official sources; versions follow upstream.
- 本工具不包含任何代理/翻墙功能。
  This tool contains no proxy or circumvention features.

## 更新日志 / Changelog

### v1.2.0 (2026-12-19)

改名：Cay Linux 管家 → Cay Linux Hub，名字更清爽。仓库、安装包、命令同步更名（旧命令 cay-linux-manager 保留兼容，旧仓库链接自动跳转）。功能不变。

Renamed: Cay Linux Manager → Cay Linux Hub, a cleaner name. Repo, package and command renamed accordingly (the old cay-linux-manager command still works, old repo links redirect). No functional changes.

### v1.1.0 (2026-12-19)

软件目录从 13 个扩充到 60 个（7 个分类：常用软件/中文环境/办公学习/影音创作/开发工具/游戏娱乐/系统工具），新增搜索框。新增中英文界面切换（侧边栏和设置里都能切，记住选择）。新增更新设置：查看版本、一键检查更新并下载安装、打开时自动检查开关。

Catalog expanded from 13 to 60 apps in 7 categories, with search. Added Chinese/English UI switching (sidebar and Settings, remembered). Added update settings: version display, one-click update check and install, and an auto-check toggle.


### v1.0.1 (2026-12-19)

修复安装全部失败的 bug：程序启动时缺少 DBUS 会话地址，pkexec 弹不出图形密码框，退回文本认证后直接报错（`Error creating textual authentication agent`）。现在启动时自动补齐会话环境，密码框正常弹出。同时：安装前自动启用 universe 软件源并刷新索引；下载进度条不再刷爆日志；安装日志保存到 `~/.cache/cay-manager.log` 方便排查；密码没通过时给出明确提示。

Fixed installs always failing: the app was missing the DBUS session address at startup, so pkexec could not show the graphical password prompt and fell back to textual authentication, which errored out (`Error creating textual authentication agent`). The session environment is now set up automatically. Also: universe repo is enabled and the package index refreshed before installing; download progress no longer floods the log; install logs are saved to `~/.cache/cay-manager.log`; a clear hint is shown when authentication fails.

### v1.0.0 (2026-12-19)

第一版。/ First release.

## 许可证 / License

MIT
