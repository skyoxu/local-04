extends Control

signal score_changed(value: int)
signal pickup(event_id: String)

const SCORE_SCENE := preload("res://modules/score_display/score_display.tscn")
const ScoreDisplay := preload("res://modules/score_display/score_display.gd")

@onready var clock := get_node_or_null("Clock") as Timer
var readout: ScoreDisplay
var score := 0
var running := false
var collected := {}


func _ready() -> void:
	readout = SCORE_SCENE.instantiate() as ScoreDisplay
	readout.prefix = "SCORE  "
	$Center.add_child(readout)
	score_changed.connect(readout.show_value)
	readout.show_value(score)
	start_round()


func start_round() -> void:
	if running:
		return
	running = true
	if clock:
		clock.timeout.connect(_on_event)
		clock.start()
	else:
		pickup.connect(_on_pickup)


func stop_round() -> void:
	if not running:
		return
	running = false
	if clock:
		clock.stop()
		clock.timeout.disconnect(_on_event)
	else:
		pickup.disconnect(_on_pickup)


func reset_round() -> void:
	stop_round()
	collected.clear()
	score = 0
	score_changed.emit(score)


func _on_pickup(event_id: String) -> void:
	if event_id.strip_edges().is_empty() or collected.has(event_id):
		return
	collected[event_id] = true
	_on_event()


func _on_event() -> void:
	score += 1
	score_changed.emit(score)
