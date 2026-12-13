local mainMod     = "SUPER"
local terminal    = "kitty"
local fileManager = "nautilus"
local browser     = "firefox"
local menu        = "pkill -x wofi || wofi --show drun"
local s           = "~/.config/hypr/scripts/"

-- Apps
hl.bind(mainMod .. " + V", hl.dsp.exec_cmd("~/.config/hypr/scripts/app.sh '^(codium|VSCodium)$' codium --ozone-platform=wayland"))
hl.bind("ALT + space",          hl.dsp.exec_cmd(menu))
hl.bind(mainMod .. " + Return", hl.dsp.exec_cmd(terminal))
hl.bind(mainMod .. " + T",      hl.dsp.exec_cmd(terminal))
hl.bind(mainMod .. " + E",      hl.dsp.exec_cmd(fileManager))
hl.bind(mainMod .. " + B",      hl.dsp.exec_cmd(browser))

-- Ventanas
hl.bind(mainMod .. " + Q", hl.dsp.exec_cmd(terminal))
hl.bind(mainMod .. " + C", hl.dsp.window.close())
hl.bind(mainMod .. " + F",         hl.dsp.window.fullscreen({ action = "toggle" }))
hl.bind(mainMod .. " + SHIFT + F", hl.dsp.window.float({ action = "toggle" }))
hl.bind(mainMod .. " + J",         hl.dsp.layout("togglesplit"))
hl.bind("ALT + Tab",               hl.dsp.window.cycle_next({}))

-- Foco, mover y redimensionar
for _, d in ipairs({ "left", "right", "up", "down" }) do
    hl.bind(mainMod .. " + " .. d,             hl.dsp.focus({ direction = d }))
    hl.bind(mainMod .. " + SHIFT + " .. d,     hl.dsp.window.move({ direction = d }))
end
hl.bind(mainMod .. " + CTRL + left",  hl.dsp.window.resize({ x = -40, y = 0 }),  { repeating = true })
hl.bind(mainMod .. " + CTRL + right", hl.dsp.window.resize({ x = 40,  y = 0 }),  { repeating = true })
hl.bind(mainMod .. " + CTRL + up",    hl.dsp.window.resize({ x = 0,   y = -40 }), { repeating = true })
hl.bind(mainMod .. " + CTRL + down",  hl.dsp.window.resize({ x = 0,   y = 40 }),  { repeating = true })

-- Espacios de trabajo
for i = 1, 10 do
    local key = i % 10
    hl.bind(mainMod .. " + " .. key,         hl.dsp.focus({ workspace = i }))
    hl.bind(mainMod .. " + SHIFT + " .. key, hl.dsp.window.move({ workspace = i }))
end
hl.bind(mainMod .. " + Tab",        hl.dsp.focus({ workspace = "e+1" }))
hl.bind(mainMod .. " + mouse_down", hl.dsp.focus({ workspace = "e+1" }))
hl.bind(mainMod .. " + mouse_up",   hl.dsp.focus({ workspace = "e-1" }))
hl.bind(mainMod .. " + S",          hl.dsp.workspace.toggle_special("magic"))
hl.bind(mainMod .. " + ALT + S",    hl.dsp.window.move({ workspace = "special:magic" }))

-- Ratón
hl.bind(mainMod .. " + mouse:272", hl.dsp.window.drag(),   { mouse = true })
hl.bind(mainMod .. " + mouse:273", hl.dsp.window.resize(), { mouse = true })

-- Capturas (se guardan en Pictures/Screenshots y se copian)
hl.bind("Print",                   hl.dsp.exec_cmd(s .. "screenshot.sh region"))
hl.bind(mainMod .. " + SHIFT + S", hl.dsp.exec_cmd(s .. "screenshot.sh region"))
hl.bind("SHIFT + Print",           hl.dsp.exec_cmd(s .. "screenshot.sh full"))
hl.bind("ALT + Print",             hl.dsp.exec_cmd(s .. "screenshot.sh window"))

-- Fondos, portapapeles, sistema
hl.bind(mainMod .. " + W",         hl.dsp.exec_cmd(s .. "wallpaper.sh"))
hl.bind(mainMod .. " + SHIFT + W", hl.dsp.exec_cmd(s .. "wallpaper.sh random"))
hl.bind(mainMod .. " + L",         hl.dsp.exec_cmd("~/.config/hypr/scripts/lock.sh"))
hl.bind(mainMod .. " + Escape",    hl.dsp.exec_cmd(s .. "powermenu.sh"))
hl.bind(mainMod .. " + SHIFT + R", hl.dsp.exec_cmd("hyprctl reload && pkill waybar; waybar & disown"))
hl.bind(mainMod .. " + M", hl.dsp.exit())

-- Teclas multimedia
hl.bind("XF86AudioRaiseVolume", hl.dsp.exec_cmd("~/.config/hypr/scripts/osd.sh vol-up"), { locked = true, repeating = true })
hl.bind("XF86AudioLowerVolume", hl.dsp.exec_cmd("~/.config/hypr/scripts/osd.sh vol-down"),      { locked = true, repeating = true })
hl.bind("XF86AudioMute",        hl.dsp.exec_cmd("~/.config/hypr/scripts/osd.sh mute"),     { locked = true })
hl.bind("XF86AudioMicMute",     hl.dsp.exec_cmd("wpctl set-mute @DEFAULT_AUDIO_SOURCE@ toggle"),   { locked = true })
hl.bind("XF86MonBrightnessUp",  hl.dsp.exec_cmd("~/.config/hypr/scripts/osd.sh bri-up"),                  { locked = true, repeating = true })
hl.bind("XF86MonBrightnessDown",hl.dsp.exec_cmd("~/.config/hypr/scripts/osd.sh bri-down"),                  { locked = true, repeating = true })
hl.bind("XF86AudioNext",  hl.dsp.exec_cmd("playerctl next"),       { locked = true })
hl.bind("XF86AudioPause", hl.dsp.exec_cmd("playerctl play-pause"), { locked = true })
hl.bind("XF86AudioPlay",  hl.dsp.exec_cmd("playerctl play-pause"), { locked = true })
hl.bind("XF86AudioPrev",  hl.dsp.exec_cmd("playerctl previous"),   { locked = true })

-- Minimizar
hl.bind("SUPER + H",         hl.dsp.window.move({ workspace = "special:minimized", follow = false }))
hl.bind("SUPER + SHIFT + H", hl.dsp.workspace.toggle_special("minimized"))
hl.bind("SUPER + K", hl.dsp.exec_cmd("~/.config/hypr/scripts/atajos.sh"))
hl.bind("F8", hl.dsp.exec_cmd("~/.config/hypr/scripts/silencio.sh"))
hl.bind("SUPER + N", hl.dsp.exec_cmd("~/.config/hypr/scripts/menu-apagar.sh"))
hl.bind("SUPER + A", hl.dsp.exec_cmd("~/.config/hypr/scripts/claude-flotante.sh"))
hl.bind("SUPER + SHIFT + A", hl.dsp.exec_cmd("wpctl set-mute @DEFAULT_AUDIO_SOURCE@ toggle"))
hl.bind("SUPER + SPACE", hl.dsp.exec_cmd("~/.config/hypr/scripts/mic.sh"))
hl.bind("SUPER + X", hl.dsp.exec_cmd("~/.config/hypr/scripts/cancelar.sh"))
