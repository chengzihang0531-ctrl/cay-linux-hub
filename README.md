# Cay Linux Hub

> **English:** One-click graphical setup for Linux beginners: 103 apps, batch install with checkboxes, no commands. Ubuntu full support; Debian/Fedora/Arch basic; openSUSE experimental; other Linux from source. Download: [Releases](https://github.com/chengzihang0531-ctrl/cay-linux-hub/releases)

> 原 Cay Linux 管家，v1.2.0 起改名为 Cay Linux Hub。/ Formerly Cay Linux Manager, renamed to Cay Linux Hub in v1.2.0.

给 Linux 新手的图形化一键配置工具：点按钮安装常用软件和中文环境，不用敲命令。

A graphical one-click setup tool for Linux beginners: install common apps and a Chinese environment with button clicks, no terminal commands needed.

## 功能 / Features

共 103 个常用软件，8 个分类，带搜索框，每个软件都有可点击的官网链接 / 103 popular apps in 8 categories, with search and a clickable official-site link on every app:
- **常用软件 / Common apps (21)**：Google Chrome、Firefox、Chromium、Brave、Vivaldi、Microsoft Edge、微信 WeChat、QQ、钉钉 DingTalk、飞书 Feishu、腾讯会议、Telegram、Discord、Thunderbird、Obsidian、qBittorrent、Flameshot、Bitwarden、LocalSend、Syncthing、Nextcloud 客户端
- **国际常用 / Global apps (13)**：WhatsApp 网页版 (web)、Signal、Element、Slack、Zoom、Microsoft Teams 网页版 (web)、Notion 网页版 (web)、Proton Mail 网页版 (web)、YouTube、X (Twitter)、Instagram、Netflix 网页版 (web)、Disney+ 网页版 (web)——没有官方 Linux 版的给官方网页版入口并标注，不装非官方套壳 / apps without an official Linux build open the official web version, clearly labelled; no unofficial wrappers
- **中文环境 / Chinese environment (5)**：Fcitx5 拼音 (Pinyin)、Rime、思源黑体 (Noto Sans CJK)、文泉驿 (WenQuanYi)、中文语言包 (Chinese language pack)
- **办公学习 / Office & study (13)**：LibreOffice、WPS Office、ONLYOFFICE、Okular、Calibre、Anki、Zotero、Joplin、Logseq、Typora、MarkText、Xmind、draw.io
- **影音创作 / Media & creation (16)**：VLC、MPV、OBS Studio、Kdenlive、Shotcut、Audacity、Blender、Inkscape、Krita、GIMP、HandBrake、Spotify、网易云音乐、YesPlayMusic、Rhythmbox、Shotwell
- **开发工具 / Development (15)**：Visual Studio Code、Git、Docker、Node.js、Python pip、OpenJDK、FileZilla、Remmina、VirtualBox、Wine、Vim、编译工具链 (build tools)、Postman、DBeaver、RedisInsight
- **游戏娱乐 / Games (3)**：Steam、Lutris、Heroic 游戏启动器 (Heroic Games Launcher)
- **系统工具 / System tools (17)**：Timeshift、htop、neofetch、解压工具 (archive tools)、归档管理器 (archive manager)、GParted、BleachBit、Synaptic、GNOME 优化工具 (Tweaks)、防火墙 (gufw)、Xfce 增强包 (goodies)、Motrix、aria2、Stacer、Mission Center、PeaZip、Ventoy








**批量安装 / Batch install (v1.4.0)**：每个软件前有勾选框，可跨分类、跨搜索勾选，底部批量栏显示已选数量；点「批量安装」先看确认清单（系统包/官方安装包/Flatpak/官网手动/跳过分组列出），确认后排队逐组安装，同组软件合并成一条命令，管理员密码尽量只弹一次；单个失败不中断整体，可中途取消，最后汇总成功/失败/跳过清单。已安装的勾了也会自动跳过。Tick the checkbox on any app (across categories and search), then hit "Batch install": a confirmation list groups apps into system packages / official packages / Flatpak / manual website download / skipped. Apps in the same group share one command so the admin password is asked once where possible; one failure does not stop the rest, you can cancel midway, and a success/failure/skip summary is shown at the end. Already-installed apps are skipped.

**中英文切换 / Chinese & English UI**：侧边栏底部或「设置」里一键切换，立即生效并记住选择，下次打开保持。Switch instantly from the sidebar or Settings; your choice is remembered.

**更新设置 / Updates**：「设置」里可查看当前版本、一键检查更新并下载安装新版本；打开时自动检查（可关闭）。Check the current version and update in one click from Settings; automatic check on startup can be turned off.

每个项目真实检测安装状态（dpkg），安装走系统软件源或官方 deb 包，需要管理员权限时通过 pkexec 弹出图形密码框，安装日志实时显示在窗口底部。

Every item shows its real installation status (checked via dpkg). Installs use your system package sources or official .deb packages; when admin rights are needed, a graphical password prompt (pkexec) appears. Install logs stream live at the bottom of the window.

## 系统要求 / Requirements

- Python 3 + PyGObject（GTK 3）
- 支持的发行版见下表。打开软件时会自动检测你的系统，设置页会显示支持等级；没有原生包的软件会自动改用 Flatpak 或打开官网，按钮置灰表示当前系统暂不支持自动安装。

Supported distros are listed below. The app detects your system on startup and shows the support level in Settings. Apps without a native package fall back to Flatpak or the official website; a greyed-out button means auto-install is not available on your system yet.

## 发行版适配 / Distro support (v1.3.0)

| 发行版 / Distro | 支持程度 / Support | 包管理器 / PM | 安装本工具 / Install this tool |
|---|---|---|---|
| Ubuntu / Xubuntu 24.04 | 完整支持 Full (实机验证 tested) | apt | deb 包 .deb |
| Debian 12/13、Linux Mint、Pop!_OS、elementary、Zorin、KDE neon 等 Debian 系 | 基本支持 Basic | apt | deb 包 .deb |
| Fedora | 基本支持 Basic | dnf | rpm 包 .rpm |
| Arch Linux / Manjaro / EndeavourOS | 基本支持 Basic | pacman | Arch 包 .pkg.tar.zst 或源码 source |
| openSUSE Leap / Tumbleweed | 实验性 Experimental | zypper | rpm 包 .rpm |
| 其他 / Others | 暂不支持自动安装 Not yet | - | 源码运行 run from source |

说明 / Notes:

- 基本支持 = 包名已逐项核对（Arch 用官方包数据库 API 验证），但未在该发行版实机测试；个别软件可能因仓库差异安装失败，日志会给出原因。
  Basic = package names verified item by item (Arch via the official package API), but not yet tested on real hardware of that distro.
- 需要第三方仓库的软件（如 Fedora 上要 RPM Fusion 的 Steam/Discord/HandBrake）不会静默给你加仓库，改用 Flatpak 版；没装 Flatpak 时按钮打开 Flathub 页面。
  Apps needing third-party repos (e.g. Steam/Discord/HandBrake on Fedora via RPM Fusion) do not silently add repos; the Flatpak build is used instead.
- Arch 上不自动装 AUR 包（安全原因），AUR 独有的软件走 Flatpak 或官网。
  AUR packages are never auto-installed on Arch (safety); AUR-only apps use Flatpak or the official website.
- 个别软件在不同发行版是同类替代：neofetch→fastfetch、Synaptic→dnfdragora/YaST、gufw→firewall-config。
  Some apps are equivalents on other distros: neofetch→fastfetch, Synaptic→dnfdragora/YaST, gufw→firewall-config.

## 使用说明 / Usage

### 方式一：deb 包安装（推荐）/ Option 1: .deb package (recommended)

到本仓库的 **Releases** 页面下载 `cay-linux-hub_1.4.0_all.deb`，双击安装（或右键用软件安装器打开），装完在开始菜单/应用列表里点「Cay Linux Hub」图标打开。卸载在软件中心里搜 cay-linux-hub 删除即可。

Go to this repo's **Releases** page, download `cay-linux-hub_1.4.0_all.deb`, double-click to install, then launch "Cay Linux Hub" from your app menu. To uninstall, remove `cay-linux-hub` in your software center.

Fedora / openSUSE 用户下载 `cay-linux-hub-1.4.0-1.noarch.rpm`，双击或 `sudo dnf install ./cay-linux-hub-1.4.0-1.noarch.rpm`（openSUSE 用 `sudo zypper install ./...rpm`）。Arch 用户下载 `cay-linux-hub-1.4.0-1-any.pkg.tar.zst` 后 `sudo pacman -U ./cay-linux-hub-1.4.0-1-any.pkg.tar.zst`，或用 `packaging/PKGBUILD` 自己打包。

Fedora/openSUSE: download the `.rpm` and double-click, or `sudo dnf install ./cay-linux-hub-1.4.0-1.noarch.rpm` (openSUSE: `sudo zypper install ./...rpm`). Arch: `sudo pacman -U ./cay-linux-hub-1.4.0-1-any.pkg.tar.zst`, or build with `packaging/PKGBUILD`.

也可以用命令安装 / Or install from the terminal:

```bash
wget https://github.com/chengzihang0531-ctrl/cay-linux-hub/releases/download/v1.4.0/cay-linux-hub_1.4.0_all.deb
sudo apt install ./cay-linux-hub_1.4.0_all.deb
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

### v1.4.0 (2026-12-19)

新增批量安装：每个软件加勾选框，分类页可全选本类，底部常驻批量栏（已选数量/清空/批量安装）；确认弹窗按系统包、官方安装包（deb/rpm）、Flatpak、官网手动下载、跳过分组列清单；同组软件合并一条命令安装，管理员密码尽量只弹一次，合并失败时在同一条命令内逐项重试；带进度条和当前项显示，可取消（当前组装完停），单个失败不中断整体，最后汇总成功/失败/跳过。勾选状态在切换分类、搜索、切换语言时保留。软件目录从 60 个扩到 103 个、7 类扩到 8 类（新增「国际常用」：WhatsApp/Teams/Notion 等无官方 Linux 版的给官方网页版入口并标注，Signal/Element/Slack/Zoom 给官方安装方式）；每个软件卡片新增可点击的「官网」链接。

Batch install: every app gets a checkbox, with select-all per category and a persistent batch bar (selected count / clear / batch install). A confirmation dialog lists apps grouped by system packages, official packages (deb/rpm), Flatpak, manual website download and skipped. Apps in the same group are installed with one shared command (admin password asked once where possible, with per-app retries inside the same command if the combined install fails). Progress bar with current app, cancellable (stops after the current group), one failure does not stop the rest, and a success/failure/skip summary at the end. Selection survives category switches, search and language changes. Catalog grew from 60 to 103 apps in 8 categories (new "Global apps": WhatsApp/Teams/Notion and other apps without an official Linux build open the official web version, clearly labelled; Signal/Element/Slack/Zoom install officially). Every app card now has a clickable "Official site" link.

### v1.3.0 (2026-12-19)

适配更多发行版：自动检测系统（/etc/os-release），除 Ubuntu/Debian 系（apt）外新增 Fedora（dnf）、Arch/Manjaro（pacman）、openSUSE（zypper，实验性）。60 个软件逐项映射各发行版包名，没有原生包的改用 Flatpak 或打开官网，不支持的按钮置灰并说明原因；设置页显示当前系统和支持等级。发布包新增 rpm 和 Arch 包（另附 PKGBUILD/spec）。支持分级诚实标注：Ubuntu 完整支持（实机验证），其余基本/实验性。

More distros: the app now detects your system (/etc/os-release) and supports Fedora (dnf), Arch/Manjaro (pacman) and openSUSE (zypper, experimental) in addition to Ubuntu/Debian (apt). All 60 apps are mapped per distro; apps without a native package fall back to Flatpak or the official website, and unsupported ones are greyed out with a reason. Settings shows your system and support level. Release now includes .rpm and Arch packages (plus PKGBUILD/spec). Support levels are labelled honestly: full on Ubuntu (tested), basic/experimental elsewhere.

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
