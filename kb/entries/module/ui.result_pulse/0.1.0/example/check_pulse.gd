extends SceneTree

const MAIN := preload("res://scenes/main.tscn")
const HOST := preload("res://example/pulse_host.tscn")
const PulseHost := preload("res://example/pulse_host.gd")
var failed := false


func _initialize() -> void:
    call_deferred("_run")


func _expect(ok: bool, reason: String) -> void:
    if not ok:
        failed = true
        push_error(reason)


func _capture() -> void:
    _expect(DisplayServer.get_name() != "headless", "graphical display required")
    if failed:
        return
    await process_frame
    await RenderingServer.frame_post_draw
    var frame := root.get_texture().get_image()
    _expect(frame != null and not frame.is_empty(), "empty viewport")
    if not failed:
        _expect(frame.save_png("user://pulse.png") == OK, "capture failed")
    if not failed:
        print("[pulse] captured muted REJECTED at 120 ms")


func _check_resume(host: PulseHost, label: Label) -> void:
    host.elapsed_s = 0.12
    host._process(0.0)
    host.set_process(true)
    var pose := label.get_transform()
    paused = true
    await create_timer(0.7, true).timeout
    _expect(label.get_transform() == pose and host.elapsed_s == 0.12, "host pause drift")
    paused = false
    await process_frame
    await process_frame
    host.set_process(false)
    _expect(host.elapsed_s > 0.12 and host.elapsed_s < 0.60, "clock jumped on resume")
    _expect(label.is_visible_in_tree() and label.text == "ACCEPTED", "resume lost event")
    host.view.clear()


func _run() -> void:
    var main := MAIN.instantiate()
    root.add_child(main)
    var host := HOST.instantiate() as PulseHost
    main.get_node("GameMount").add_child(host)
    host.set_process(false)
    await process_frame
    var view := host.view
    var label := view.get_node("Message") as Label
    var cue := view.get_node("Cue") as AudioStreamPlayer
    await _check_resume(host, label)
    view.present("", true)
    _expect(not view.visible and not cue.playing, "empty event")
    view.present("event-1", true)
    _expect(cue.playing and cue.pitch_scale > 1 and cue.stream.get_length() > 0.09, "positive audio")
    _expect(label.text == "ACCEPTED" and label.is_visible_in_tree(), "positive label")
    view.sample_at(0.12)
    var pose := label.get_transform()
    _expect(label.position.y == -12.0 and label.scale.x > 1.0, "positive pose")
    view.sample_at(0.12)
    _expect(label.get_transform() == pose, "repeated sample drift")
    view.sample_at(0.46)
    _expect(label.get_transform() != pose, "frozen pose")
    view.sample_at(0.12)
    _expect(label.get_transform() == pose, "rewind drift")
    paused = true
    await process_frame
    await process_frame
    _expect(label.get_transform() == pose, "pause drift")
    paused = false
    view.present("event-1", true, true)
    view.present("event-1", true)
    _expect(not cue.playing and label.text == "ACCEPTED", "duplicate retriggered")
    view.sample_at(0.6)
    _expect(not view.visible, "duration overrun")
    view.sample_at(0.12)
    _expect(view.visible and label.get_transform() == pose and not cue.playing, "silent replay")
    view.present("event-2", false)
    _expect(cue.playing and cue.pitch_scale < 1.0, "negative audio")
    view.present("event-3", true, true)
    _expect(not cue.playing and label.text == "ACCEPTED", "muted interruption")
    view.present("event-4", false, true)
    view.sample_at(0.12)
    _expect(label.text == "REJECTED" and label.is_visible_in_tree(), "muted rejection")
    _expect(label.position.y == 8.0 and not cue.playing, "negative pose")
    if OS.get_cmdline_user_args().has("capture"):
        await _capture()
    _expect(host.score == 7 and main.get("confirmation_count") == 0, "settled gameplay")
    var click := InputEventMouseButton.new()
    click.position = root.size * 0.5
    click.button_index = MOUSE_BUTTON_LEFT
    click.pressed = true
    root.push_input(click, true)
    _expect(main.get("confirmation_count") == 1, "intercepted click")
    view.clear()
    view.sample_at(0.12)
    _expect(not view.visible and not cue.playing, "clear failed")
    main.queue_free()
    await process_frame
    # Audio mixing follows real time even when simulation frames are accelerated.
    var drain_until := Time.get_ticks_msec() + 300
    await create_timer(0.3).timeout
    while Time.get_ticks_msec() < drain_until:
        await process_frame
    _expect(not is_instance_valid(view) and not is_instance_valid(cue), "leaked subtree")
    if not failed:
        print("[pulse] passed: repeat rewind pause mute isolation input teardown")
    quit(1 if failed else 0)
