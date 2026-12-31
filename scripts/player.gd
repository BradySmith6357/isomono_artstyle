class_name Player
extends CharacterBody3D
## Walks the worker about. The body is a skinned mesh on a Skeleton3D, and every
## move is a clip from the CC0 motion library (assets/motion).

const MOTION := preload("res://assets/motion/UAL1_Standard.glb")

@export var walk_speed := 1.45
@export var run_speed := 4.0
## Clip speed at which the feet stay planted, for each pace.
@export var walk_clip_speed := 1.48
@export var run_clip_speed := 0.75
@export var turn_speed := 12.0
## Poses per second. Low suits pixel lines, which flicker if they move every
## frame. 0 is smooth.
@export var poses_per_second := 12.0

var animation: AnimationPlayer
var _busy := 0.0
var _owed := 0.0

@onready var body: Node3D = $Body


func _ready() -> void:
	var source := MOTION.instantiate()
	var library: AnimationLibrary = (source.find_child("AnimationPlayer") as AnimationPlayer).get_animation_library("")
	source.free()
	animation = AnimationPlayer.new()
	body.add_child(animation)
	animation.root_node = NodePath("..")
	animation.add_animation_library("", library)
	animation.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	animation.play(_clip("Idle"))


## The library's own name for a clip, with or without its "_Loop" ending.
func _clip(wanted: String) -> StringName:
	return StringName(wanted + "_Loop") if animation.has_animation(wanted + "_Loop") else StringName(wanted)


func use(at: Vector3) -> void:
	if _busy > 0.0:
		return
	var toward := at - global_position
	body.rotation.y = atan2(toward.x, toward.z)
	animation.play(_clip("Interact"), 0.12, 1.4)
	_busy = animation.current_animation_length / 1.4


func _physics_process(delta: float) -> void:
	_busy = maxf(_busy - delta, 0.0)
	var held := Input.get_vector("left", "right", "up", "down") if _busy == 0.0 else Vector2.ZERO
	# The view is turned 45 degrees, so screen directions are too.
	var way := Vector3(held.x, 0, held.y).rotated(Vector3.UP, deg_to_rad(45.0))
	var speed := run_speed if Input.is_action_pressed("run") else walk_speed
	velocity = velocity.move_toward(way * speed, 20.0 * delta)
	velocity.y = 0.0
	move_and_slide()
	if _busy == 0.0:
		var pace := Vector2(get_real_velocity().x, get_real_velocity().z).length()
		if pace > (walk_speed + run_speed) * 0.5:
			animation.play(_clip("Jog_Fwd"), 0.18, run_clip_speed)
		elif pace > 0.15:
			animation.play(_clip("Walk"), 0.18, walk_clip_speed)
		else:
			animation.play(_clip("Idle"), 0.2)
	if way.length() > 0.1:
		body.rotation.y = lerp_angle(body.rotation.y, atan2(way.x, way.z), 1.0 - exp(-turn_speed * delta))


func _process(delta: float) -> void:
	_owed += delta
	if poses_per_second <= 0.0 or _owed >= 1.0 / poses_per_second:
		animation.advance(_owed)
		_owed = 0.0
