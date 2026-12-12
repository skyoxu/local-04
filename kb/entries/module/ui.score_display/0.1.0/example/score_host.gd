extends Control

signal score_changed(value: int)

const SCORE_SCENE := preload("res://modules/score_display/score_display.tscn")
const ScoreDisplay := preload("res://modules/score_display/score_display.gd")

@export var prefix: String = "SCORE  "
var score: int = 0
var readout: ScoreDisplay


func _ready() -> void:
	attach_view()


func attach_view() -> void:
	if not is_instance_valid(readout):
		readout = SCORE_SCENE.instantiate() as ScoreDisplay
		$Center.add_child(readout)
	readout.prefix = prefix
	if not score_changed.is_connected(readout.show_value):
		score_changed.connect(readout.show_value)
	readout.show_value(score)


func detach_view() -> void:
	if is_instance_valid(readout):
		if score_changed.is_connected(readout.show_value):
			score_changed.disconnect(readout.show_value)
		readout.queue_free()
		readout = null


func set_score(value: int) -> void:
	score = value
	score_changed.emit(score)
