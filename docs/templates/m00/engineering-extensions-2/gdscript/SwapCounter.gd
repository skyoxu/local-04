extends Node
# M00 disposable example. State belongs to this instance across detach/attach.
signal awarded(value: int)
var total := 0
var receiver: Callable

func _enter_tree() -> void:
	awarded.connect(receiver)

func _exit_tree() -> void:
	awarded.disconnect(receiver)

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.physical_keycode == KEY_K and event.pressed and not event.echo:
		total += 1
		awarded.emit(total)
		get_viewport().set_input_as_handled()
