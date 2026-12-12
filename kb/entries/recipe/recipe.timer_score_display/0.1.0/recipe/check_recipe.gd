extends SceneTree

const MAIN := preload("res://scenes/main.tscn")
const TIMER := preload("res://recipe/timer.tscn")
const PICKUP := preload("res://recipe/pickup.tscn")
const Host := preload("res://recipe/host.gd")

var failed := false
var updates: Array[int] = []


func _initialize() -> void:
	call_deferred("_run")


func _expect(ok: bool, reason: String) -> void:
	if not ok:
		failed = true
		push_error(reason)


func _observe(value: int) -> void:
	updates.append(value)


func _check_score(host: Host, value: int) -> void:
	_expect(host.score == value, "unexpected score")
	_expect(host.readout.text == "SCORE  " + str(value), "unexpected view")


func _event(host: Host) -> void:
	if host.clock:
		host.clock.timeout.emit()
	else:
		host.pickup.emit("coin-1")
		host.pickup.emit("coin-1")
		host.pickup.emit("")


func _exercise(main: Node, scene: PackedScene) -> void:
	var host := scene.instantiate() as Host
	main.get_node("GameMount").add_child(host)
	await process_frame
	_check_score(host, 0)
	host.start_round()
	_expect(host.score_changed.get_connections().size() == 1, "duplicate display")
	host.score_changed.connect(_observe)
	updates.clear()
	if scene == TIMER:
		_expect(host.clock != null and not host.clock.is_stopped(), "clock not started")
		if not host.clock or host.clock.is_stopped():
			host.queue_free()
			await process_frame
			return
		await host.clock.timeout
	else:
		_expect(host.clock == null, "pickup used timer")
		_event(host)
	_check_score(host, 1)
	_expect(updates == [1], "event must update exactly once")
	host.score_changed.emit(1)
	_check_score(host, 1)
	host.stop_round()
	host.stop_round()
	updates.clear()
	_event(host)
	_check_score(host, 1)
	_expect(updates.is_empty(), "stopped event accepted")
	host.reset_round()
	_check_score(host, 0)
	_expect(not host.clock or host.clock.is_stopped(), "reset left clock running")
	host.start_round()
	host.start_round()
	updates.clear()
	_event(host)
	_expect(updates == [1], "replay duplicated event")
	_check_score(host, 1)
	var count: int = main.get("confirmation_count")
	var click := InputEventMouseButton.new()
	click.position = root.size * 0.5
	click.button_index = MOUSE_BUTTON_LEFT
	click.pressed = true
	root.push_input(click, true)
	_expect(main.get("confirmation_count") == count + 1, "host intercepted click")
	var view := host.readout
	var clock := host.clock
	host.queue_free()
	await process_frame
	_expect(not is_instance_valid(host) and not is_instance_valid(view)
			and not is_instance_valid(clock), "subtree leaked")


func _run() -> void:
	var main := MAIN.instantiate()
	root.add_child(main)
	await _exercise(main, TIMER)
	await _exercise(main, PICKUP)
	main.queue_free()
	await process_frame
	if not failed:
		print("[recipe] passed: timer=1 pickup=1 replay=1 stopped=0 released=true")
	quit(1 if failed else 0)
