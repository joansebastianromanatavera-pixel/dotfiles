#!/bin/sh
# Ajustes de ahorro (equivalentes a powertop). Revertir: sudo systemctl disable ahorro-energia && reiniciar
for d in /sys/bus/pci/devices/*/power/control; do echo auto > "$d" 2>/dev/null; done
echo 0 > /proc/sys/kernel/nmi_watchdog
echo 1500 > /proc/sys/vm/dirty_writeback_centisecs
[ -w /sys/module/snd_hda_intel/parameters/power_save ] && echo 1 > /sys/module/snd_hda_intel/parameters/power_save
exit 0
