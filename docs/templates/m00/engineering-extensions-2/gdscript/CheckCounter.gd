extends SceneTree

const View = preload("res://scripts/CounterView.gd")
var main: Node
var mount: Node
var view := View.new()
var seen: Array[int] = []
var idle := OS.get_cmdline_user_args().has("--idle-control")

func _initialize() -> void:
	run.call_deferred()

func observe(total: int) -> void:
	seen.append(total)

func check(step: String, count: int, calls: int, displayed: int, enters: int, exits: int) -> bool:
	if idle:
		count = 0
		calls = 0
		displayed = 0
	var signals := range(1, count + 1)
	var expected := "Ready. Press Space or click." if count == 0 else "Confirmations: %d" % count
	var label: Label = main.get_node("Status")
	var ok: bool = (
		main.get("confirmation_count") == count and seen == signals and label.text == expected
		and view.deliveries == calls and view.text == str(displayed) and view.synchronized
		and view.entries == enters and view.exits == exits
		and main.is_connected(&"confirmed", view._on_confirmed) == (enters > exits)
	)
	print("[extension] %s total=%s signals=%s view=%s deliveries=%d entries=%d exits=%d" % [step, main.get("confirmation_count"), seen, view.text, view.deliveries, view.entries, view.exits])
	if not ok:
		print("[extension] failed step=" + step)
		if not view.is_inside_tree():
			view.free()
		quit(1)
	return ok

func send(pressed: bool, echo := false) -> void:
	if idle:
		return
	var event := InputEventKey.new()
	event.physical_keycode = KEY_SPACE
	event.keycode = KEY_SPACE
	event.pressed = pressed
	event.echo = echo
	root.push_input(event, true)

func run() -> void:
	main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	mount = main.get_node("GameMount")
	view.source = main
	view.mouse_filter = Control.MOUSE_FILTER_IGNORE
	main.connect(&"confirmed", observe)
	mount.add_child(view)
	for frame in range(1, 21):
		await process_frame
		match frame:
			2:
				if not check("initial", 0, 0, 0, 1, 0): return
				send(true)
			4:
				if not check("press", 1, 1, 1, 1, 0): return
				send(true, true)
			6:
				if not check("echo", 1, 1, 1, 1, 0): return
				send(false)
			8:
				if not check("release", 1, 1, 1, 1, 0): return
				if not idle:
					var click := InputEventMouseButton.new()
					click.button_index = MOUSE_BUTTON_LEFT
					click.pressed = true
					click.position = Vector2(100, 60)
					root.push_input(click, true)
			10:
				if not check("click", 2, 2, 2, 1, 0): return
				mount.remove_child(view)
			12:
				if not check("exit", 2, 2, 2, 1, 1): return
				send(true)
			14:
				if not check("detached", 3, 2, 2, 1, 1): return
				mount.add_child(view)
				send(false)
			16:
				if not check("reenter", 3, 2, 3, 2, 1): return
				send(true)
			18:
				if not check("once", 4, 3, 4, 2, 1): return
				mount.remove_child(view)
			20:
				if not check("final", 4, 3, 4, 2, 2): return
	view.free()
	main.disconnect(&"confirmed", observe)
	print("[extension] passed frames=20 mode=" + ("idle" if idle else "input"))
	quit(0)
