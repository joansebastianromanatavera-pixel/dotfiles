#!/bin/sh
# Ajustes de ahorro (equivalentes a powertop). Revertir: sudo systemctl disable ahorro-energia && reiniciar
for p in /sys/bus/pci/devices/*; do
  case "$(cat $p/class)" in 0x02*|0x03*|0x0c03*|0x0880*) echo on > $p/power/control ;; *) echo auto > $p/power/control ;; esac 2>/dev/null
done
echo 0 > /proc/sys/kernel/nmi_watchdog
echo 1500 > /proc/sys/vm/dirty_writeback_centisecs
[ -w /sys/module/snd_hda_intel/parameters/power_save ] && echo 1 > /sys/module/snd_hda_intel/parameters/power_save
exit 0
