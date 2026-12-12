extends SceneTree

var seen: Array[int] = []

func _initialize() -> void:
	run.call_deferred()

func observe(total: int) -> void:
	seen.append(total)

func state_matches(main: Node, status: Label, expected_total: int, expected_signals: Array) -> bool:
	return (
		main.get("confirmation_count") == expected_total
		and seen == expected_signals
		and status.text == "Confirmations: %d" % expected_total
	)

func run() -> void:
	var scene_path: String = ProjectSettings.get_setting("application/run/main_scene")
	var packed := load(scene_path) as PackedScene
	if packed == null or not InputMap.has_action(&"project_confirm"):
		fail("Main scene or project_confirm missing")
		return
	var main := packed.instantiate()
	root.add_child(main)
	var status := main.get_node_or_null("Status") as Label
	if status == null or not main.has_node("GameMount") or not main.has_signal(&"confirmed"):
		fail("Missing template nodes or confirmed signal")
		return
	main.connect(&"confirmed", observe)
	if main.get("confirmation_count") != 0 or not seen.is_empty() or status.text != "Ready. Press Space or click.":
		fail("Unexpected initial state")
		return

	var key := InputEventKey.new()
	key.physical_keycode = KEY_SPACE
	key.pressed = true
	root.push_input(key, true)
	if not state_matches(main, status, 1, [1]):
		fail("Space press must update count, UI and signal immediately")
		return

	key.pressed = false
	root.push_input(key, true)
	if not state_matches(main, status, 1, [1]):
		fail("Space release must preserve count, UI and signals")
		return

	var mouse := InputEventMouseButton.new()
	mouse.button_index = MOUSE_BUTTON_LEFT
	mouse.pressed = true
	root.push_input(mouse, true)
	if not state_matches(main, status, 2, [1, 2]):
		fail("Left click must update count, UI and signal once")
		return
	print("[smoke] passed")
	quit(0)

func fail(message: String) -> void:
	push_error(message)
	quit(1)

