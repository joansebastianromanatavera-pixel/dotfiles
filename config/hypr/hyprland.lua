------------------
---- MONITORS ----
------------------
hl.monitor({ output = "", mode = "preferred", position = "auto", scale = 1 })

---------------------
---- MY PROGRAMS ----
---------------------
local terminal    = "kitty"
local fileManager = "nautilus"
local menu        = "wofi --show drun"

-------------------
---- AUTOSTART ----
-------------------
hl.on("hyprland.start", function ()
    hl.exec_cmd("~/.config/hypr/scripts/lock-inicio.sh")
    hl.exec_cmd("~/.local/bin/waypaper --restore --backend swaybg")
    hl.exec_cmd("~/.config/hypr/scripts/waybar-inicio.sh")
    hl.exec_cmd("~/.config/hypr/scripts/battery-notify.sh")
    hl.exec_cmd("swaync")
    hl.exec_cmd("wl-paste --watch cliphist store")
    hl.exec_cmd("hypridle")
    hl.exec_cmd("/usr/libexec/polkit-mate-authentication-agent-1")
end)

-------------------------------
---- ENVIRONMENT VARIABLES ----
-------------------------------
hl.env("XCURSOR_SIZE", "16")
hl.env("HYPRCURSOR_SIZE", "16")
hl.env("XCURSOR_THEME", "Adwaita")
hl.env("QT_STYLE_OVERRIDE", "Adwaita-Dark")

-----------------------
---- LOOK AND FEEL ----
-----------------------
hl.config({
    general = {
        gaps_in  = 5,
        gaps_out = 12,
        border_size = 1,
        col = {
            active_border   = "rgba(ffffffaa)",
            inactive_border = "rgba(ffffff1a)",
        },
        resize_on_border = true,
        allow_tearing = false,
        layout = "dwindle",
    },

    decoration = {
        rounding       = 14,
        rounding_power = 2,

        active_opacity   = 0.75,
        inactive_opacity = 0.62,

        shadow = {
            enabled      = true,
            range        = 24,
            render_power = 3,
            color        = 0x66000000,
        },

        blur = {
            enabled   = true,
            size      = 10,
            passes    = 3,
            vibrancy  = 0.25,
            noise     = 0.02,
            new_optimizations = true,
        },
    },

    animations = { enabled = true },
})

hl.curve("easeOutQuint",   { type = "bezier", points = { {0.23, 1},    {0.32, 1}    } })
hl.curve("easeInOutCubic", { type = "bezier", points = { {0.65, 0.05}, {0.36, 1}    } })
hl.curve("linear",         { type = "bezier", points = { {0, 0},       {1, 1}       } })
hl.curve("almostLinear",   { type = "bezier", points = { {0.5, 0.5},   {0.75, 1}    } })
hl.curve("quick",          { type = "bezier", points = { {0.15, 0},    {0.1, 1}     } })
hl.curve("easy",           { type = "spring", mass = 1, stiffness = 238.1191, damping = 24.21279333 })

hl.animation({ leaf = "global",        enabled = true,  speed = 10,   bezier = "default" })
hl.animation({ leaf = "border",        enabled = true,  speed = 5.39, bezier = "easeOutQuint" })
hl.animation({ leaf = "windows",       enabled = true,  speed = 4.79, spring = "easy" })
hl.animation({ leaf = "windowsIn",     enabled = true,  speed = 4.1,  spring = "easy",         style = "popin 87%" })
hl.animation({ leaf = "windowsOut",    enabled = true,  speed = 1.49, bezier = "linear",       style = "popin 87%" })
hl.animation({ leaf = "fadeIn",        enabled = true,  speed = 1.73, bezier = "almostLinear" })
hl.animation({ leaf = "fadeOut",       enabled = true,  speed = 1.46, bezier = "almostLinear" })
hl.animation({ leaf = "fade",          enabled = true,  speed = 3.03, bezier = "quick" })
hl.animation({ leaf = "layers",        enabled = true,  speed = 3.81, bezier = "easeOutQuint" })
hl.animation({ leaf = "layersIn",      enabled = true,  speed = 4,    bezier = "easeOutQuint", style = "fade" })
hl.animation({ leaf = "layersOut",     enabled = true,  speed = 1.5,  bezier = "linear",       style = "fade" })
hl.animation({ leaf = "fadeLayersIn",  enabled = true,  speed = 1.79, bezier = "almostLinear" })
hl.animation({ leaf = "fadeLayersOut", enabled = true,  speed = 1.39, bezier = "almostLinear" })
hl.animation({ leaf = "workspaces",    enabled = true,  speed = 1.94, bezier = "almostLinear", style = "fade" })
hl.animation({ leaf = "workspacesIn",  enabled = true,  speed = 1.21, bezier = "almostLinear", style = "fade" })
hl.animation({ leaf = "workspacesOut", enabled = true,  speed = 1.94, bezier = "almostLinear", style = "fade" })
hl.animation({ leaf = "zoomFactor",    enabled = true,  speed = 7,    bezier = "quick" })

hl.config({ dwindle = { preserve_split = true } })
hl.config({ master  = { new_status = "master" } })

----------------
----  MISC  ----
----------------
hl.config({
    misc = {
        force_default_wallpaper = 0,
        disable_hyprland_logo   = true,
    },
})

---------------
---- INPUT ----
---------------
hl.config({
    input = {
        kb_layout  = "latam",   -- teclado con Ñ. Si las teclas salen mal, prueba "es"
        follow_mouse = 1,
        sensitivity = 0,
        touchpad = { natural_scroll = true },
    },
})


