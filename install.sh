#!/usr/bin/env bash
# Restaura el entorno completo en un Fedora recién instalado (Secure Boot desactivado).
set -e
D=$(cd "$(dirname "$0")" && pwd)
U=$(whoami)

echo ">> [1/9] Repositorios..."
sudo dnf install -y dnf5-plugins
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

echo ">> [2/9] Paquetes..."
sudo dnf install -y --skip-unavailable $(cat $D/packages.txt)
flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo || true
[ -s $D/flatpaks.txt ] && flatpak install --user -y flathub $(cat $D/flatpaks.txt) || true

echo ">> [3/9] Configuración de usuario..."
mkdir -p ~/.config ~/.local/bin ~/.local/share/sounds/hypr ~/.config/systemd/user ~/.config/autostart
cp -r $D/config/* ~/.config/
cp -f $D/home/.zshrc ~/
cp -f $D/bin/* ~/.local/bin/ && chmod +x ~/.local/bin/* ~/.config/hypr/scripts/*.sh
cp -r $D/sounds/* ~/.local/share/sounds/hypr/ 2>/dev/null || true
cp -f $D/systemd-user/* ~/.config/systemd/user/ 2>/dev/null || true
cp -f $D/autostart/* ~/.config/autostart/ 2>/dev/null || true
mkdir -p "$(xdg-user-dir PICTURES)/Wallpapers" "$(xdg-user-dir PICTURES)/Screenshots"
cp -r $D/wallpapers/* "$(xdg-user-dir PICTURES)/Wallpapers/" 2>/dev/null || true
[ -f $D/config/VSCodium/extensions.txt ] && xargs -n1 codium --install-extension < $D/config/VSCodium/extensions.txt >/dev/null 2>&1 || true

echo ">> [4/9] Fuentes, Waypaper, Starship, Rust, uv, Claude Code..."
mkdir -p ~/.local/share/fonts/SymbolsNerd
curl -fsSL https://github.com/ryanoasis/nerd-fonts/releases/latest/download/NerdFontsSymbolsOnly.tar.xz | tar -xJ -C ~/.local/share/fonts/SymbolsNerd
fc-cache -f >/dev/null
pipx install waypaper --system-site-packages || true
curl -fsSL https://starship.rs/install.sh | sh -s -- -y -b ~/.local/bin >/dev/null
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y >/dev/null
curl -LsSf https://astral.sh/uv/install.sh | sh >/dev/null
curl -fsSL https://claude.ai/install.sh | bash

echo ">> [5/9] Archivos del sistema..."
cd $D/system
for f in $(find etc usr -type f 2>/dev/null); do
  sudo install -Dm644 "$f" "/$f"
done
sudo chmod +x /usr/lib/systemd/system-sleep/* 2>/dev/null || true
sudo sed -i "s/^AutomaticLogin=.*/AutomaticLogin=$U/" /etc/gdm/custom.conf
A=/var/lib/AccountsService/users/$U
sudo touch $A; sudo grep -q '^\[User\]' $A || echo "[User]" | sudo tee -a $A >/dev/null
sudo sed -i '/^Session=/d; /^XSession=/d' $A
sudo sed -i "/^\[User\]/a Session=hyprland\nXSession=hyprland" $A
cd - >/dev/null

echo ">> [6/9] Tema..."
~/.config/hypr/scripts/session-theme.sh hypr
gsettings set org.gnome.desktop.interface color-scheme 'prefer-dark'

echo ">> [7/9] Puntos de restauración..."
sudo snapper -c root create-config / 2>/dev/null || true
sudo snapper -c root set-config "TIMELINE_CREATE=no" "NUMBER_CLEANUP=yes" "NUMBER_LIMIT=10" "NUMBER_LIMIT_IMPORTANT=5"
sudo systemctl enable --now snapper-cleanup.timer
T=$(mktemp -d); git clone -q --depth=1 https://github.com/Antynea/grub-btrfs.git $T/g
sudo make -C $T/g install >/dev/null 2>&1 || true; rm -rf $T
sudo install -Dm644 $D/system/etc/default/grub-btrfs/config /etc/default/grub-btrfs/config
sudo systemctl enable --now grub-btrfsd || true

echo ">> [8/9] Arranque, energía y servicios..."
sudo grubby --update-kernel=ALL --args="quiet rhgb loglevel=3 rd.udev.log_level=3 vt.global_cursor_default=0"
sudo grub2-editenv - set menu_auto_hide=1
sudo grub2-mkconfig -o /boot/grub2/grub.cfg >/dev/null
sudo systemctl enable thermald 2>/dev/null || true
sudo usermod -s /usr/bin/zsh $U
systemctl --user daemon-reload
systemctl --user enable dotsync.timer
for P in ~/.config/mozilla/firefox/*.default* ~/.mozilla/firefox/*.default*; do
  [ -d "$P" ] && cp -f $D/firefox/user.js "$P/" && break
done

echo ">> [9/9] Congelar Hyprland..."
[ -s $D/paquetes-congelados.txt ] && sudo dnf versionlock add $(cat $D/paquetes-congelados.txt) || true
sudo snapper -c root create -d "Sistema restaurado desde dotfiles" -u important=yes

echo
echo ">> Todo restaurado. Reinicia el equipo."
echo "   Firefox: ábrelo una vez antes de correr el script si quieres que se apliquen sus ajustes."
