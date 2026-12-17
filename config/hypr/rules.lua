-------------------------------------------------
-- VENTANAS FLOTANTES Y CENTRADAS (estilo macOS)
-------------------------------------------------
local floats = {
  { class = "^(org.pulseaudio.pavucontrol|pavucontrol)$",       size = { 900, 600 } },
  { class = "^(blueman-manager|.blueman-manager-wrapped)$",      size = { 720, 520 } },
  { class = "^(nm-connection-editor)$",                          size = { 800, 560 } },
  { class = "^(floating-term)$",                                 size = { 900, 600 } },
  { class = "^(waypaper)$",                                      size = { 1100, 700 } },
  { class = "^(org.gnome.Calculator)$" },
  { class = "^(org.gnome.Loupe)$",                               size = { 1100, 750 } },
  { class = "^(org.gnome.Settings)$",                            size = { 1000, 700 } },
  { class = "^(xdg-desktop-portal-gtk)$",                        size = { 1000, 650 } },
  { title = "^(Open File|Save File|Save As|Abrir archivo|Guardar archivo|Select.*|Choose.*|Elegir.*)$", size = { 1000, 650 } },
  { class = "^(polkit-mate-authentication-agent-1)$" },
}
for i, f in ipairs(floats) do
  hl.window_rule({
    name  = "float-" .. i,
    match = { class = f.class, title = f.title },
    float = true,
    center = true,
    size  = f.size,
  })
end

-- Picture-in-Picture de Firefox: pequeña, fija en la esquina y visible en todos lados
hl.window_rule({
  name  = "pip",
  match = { title = "^(Picture-in-Picture|Imagen en imagen)$" },
  float = true,
  pin   = true,
  size  = { 480, 270 },
  move  = "monitor_w-494 monitor_h-284",
})

-------------------------------------------------
-- APPS FIJAS POR ESPACIO DE TRABAJO
-- 1 Navegador · 2 Terminal y código · 3 Archivos · 4 Música y chat
-------------------------------------------------

-- Editor de código siempre sólido para leer bien
-- hl.window_rule({ name = "codium-opaque", match = { class = "^(codium|VSCodium)$" }, opaque = true })

-- Apps de diseño y video siempre sólidas (sin transparencia)
hl.window_rule({ name = "diseno-opaco", match = { class = "^(resolve|DaVinci Resolve|[Gg]imp.*|org.gimp.GIMP|org.inkscape.Inkscape|inkscape|krita|org.kde.krita|org.kde.kdenlive|kdenlive|com.obsproject.Studio|obs|blender|Blender|figma-linux|darktable|Darktable)$" }, opaque = true })
