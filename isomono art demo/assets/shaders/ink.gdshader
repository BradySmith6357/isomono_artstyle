// Draws the whole picture in two colors, over the top of the 3D scene:
// lines wherever a shape, crease or part ends, and light as dots or hatching.
shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;

uniform sampler2D screen : hint_screen_texture, filter_nearest;
uniform sampler2D depths : hint_depth_texture, filter_nearest;
uniform sampler2D normals : hint_normal_roughness_texture, filter_nearest;

uniform vec3 back : source_color = vec3(0.10, 0.07, 0.12);
uniform vec3 front : source_color = vec3(0.96, 0.96, 0.93);
// On paper the front color is ink: it draws shadow instead of light.
uniform bool paper = false;
uniform bool hatching = false;
// Line thickness, in pixels.
uniform float thickness = 1.0;
// Pixels between hatching lines.
uniform float hatch_gap = 9.0;
// How brightly light shows as dots.
uniform float light_gain = 0.8;
uniform float paper_shadow = 0.24;
// The moonbeam: turns a world position into (across, up, along) the beam, 0 to 1.
uniform mat4 beam;
uniform float beam_power = 0.0;

void vertex() {
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
}

float depth_at(vec2 uv, mat4 inverse) {
	vec4 p = inverse * vec4(uv * 2.0 - 1.0, texture(depths, uv).r, 1.0);
	return -p.z / p.w;
}

// Even 4x4 dots.
float dots(ivec2 p) {
	const int order[16] = {0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5};
	return (float(order[(p.y & 3) * 4 + (p.x & 3)]) + 0.5) / 16.0;
}

float hatch(vec2 p) {
	return abs(fract((p.x + p.y) * 0.7071 / hatch_gap) * 2.0 - 1.0);
}

// How far this line of sight runs through the moonbeam before it hits something.
float through_beam(vec3 from, vec3 to) {
	vec3 a = (beam * vec4(from, 1.0)).xyz;
	vec3 d = (beam * vec4(to, 1.0)).xyz - a;
	vec3 t0 = (vec3(0.0) - a) / d;
	vec3 t1 = (vec3(1.0) - a) / d;
	vec3 near = min(t0, t1);
	vec3 far = max(t0, t1);
	float enter = max(max(near.x, near.y), max(near.z, 0.0));
	float leave = min(min(far.x, far.y), min(far.z, 1.0));
	return max(leave - enter, 0.0) * distance(from, to);
}

void fragment() {
	vec2 size = vec2(textureSize(depths, 0));
	vec2 px = 1.0 / size;
	ivec2 cell = ivec2(SCREEN_UV * size);
	vec2 data = texture(screen, SCREEN_UV).rg;
	float raw = texture(depths, SCREEN_UV).r;
	bool empty = raw <= 0.000001;

	float here = depth_at(SCREEN_UV, INV_PROJECTION_MATRIX);
	vec4 surface = texture(normals, SCREEN_UV);
	vec3 n = surface.xyz * 2.0 - 1.0;
	float metres = 2.0 / (abs(PROJECTION_MATRIX[1][1]) * size.y);   // in one pixel
	bool solid = data.g > 0.4 && !empty;

	// Lines.
	bool line = false;
	bool outside = false;      // against the empty background
	if (!empty) {
		const vec2 sides[4] = {vec2(1, 0), vec2(0, 1), vec2(-1, 0), vec2(0, -1)};
		for (int i = 0; i < 4; i++) {
			vec2 uv = SCREEN_UV + sides[i] * px * thickness;
			float there = depth_at(uv, INV_PROJECTION_MATRIX);
			bool sky = texture(depths, uv).r <= 0.000001;
			// Where the flat surface here would be, if it carried on to the neighbor.
			vec2 step_view = vec2(sides[i].x, -sides[i].y) * metres * thickness;
			float expected = dot(n.xy, step_view) / max(n.z, 0.15);
			float drop = there - here - expected;
			bool other_solid = texture(screen, uv).g > 0.4 && !sky;
			if (sky || drop > 0.10) {
				// The nearer shape carries its own outline. Solid shapes need one only
				// against other solid shapes, as their fill already stands out.
				line = line || !solid || other_solid;
				outside = outside || sky;
			} else if (i < 2 && abs(drop) < 0.10) {
				vec4 next = texture(normals, uv);
				bool crease = dot(n, next.xyz * 2.0 - 1.0) < 0.80 && !(solid && other_solid);
				bool part = abs(next.a - surface.a) > 0.012;
				line = line || ((crease || part) && solid == other_solid);
			}
		}
	}

	// Light.
	float lit = empty ? 0.0 : data.r;
	vec3 to = (INV_VIEW_MATRIX * vec4((INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, 0.0, 1.0)).xy, -here, 1.0)).xyz;
	vec3 from = to + INV_VIEW_MATRIX[2].xyz * here;
	float haze = empty ? 0.0 : min(through_beam(from, to), 1.6) * beam_power;
	float cut = hatching ? hatch(vec2(cell)) * 0.96 + 0.02 : dots(cell);
	float tone;
	if (empty) {
		tone = 0.0;
	} else if (paper) {
		tone = solid ? 1.3 - (hatching ? 0.0 : 0.5) * (data.g * 2.0 - 1.0) : (data.g > 0.1 ? 0.0 : max(paper_shadow - (lit + haze) * 0.9, 0.0));
	} else {
		tone = solid ? (data.g * 2.0 - 1.0) * 1.25 + 0.25 + lit * 0.3 : min(lit * light_gain, 0.8) + haze;
	}
	bool on = tone > cut;
	if (line) {
		on = tone < 0.55;
		// Out of the light, lines break up.
		if (!paper && !outside && data.g < 0.1 && lit + haze < 0.035) {
			on = on && (cell.x / int(max(thickness, 1.0))) % 3 != 0;
		}
	}
	ALBEDO = on ? front : back;
}
