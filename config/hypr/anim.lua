-- ANIMACIONES FLUIDAS (estilo macOS)
-- Curvas: salida exponencial suave como Apple
hl.curve("expo",   { type = "bezier", points = { {0.16, 1}, {0.3, 1} } })
hl.curve("expoIn", { type = "bezier", points = { {0.7, 0},  {0.84, 0} } })
hl.curve("ease",   { type = "bezier", points = { {0.25, 0.1}, {0.25, 1} } })
-- Resortes: "fluid" se asienta con un toque de rebote, "gentle" sin rebote
hl.curve("fluid",  { type = "spring", mass = 1, stiffness = 140, damping = 20 })
hl.curve("gentle", { type = "spring", mass = 1, stiffness = 120, damping = 22 })

-- Ventanas
hl.animation({ leaf = "windowsIn",   enabled = true, speed = 5,   spring = "fluid",  style = "popin 90%" })
hl.animation({ leaf = "windowsOut",  enabled = true, speed = 3,   bezier = "expo",   style = "popin 90%" })
hl.animation({ leaf = "windowsMove", enabled = true, speed = 5,   spring = "gentle" })

-- Opacidad, atenuado y bordes
hl.animation({ leaf = "fade",        enabled = true, speed = 5,   bezier = "expo" })
hl.animation({ leaf = "fadeIn",      enabled = true, speed = 3,   bezier = "expo" })
hl.animation({ leaf = "fadeOut",     enabled = true, speed = 3,   bezier = "expo" })
hl.animation({ leaf = "fadeDim",     enabled = true, speed = 6,   bezier = "ease" })
hl.animation({ leaf = "border",      enabled = true, speed = 6,   bezier = "expo" })

-- Escritorios
hl.animation({ leaf = "workspaces",       enabled = true, speed = 5, bezier = "expo", style = "slidefade 10%" })
hl.animation({ leaf = "specialWorkspace", enabled = true, speed = 5, bezier = "expo", style = "slidevert" })

-- Barra, buscador y notificaciones
hl.animation({ leaf = "layersIn",      enabled = true, speed = 3,   bezier = "expo", style = "fade" })
hl.animation({ leaf = "layersOut",     enabled = true, speed = 2.5, bezier = "expo", style = "fade" })
hl.animation({ leaf = "fadeLayersIn",  enabled = true, speed = 3,   bezier = "expo" })
hl.animation({ leaf = "fadeLayersOut", enabled = true, speed = 2.5, bezier = "expo" })
hl.animation({ leaf = "zoomFactor",    enabled = true, speed = 6,   bezier = "expo" })

hl.layer_rule({ name = "anim-wofi",  match = { namespace = "wofi" },          animation = "popin 94%" })
hl.layer_rule({ name = "anim-notif", match = { namespace = "notifications" }, animation = "slide right" })
hl.layer_rule({ name = "anim-slurp", match = { namespace = "selection" },     no_anim = true })
