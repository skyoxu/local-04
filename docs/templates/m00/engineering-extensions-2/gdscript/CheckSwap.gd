extends SceneTree

const Counter = preload("res://scripts/SwapCounter.gd")
var main: Node
var sample := Counter.new()
var events: Array[int] = []
var original: Array[int] = []

func _initialize() -> void:
	run.call_deferred()

func record(value: int) -> void:
	events.append(value)

func old(value: int) -> void:
	original.append(value)

func key(code: Key, pressed: bool, echo := false) -> void:
	var e := InputEventKey.new()
	e.keycode = code
	e.physical_keycode = code
	e.pressed = pressed
	e.echo = echo
	root.push_input(e, true)

func inputs() -> void:
	key(KEY_SPACE, true)
	key(KEY_SPACE, false)
	for pressed in [true, false]:
		var click := InputEventMouseButton.new()
		click.button_index = MOUSE_BUTTON_LEFT
		click.position = Vector2(100, 60)
		click.pressed = pressed
		root.push_input(click, true)
	key(KEY_K, true)
	key(KEY_K, true, true)
	key(KEY_K, false)

func run() -> void:
	main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	var mount := main.get_node("GameMount")
	main.connect(&"confirmed", old)
	var enabled := main.is_processing_unhandled_input()
	main.set_process_unhandled_input(false)
	sample.receiver = record
	var passed := enabled
	for index in range(4):
		var active := index % 2 == 0
		if active:
			mount.add_child(sample)
		else:
			mount.remove_child(sample)
		inputs()
		var expected: int = [1, 1, 2, 2][index]
		var bound := sample.awarded.is_connected(record)
		print("[swap] step=%d total=%d calls=%d bound=%s old=%d old_events=%d" % [index + 1, sample.total, events.size(), bound, main.get("confirmation_count"), original.size()])
		passed = passed and sample.is_inside_tree() == active and bound == active
		passed = passed and sample.total == expected and events == range(1, expected + 1)
		passed = passed and main.get("confirmation_count") == 0 and original.is_empty()
		passed = passed and main.get_node("Status").text == "Ready. Press Space or click."
	sample.free()
	main.set_process_unhandled_input(enabled)
	key(KEY_SPACE, true)
	key(KEY_SPACE, false)
	passed = passed and original == [1] and main.get("confirmation_count") == 1
	main.disconnect(&"confirmed", old)
	print("[swap] passed restored=1" if passed else "[swap] failed")
	quit(0 if passed else 1)
