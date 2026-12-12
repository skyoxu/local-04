extends Node

signal confirmed(total: int)

var confirmation_count: int = 0

func _ready() -> void:
	print("[bootstrap] ready")

func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"project_confirm"):
		confirmation_count += 1
		$Status.text = "Confirmations: %d" % confirmation_count
		print("[input] project_confirm total=%d" % confirmation_count)
		confirmed.emit(confirmation_count)
		get_viewport().set_input_as_handled()
