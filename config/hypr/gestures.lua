-------------------------------------------------
-- GESTOS DEL TOUCHPAD (estilo macOS)
-------------------------------------------------
-- 3 dedos ← →  : cambiar a la app anterior / siguiente
hl.gesture({ fingers = 3, direction = "left",  action = function() hl.dispatch(hl.dsp.window.cycle_next({})) end })
hl.gesture({ fingers = 3, direction = "right", action = function() hl.dispatch(hl.dsp.window.cycle_next({ next = false })) end })

-- 4 dedos ← →  : cambiar de escritorio (sigue al dedo, como macOS)
hl.gesture({ fingers = 4, direction = "horizontal", action = "workspace" })

-- 3 dedos ↑    : pantalla completa
hl.gesture({ fingers = 3, direction = "up", action = "fullscreen" })

-- 3 dedos ↓    : minimizar la ventana (la guarda en "Minimizadas")
hl.gesture({ fingers = 3, direction = "down", action = function()
  hl.dispatch(hl.dsp.window.move({ workspace = "special:minimized", follow = false }))
end })

-- 4 dedos ↓    : mostrar / ocultar las ventanas minimizadas
hl.gesture({ fingers = 4, direction = "down", action = "special", workspace_name = "minimized" })

-- 4 dedos ↑    : buscador de apps
hl.gesture({ fingers = 4, direction = "up", action = function()
  hl.exec_cmd("pkill -x wofi || wofi --show drun")
end })

-- Atajos de teclado equivalentes
hl.bind("SUPER + H",         hl.dsp.window.move({ workspace = "special:minimized", follow = false }))
hl.bind("SUPER + SHIFT + H", hl.dsp.workspace.toggle_special("minimized"))
