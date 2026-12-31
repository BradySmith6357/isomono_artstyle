class_name Smoke
extends Node3D
## Solid puffs climbing out of the stovepipe.

@export var puff: Mesh
@export var count := 16
@export var life := 4.2
@export var rise := 0.75
@export var burning := true

var _clock := 0.0
var _puffs: Array[MeshInstance3D] = []
var _lit: Array[bool] = []


func _ready() -> void:
	for i in count:
		var node := MeshInstance3D.new()
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(node)
		_puffs.append(node)
		_lit.append(true)


func set_puff(mesh: Mesh, material: Material) -> void:
	for node in _puffs:
		node.mesh = mesh
		node.material_override = material


func _process(delta: float) -> void:
	var before := _clock
	_clock += delta
	for i in count:
		var offset := float(i) / count
		var age := fposmod(_clock / life + offset, 1.0)
		if floorf(before / life + offset) != floorf(_clock / life + offset):
			_lit[i] = burning        # a puff is only born while the fire burns
		var sway := sin(i * 2.4 + age * 3.0)
		_puffs[i].visible = _lit[i]
		_puffs[i].position = Vector3(sway * 0.22 * age + age * age * 0.5, age * rise * life, cos(i * 1.7) * 0.22 * age - age * age * 0.5)
		_puffs[i].scale = Vector3.ONE * (0.1 + 0.42 * sqrt(age)) * (0.8 + 0.3 * absf(sin(i * 5.1))) * (1.0 - smoothstep(0.75, 1.0, age))
