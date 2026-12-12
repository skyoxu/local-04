extends Node
## Demonstration only. The view never receives the host's score or a settlement callback.
const VIEW := preload("res://modules/result_pulse/pulse.tscn")
const Pulse := preload("res://modules/result_pulse/pulse.gd")

var score := 7
var view: Pulse
var elapsed_s := 0.0


func _ready() -> void:
    view = VIEW.instantiate() as Pulse
    add_child(view)
    view.position = get_viewport().get_visible_rect().size * 0.5 - Vector2(130, 28)


func _process(delta: float) -> void:
    elapsed_s += delta
    var cycle := floori(elapsed_s / 1.5)
    view.present(str(cycle), cycle % 2 == 0, cycle % 4 >= 2)
    view.sample_at(fmod(elapsed_s, 1.5))
