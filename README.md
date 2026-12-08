# Dotfiles — Fedora + Hyprland

Cristal oscuro con blur, barra en 3 islas, animaciones fluidas, despertar suave,
modo tapa cerrada con HDMI, puntos de restauración y entorno de desarrollo completo.

## Guardar cambios
    dotsync "mensaje"        # también se ejecuta solo cada día

## Restaurar en un Fedora limpio
    sudo dnf install -y git gh && gh auth login
    gh repo clone dotfiles ~/dotfiles && bash ~/dotfiles/install.sh

## Contenido
- `config/`   Hyprland, Waybar, Wofi, SwayNC, Kitty, GTK, fuentes, VSCodium, Starship
- `bin/`      hyset, dotsync, watts, actualizar, actualizar-hyprland
- `system/`   tapa, suspensión, wifi, audio, snapper, grub-btrfs, GDM, PAM
- `sounds/`   tonos de volumen y brillo
- `packages.txt`, `flatpaks.txt`, `paquetes-congelados.txt`
