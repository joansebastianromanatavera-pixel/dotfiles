#!/usr/bin/env bash
# Restaura el entorno Hyprland completo en un Fedora recién instalado
set -e
D=$(cd "$(dirname "$0")" && pwd)
U=$(whoami)

echo ">> Repositorios..."
sudo dnf copr enable -y ashbuk/Hyprland-Fedora
sudo rpm --import https://gitlab.com/paulcarroty/vscodium-deb-rpm-repo/raw/master/pub.gpg
sudo tee /etc/yum.repos.d/vscodium.repo >/dev/null <<'R'
[gitlab.com_paulcarroty_vscodium_repo]
name=VSCodium
baseurl=https://download.vscodium.com/rpms/
enabled=1
gpgcheck=1
repo_gpgcheck=1
gpgkey=https://gitlab.com/paulcarroty/vscodium-deb-rpm-repo/raw/master/pub.gpg
R

echo ">> Paquetes..."
sudo dnf install -y --skip-unavailable $(cat $D/packages.txt) \
  hyprland xdg-desktop-portal-hyprland hyprlock hypridle kitty waybar wofi SwayNotificationCenter swaybg \
  grim slurp wl-clipboard cliphist jq libnotify brightnessctl playerctl pavucontrol mate-polkit blueman \
  wlr-randr adw-gtk3-theme papirus-icon-theme adwaita-qt5 adwaita-qt6 rsms-inter-fonts jetbrains-mono-fonts-all \
  glibc-langpack-es codium zsh zsh-autosuggestions zsh-syntax-highlighting eza bat fzf ripgrep pipx rsync

echo ">> Configuración..."
mkdir -p ~/.config ~/.local/bin ~/.local/share/icons
cp -r $D/config/* ~/.config/
cp -f $D/home/.zshrc ~/ 2>/dev/null || true
cp -f $D/bin/* ~/.local/bin/ && chmod +x ~/.local/bin/* ~/.config/hypr/scripts/*.sh
cp -r $D/icons/* ~/.local/share/icons/
mkdir -p "$(xdg-user-dir PICTURES)/Wallpapers" "$(xdg-user-dir PICTURES)/Screenshots"
cp -r $D/wallpapers/* "$(xdg-user-dir PICTURES)/Wallpapers/" 2>/dev/null || true

echo ">> Fuentes y extras..."
mkdir -p ~/.local/share/fonts/SymbolsNerd
curl -fsSL https://github.com/ryanoasis/nerd-fonts/releases/latest/download/NerdFontsSymbolsOnly.tar.xz | tar -xJ -C ~/.local/share/fonts/SymbolsNerd
curl -fsSL https://github.com/ful1e5/Bibata_Cursor/releases/latest/download/Bibata-Modern-Ice.tar.xz | tar -xJ -C ~/.local/share/icons
fc-cache -f >/dev/null
pipx install waypaper --system-site-packages || true
curl -fsSL https://starship.rs/install.sh | sh -s -- -y -b ~/.local/bin >/dev/null

echo ">> Tema..."
gsettings set org.gnome.desktop.interface gtk-theme 'adw-gtk3-dark'
gsettings set org.gnome.desktop.interface color-scheme 'prefer-dark'
gsettings set org.gnome.desktop.interface icon-theme 'Papirus-Dark'
gsettings set org.gnome.desktop.interface cursor-theme 'iPad-Pointer'
gsettings set org.gnome.desktop.interface font-name 'Inter 11'
gsettings set org.gnome.desktop.interface monospace-font-name 'JetBrains Mono 11'
gsettings set org.gnome.desktop.interface font-antialiasing 'grayscale'
gsettings set org.gnome.desktop.interface font-hinting 'slight'
gsettings set org.gnome.desktop.wm.preferences button-layout ''

echo ">> Sistema (tapa, llavero, inicio, arranque)..."
sudo mkdir -p /etc/systemd/logind.conf.d
printf '[Login]\nHandleLidSwitch=suspend\nHandleLidSwitchExternalPower=suspend\nHandleLidSwitchDocked=ignore\n' | sudo tee /etc/systemd/logind.conf.d/10-lid.conf >/dev/null
grep -qw deep /sys/power/mem_sleep && sudo grubby --update-kernel=ALL --args="mem_sleep_default=deep"
grep -q pam_gnome_keyring /etc/pam.d/hyprlock || echo "auth       optional     pam_gnome_keyring.so" | sudo tee -a /etc/pam.d/hyprlock >/dev/null
sudo grep -q '^\[daemon\]' /etc/gdm/custom.conf || echo "[daemon]" | sudo tee -a /etc/gdm/custom.conf >/dev/null
sudo sed -i '/^AutomaticLoginEnable=/d; /^AutomaticLogin=/d' /etc/gdm/custom.conf
sudo sed -i "/^\[daemon\]/a AutomaticLoginEnable=True\nAutomaticLogin=$U" /etc/gdm/custom.conf
A=/var/lib/AccountsService/users/$U
sudo touch $A; sudo grep -q '^\[User\]' $A || echo "[User]" | sudo tee -a $A >/dev/null
sudo sed -i '/^Session=/d; /^XSession=/d' $A
sudo sed -i "/^\[User\]/a Session=hyprland\nXSession=hyprland" $A
sudo grubby --update-kernel=ALL --args="quiet rhgb loglevel=3 rd.udev.log_level=3 vt.global_cursor_default=0"
sudo grub2-editenv - set menu_auto_hide=1
sudo usermod -s /usr/bin/zsh $U

echo
echo ">> Todo restaurado. Reinicia el equipo."
