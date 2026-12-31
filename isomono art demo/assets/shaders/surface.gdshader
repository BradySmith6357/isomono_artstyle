// Not a visible look: it writes data for ink.gdshader to draw with.
//   red    how much light falls here
//   green  0 bare lines, 0.25 lines that never fade, 0.5 to 1 solid fill and its shading
// The part number goes in roughness, which ink.gdshader can read back.
shader_type spatial;
render_mode ambient_light_disabled, specular_disabled;

// Where solid shapes are shaded from, as seen on screen.
const vec3 KEY = vec3(-0.42, 0.68, 0.60);

void fragment() {
	float solid = 0.5 + 0.5 * clamp(dot(NORMAL, KEY) * 0.75 + 0.45, 0.0, 1.0);
	ALBEDO = vec3(1.0, 0.0, 0.0);
	EMISSION = vec3(COLOR.b, COLOR.r > 0.75 ? solid : COLOR.r * 0.5, 0.0);
	ROUGHNESS = 0.02 + COLOR.g * 0.47;
	SPECULAR = 0.0;
}

void light() {
	DIFFUSE_LIGHT += max(dot(NORMAL, LIGHT), 0.0) * ATTENUATION * LIGHT_COLOR / PI;
}
