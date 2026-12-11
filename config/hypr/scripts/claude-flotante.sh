#!/usr/bin/env bash
# Abre Claude Code en una ventana flotante pequeña, en la carpeta del asistente y en modo automático.
mkdir -p ~/asistente; cd ~/asistente
exec kitty --class floating-term --title "Claude" \
  -o remember_window_size=no -o initial_window_width=500 -o initial_window_height=640 \
  -e zsh -ic "claude --permission-mode auto; exec zsh"
