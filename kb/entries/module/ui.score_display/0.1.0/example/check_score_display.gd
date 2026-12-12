extends SceneTree

const MAIN := preload("res://scenes/main.tscn")
const HOST := preload("res://example/score_host.tscn")
const ScoreHost := preload("res://example/score_host.gd")
var failed := false


func _initialize() -> void:
	call_deferred("_run")


func _expect(ok: bool, reason: String) -> void:
	if not ok:
		failed = true
		push_error(reason)


func _capture() -> void:
	_expect(DisplayServer.get_name() != "headless", "real viewport required")
	if failed:
		return
	await process_frame
	await RenderingServer.frame_post_draw
	var frame := root.get_texture().get_image()
	_expect(frame != null and not frame.is_empty(), "empty frame")
	if not failed:
		_expect(frame.save_png("user://score-7.png") == OK, "capture failed")


func _check_input(main: Node) -> void:
	var key := InputEventKey.new()
	key.physical_keycode = KEY_SPACE
	key.pressed = true
	root.push_input(key, true)
	_expect(main.get("confirmation_count") == 1, "space press blocked")
	key.pressed = false
	root.push_input(key, true)
	_expect(main.get("confirmation_count") == 1, "release changed count")
	var mouse := InputEventMouseButton.new()
	mouse.position = root.size * 0.5
	mouse.button_index = MOUSE_BUTTON_LEFT
	mouse.pressed = true
	root.push_input(mouse, true)
	_expect(main.get("confirmation_count") == 2, "center click blocked")


func _run() -> void:
	var main := MAIN.instantiate()
	root.add_child(main)
	var mount := main.get_node("GameMount")
	var a := HOST.instantiate() as ScoreHost
	mount.add_child(a)
	await process_frame
	_expect(a.readout.get_parent() == a.get_node("Center"), "host owns placement")
	_expect(a.readout.text == "SCORE  0", "initial value")
	a.set_score(7)
	a.set_score(7)
	_expect(a.readout.text == "SCORE  7", "repeated values must not accumulate")
	if OS.get_cmdline_user_args().has("capture"):
		await _capture()
		if not failed:
			print("[score] captured SCORE  7")
	_check_input(main)
	a.readout.show_value(-1)
	_expect(a.score == 7 and a.readout.text == "SCORE  -1", "presentation wrote score")
	a.set_score(7)
	var b := HOST.instantiate() as ScoreHost
	b.prefix = "HUD "
	mount.add_child(b)
	b.set_score(7)
	b.attach_view()
	b.attach_view()
	_expect(b.readout.text == "HUD 7" and b.score_changed.get_connections().size() == 1,
			"wiring must be idempotent")
	b.set_score(9)
	_expect(b.readout.text == "HUD 9" and a.readout.text == "SCORE  7", "isolated hosts")
	var old := b.readout
	b.detach_view()
	b.set_score(0)
	_expect(old.text == "HUD 9" and b.score_changed.get_connections().is_empty(),
			"detached view received event")
	await process_frame
	_expect(not is_instance_valid(old), "view leaked")
	b.attach_view()
	_expect(b.readout.text == "HUD 0", "reattached view missed current value")
	var last := b.readout
	main.queue_free()
	await process_frame
	_expect(not is_instance_valid(last), "host subtree leaked")
	if not failed:
		print("[score] passed: repeat=7 isolation=7 HUD=7->9 connections=1 released=true")
	quit(1 if failed else 0)
