-------------------------------------------------
-- ANIMACIONES ESTILO MACOS
-------------------------------------------------
-- Curvas
hl.curve("mac",     { type = "bezier", points = { {0.25, 0.1},  {0.25, 1} } })
hl.curve("macOut",  { type = "bezier", points = { {0.4, 0},     {1, 1}    } })
hl.curve("smooth",  { type = "bezier", points = { {0.32, 0.72}, {0, 1}    } })
hl.curve("soft",    { type = "spring", mass = 1, stiffness = 180, damping = 22 })

-- Ventanas: aparecen con un zoom suave y desaparecen rápido
hl.animation({ leaf = "windowsIn",   enabled = true, speed = 4.5, spring = "soft",   style = "popin 92%" })
hl.animation({ leaf = "windowsOut",  enabled = true, speed = 2.5, bezier = "macOut", style = "popin 92%" })
hl.animation({ leaf = "windowsMove", enabled = true, speed = 4.5, spring = "soft" })

-- Opacidad y bordes: transiciones suaves al cambiar de ventana
hl.animation({ leaf = "fade",        enabled = true, speed = 4,   bezier = "smooth" })
hl.animation({ leaf = "fadeIn",      enabled = true, speed = 2.5, bezier = "mac" })
hl.animation({ leaf = "fadeOut",     enabled = true, speed = 2,   bezier = "macOut" })
hl.animation({ leaf = "fadeDim",     enabled = true, speed = 4,   bezier = "smooth" })
hl.animation({ leaf = "border",      enabled = true, speed = 4,   bezier = "smooth" })

-- Espacios de trabajo: deslizamiento con un leve fundido (como las pantallas de macOS)
hl.animation({ leaf = "workspaces",       enabled = true, speed = 4,   bezier = "smooth", style = "slidefade 12%" })
hl.animation({ leaf = "specialWorkspace", enabled = true, speed = 4,   bezier = "smooth", style = "slidevert" })

-- Capas (barra, buscador, notificaciones)
hl.animation({ leaf = "layersIn",    enabled = true, speed = 3,   bezier = "mac",    style = "fade" })
hl.animation({ leaf = "layersOut",   enabled = true, speed = 2,   bezier = "macOut", style = "fade" })

-- Buscador: aparece con un pequeño zoom, como Spotlight
hl.layer_rule({ name = "anim-wofi",  match = { namespace = "wofi" },          animation = "popin 94%" })
-- Notificaciones: entran deslizándose desde la derecha
hl.layer_rule({ name = "anim-notif", match = { namespace = "notifications" }, animation = "slide right" })
-- Selector de zona de capturas: sin animación (para que sea instantáneo)
hl.layer_rule({ name = "anim-slurp", match = { namespace = "selection" },     no_anim = true })