---------------------
---- WINDOWS AND LAYERS --------
--------------------------------
hl.window_rule({
    name  = "suppress-maximize-events",
    match = { class = ".*" },
    suppress_event = "maximize",
})

hl.window_rule({
    name  = "fix-xwayland-drags",
    match = { class = "^$", title = "^$", xwayland = true, float = true, fullscreen = false, pin = false },
    no_focus = true,
})

-- Blur detrás de la barra, el lanzador y las notificaciones
hl.layer_rule({ name = "blur-waybar", match = { namespace = "waybar" },        blur = true, ignore_alpha = 0.1 })
hl.layer_rule({ name = "blur-wofi",   match = { namespace = "wofi" },          blur = true, ignore_alpha = 0.1 })
hl.layer_rule({ name = "blur-notif",  match = { namespace = "notifications" }, blur = true, ignore_alpha = 0.1 })

-- Atajos
dofile(os.getenv("HOME") .. "/.config/hypr/binds.lua")

-- Modo tapa cerrada (clamshell)
local lid = "~/.config/hypr/scripts/lid.sh"
hl.bind("switch:on:Lid Switch",  hl.dsp.exec_cmd(lid), { locked = true })
hl.bind("switch:off:Lid Switch", hl.dsp.exec_cmd(lid), { locked = true })
hl.on("monitor.added",   function () hl.exec_cmd(lid) end)
hl.on("monitor.removed", function () hl.exec_cmd(lid) end)

-- Reglas de ventanas
dofile(os.getenv("HOME") .. "/.config/hypr/rules.lua")

-- Animaciones
dofile(os.getenv("HOME") .. "/.config/hypr/anim.lua")

-- Centro de control y notificaciones: blur + animaciones
hl.layer_rule({ name = "blur-swaync-cc",    match = { namespace = "swaync-control-center" },      blur = true, ignore_alpha = 0.1, animation = "slide right" })
hl.layer_rule({ name = "blur-swaync-notif", match = { namespace = "swaync-notification-window" }, blur = true, ignore_alpha = 0.1, animation = "slide right" })



-- Ocultar aviso de hyprland-guiutils (no está empaquetado para Fedora)
hl.config({ misc = { disable_hyprland_guiutils_check = true } })

-- Usar temas de cursor clásicos (XCursor) para el puntero personalizado
hl.config({ cursor = { enable_hyprcursor = false } })

-- Pantalla completa con el mismo cristal que la ventana activa
hl.config({ decoration = { fullscreen_opacity = 0.75 } })

-- Pantalla completa con el mismo cristal que la ventana activa
hl.config({ decoration = { fullscreen_opacity = 0.75 } })

-- Pantallas: portátil a la izquierda, HDMI a la derecha (sin recalcular al conectar)
hl.monitor({ output = "eDP-1",    mode = "preferred", position = "0x0",        scale = 1.0 })
hl.monitor({ output = "HDMI-A-1", mode = "preferred", position = "auto-right", scale = 1 })

-- Color neutro detrás de todo (se ve en las transiciones en lugar de negro)
hl.config({ misc = { background_color = 0xff000000 } })
hl.layer_rule({ name = "blur-waybar-menu", match = { namespace = "waybar" }, blur = true, blur_popups = true, ignore_alpha = 0.1 })
hl.layer_rule({ name = "blur-menu-apagar", match = { namespace = "menu-apagar" }, blur = true, ignore_alpha = 0.3 })
hl.config({ xwayland = { force_zero_scaling = true } })
hl.layer_rule({ name = "blur-menu-wifi", match = { namespace = "menu-wifi" }, blur = true, ignore_alpha = 0.3 })
hl.layer_rule({ name = "blur-menu-bluetooth", match = { namespace = "menu-bluetooth" }, blur = true, ignore_alpha = 0.3 })
hl.layer_rule({ name = "blur-menu-audio", match = { namespace = "menu-audio" }, blur = true, ignore_alpha = 0.3 })
hl.layer_rule({ name = "blur-menu-bateria", match = { namespace = "menu-bateria" }, blur = true, ignore_alpha = 0.3 })
hl.layer_rule({ name = "blur-osd", match = { namespace = "osd" }, blur = true, ignore_alpha = 0.3 })
hl.layer_rule({ name = "blur-subtitulos", match = { namespace = "subtitulos" }, blur = true, ignore_alpha = 0.3 })

-- Isla del asistente: difumina solo la isla, no el espacio transparente que la rodea
hl.layer_rule({ name = "isla-suave", match = { namespace = "^(osd|subtitulos)$" }, blur = true, ignore_alpha = 0.5 })

-- Pantallas extra por la red (comando: pantalla-extra)
hl.monitor({ output = "EXTRA", mode = "1920x1080@60", position = "auto-right", scale = 1 })
hl.monitor({ output = "IPAD",  mode = "1600x1200@60", position = "auto-right", scale = 1.25 })

-- Colores vivos y negros profundos (comando: colores on / colores off)
if io.open(os.getenv("HOME") .. "/.config/hypr/colores-vivos") then
  hl.config({ decoration = { screen_shader = os.getenv("HOME") .. "/.config/hypr/shaders/vivo.frag" } })
end
-- VSCodium, Discord y demás apps Electron nítidas (nativas, no en modo compatibilidad)
hl.env("ELECTRON_OZONE_PLATFORM_HINT", "auto")
