class_name Main
extends Control
## The demo: one room, one worker, three lights, and ways to change the style.

## Colors as [back, front, is it ink on paper].
const PALETTES := [
	["Night", Color("1b141f"), Color("f4f3ee"), false],
	["Black", Color("000000"), Color("ffffff"), false],
	["Paper", Color("f2f1ec"), Color("24244a"), true],
	["Blueprint", Color("14306b"), Color("dfeaff"), false],
	["Amber", Color("170d02"), Color("ffb84d"), false],
]
## Screen height the pixel version aims for. It is always scaled up by a whole number.
const PIXEL_HEIGHT := 360.0
## The window's opening and the beam's length, in metres. Matches build_room.py.
const WINDOW := Rect2(-0.35, 0.95, 1.80, 1.50)
const REACH := 1.7

@export_range(0, 4) var palette := 0
@export var pixels := true

var on := {"moon": true, "lamp": true, "stove": true}
var _clock := 0.0
var _flicker := 1.0

@onready var frame: SubViewportContainer = $Frame
@onready var view: SubViewport = $Frame/View
@onready var world: Node3D = $Frame/View/World
@onready var player: Player = $Frame/View/World/Player
@onready var moon: DirectionalLight3D = $Frame/View/World/Moon
@onready var lamp: SpotLight3D = $Frame/View/World/Lamp
@onready var stove: OmniLight3D = $Frame/View/World/Stove
@onready var smoke: Smoke = $Frame/View/World/Smoke
@onready var ink: ShaderMaterial = ($Frame/View/World/Ink as MeshInstance3D).material_override
@onready var help: Label = $Help
@onready var _energy := {"moon": moon.light_energy, "lamp": lamp.light_energy, "stove": stove.light_energy}


func _ready() -> void:
	var surface := ShaderMaterial.new()
	surface.shader = preload("res://assets/shaders/surface.gdshader")
	for mesh: MeshInstance3D in world.find_children("*", "MeshInstance3D", true, false):
		if mesh.name != "Ink":
			mesh.material_override = surface
	var roof: MeshInstance3D = world.find_child("ShadowRoof", true, false)
	roof.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	var puff: MeshInstance3D = world.find_child("Puff", true, false)
	smoke.set_puff(puff.mesh, surface)
	puff.visible = false
	_aim_beam()
	get_window().size_changed.connect(restyle)
	restyle()


## Fits the visible moonbeam to the window and the moon's direction.
func _aim_beam() -> void:
	var along := -moon.global_basis.z
	var corner := Vector3(-3.5, WINDOW.position.y, WINDOW.position.x)
	var box := Transform3D(Basis(Vector3(0, 0, WINDOW.size.x), Vector3(0, WINDOW.size.y, 0), along * (REACH / along.x) * 2.0), corner)
	ink.set_shader_parameter("beam", Projection(box.affine_inverse()))


func restyle() -> void:
	var shrink := maxi(1, roundi(get_window().size.y / PIXEL_HEIGHT)) if pixels else 1
	frame.stretch_shrink = shrink
	view.scaling_3d_scale = 1.0 if pixels else 2.0       # smooth lines are drawn at double size
	var fine := 1.0 if pixels else maxf(get_window().size.y / 360.0, 1.0)
	ink.set_shader_parameter("thickness", 1.0 if pixels else roundf(fine * 1.25))
	ink.set_shader_parameter("hatch_gap", fine * 6.0)
	ink.set_shader_parameter("hatching", not pixels)
	player.poses_per_second = 12.0 if pixels else 0.0
	var look: Array = PALETTES[palette]
	ink.set_shader_parameter("back", look[1])
	ink.set_shader_parameter("front", look[2])
	ink.set_shader_parameter("paper", look[3])
	help.add_theme_color_override("font_color", look[2])


func toggle(light: String) -> void:
	on[light] = not on[light]


## Uses whichever light the worker is standing near.
func use_nearest() -> void:
	var spots := {"lamp": Vector3(-0.7, 0, -2.9), "stove": Vector3(-2.75, 0, -2.75), "moon": Vector3(-3.5, 0, 0.55)}
	for light: String in spots:
		if player.global_position.distance_to(spots[light]) < 1.45:
			player.use(spots[light])
			await get_tree().create_timer(0.4).timeout
			toggle(light)
			return


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("use"):
		use_nearest()
	elif event.is_action_pressed("palette"):
		palette = (palette + 1) % PALETTES.size()
		restyle()
	elif event.is_action_pressed("style"):
		pixels = not pixels
		restyle()
	elif event.is_action_pressed("help"):
		help.visible = not help.visible
	else:
		for light: String in on:
			if event.is_action_pressed(light):
				toggle(light)


func _process(delta: float) -> void:
	_clock += delta
	if _clock > 0.11:
		_clock = 0.0
		_flicker = randf_range(0.82, 1.12)
	moon.light_energy = move_toward(moon.light_energy, _energy.moon if on.moon else 0.0, delta * 3.0)
	lamp.light_energy = _energy.lamp if on.lamp else 0.0
	stove.light_energy = _energy.stove * _flicker if on.stove else 0.0
	smoke.burning = on.stove
	ink.set_shader_parameter("beam_power", 0.3 * moon.light_energy / _energy.moon)
