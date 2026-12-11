#!/usr/bin/env bash
# Abre Claude Code en una ventana flotante pequeña.
exec kitty --class floating-term --title "Claude" \
  -o remember_window_size=no -o initial_window_width=500 -o initial_window_height=640 \
  -e zsh -ic "claude; exec zsh"
