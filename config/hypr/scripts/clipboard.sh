#!/usr/bin/env bash
cliphist list | wofi --dmenu --prompt "Portapapeles" | cliphist decode | wl-copy
