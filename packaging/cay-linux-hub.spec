Name:           cay-linux-hub
Version:        1.3.0
Release:        1%{?dist}
Summary:        Graphical one-click setup tool for Linux beginners
License:        MIT
URL:            https://github.com/chengzihang0531-ctrl/cay-linux-hub
Source0:        %{url}/archive/refs/tags/v%{version}.tar.gz
BuildArch:      noarch
Requires:       python3, python3-gobject, gtk3, polkit

%description
Install common apps and a Chinese environment with button clicks,
no terminal commands needed. Supports apt/dnf/pacman/zypper systems.

%prep
%autosetup -n cay-linux-hub-%{version}

%install
install -Dm644 cay_manager.py %{buildroot}%{_datadir}/cay-linux-hub/cay_manager.py
install -Dm755 pkg2/usr/bin/cay-linux-hub %{buildroot}%{_bindir}/cay-linux-hub
install -Dm755 pkg2/usr/bin/cay-linux-manager %{buildroot}%{_bindir}/cay-linux-manager
install -Dm644 pkg2/usr/share/applications/cay-linux-hub.desktop \
  %{buildroot}%{_datadir}/applications/cay-linux-hub.desktop

%files
%{_bindir}/cay-linux-hub
%{_bindir}/cay-linux-manager
%{_datadir}/cay-linux-hub/cay_manager.py
%{_datadir}/applications/cay-linux-hub.desktop
