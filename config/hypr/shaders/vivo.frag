#version 300 es
// Colores vivos y negros profundos. Ajusta los dos números y guarda: se aplica con "colores on".
precision highp float;
in vec2 v_texcoord;
uniform sampler2D tex;
out vec4 fragColor;

const float VIBRANCE  = 0.80;   // viveza de color (0 = original, 0.6 = muy intenso)
const float CONTRASTE = 0.18;   // negros más profundos (0 = original, 0.3 = muy contrastado)

void main() {
    vec4 c = texture(tex, v_texcoord);
    vec3 col = c.rgb;
    // Vibrance: sube más los colores apagados que los ya saturados (piel y rojos no se exageran)
    float sat  = max(col.r, max(col.g, col.b)) - min(col.r, min(col.g, col.b));
    float luma = dot(col, vec3(0.2126, 0.7152, 0.0722));
    col = mix(vec3(luma), col, 1.0 + VIBRANCE * (1.0 - sat));
    col = clamp(col, 0.0, 1.0);
    // Curva S suave: oscuros más profundos, blancos intactos
    col = mix(col, col * col * (3.0 - 2.0 * col), CONTRASTE);
    col = max(col - 0.035, 0.0) / 0.965;
    fragColor = vec4(col, c.a);
}
