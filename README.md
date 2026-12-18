# Cay Linux 管家 / Cay Linux Manager

给 Linux 新手的图形化一键配置工具：点按钮安装常用软件和中文环境，不用敲命令。

A graphical one-click setup tool for Linux beginners: install common apps and a Chinese environment with button clicks, no terminal commands needed.

## 功能 / Features

- **常用软件 / Common apps**：Google Chrome、微信 WeChat、QQ、LibreOffice、VLC、GIMP、Visual Studio Code
- **中文环境 / Chinese environment**：Fcitx5 拼音输入法 (Pinyin input method)、思源黑体 (Noto Sans CJK font)
- **系统工具 / System tools**：Timeshift 系统备份 (system backup)、htop、neofetch、解压工具 (archive tools)

每个项目真实检测安装状态（dpkg），安装走系统软件源或官方 deb 包，需要管理员权限时通过 pkexec 弹出图形密码框，安装日志实时显示在窗口底部。

Every item shows its real installation status (checked via dpkg). Installs use your system package sources or official .deb packages; when admin rights are needed, a graphical password prompt (pkexec) appears. Install logs stream live at the bottom of the window.

## 系统要求 / Requirements

- Ubuntu / Xubuntu 24.04 或同类 Debian 系发行版 (or similar Debian-based distro)
- Python 3 + PyGObject（GTK 3），Ubuntu/Xubuntu 自带，无需额外安装 (preinstalled on Ubuntu/Xubuntu)

## 使用说明 / Usage

### 方式一：deb 包安装（推荐）/ Option 1: .deb package (recommended)

到本仓库的 **Releases** 页面下载 `cay-linux-manager_1.0.0_all.deb`，双击安装（或右键用软件安装器打开），装完在开始菜单/应用列表里点「Cay Linux 管家」图标打开。卸载在软件中心里搜 cay-linux-manager 删除即可。

Go to this repo's **Releases** page, download `cay-linux-manager_1.0.0_all.deb`, double-click to install, then launch "Cay Linux Manager" from your app menu. To uninstall, remove `cay-linux-manager` in your software center.

也可以用命令安装 / Or install from the terminal:

```bash
wget https://github.com/chengzihang0531-ctrl/cay-linux-manager/releases/download/v1.0.0/cay-linux-manager_1.0.0_all.deb
sudo apt install ./cay-linux-manager_1.0.0_all.deb
cay-linux-manager
```

### 方式二：源码运行 / Option 2: Run from source

### 1. 下载 / Download

在 GitHub 仓库页面点 **Code → Download ZIP**，解压到任意文件夹；或用 git 克隆：

On the GitHub repo page, click **Code → Download ZIP** and extract it anywhere, or clone with git:

```bash
git clone https://github.com/chengzihang0531-ctrl/cay-linux-manager.git
cd cay-linux-manager
```

### 2. 运行 / Run

```bash
python3 cay_manager.py
```

### 3. 安装软件 / Install apps

1. 左侧选择分类（常用软件 / 中文环境 / 系统工具）。
2. 找到想装的项目，状态显示「○ 未安装」的点 **安装** 按钮。
3. 弹出密码框时输入你的系统登录密码（管理员权限，密码只交给系统验证，本工具不会保存）。
4. 看窗口底部日志滚动，装完状态自动变成「● 已安装」。

1. Pick a category on the left (Common apps / Chinese environment / System tools).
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

## 许可证 / License

MIT
