extends Control
## The host owns outcome, event identity, clock and mute setting.
## Extracted from the HUD message and feedback roles of Dodge the Creeps.

const DURATION := 0.60
const RISE := 0.12
const ACCEPT := Color("#9de4ce")
const REJECT := Color("#ffc47a")

var _event := ""
var _accepted := false

func _ready() -> void:
    $Cue.stream = _tone()
    $Cue.volume_db = -18.0
    visible = false

func present(event_id: String, accepted: bool, muted: bool = false) -> void:
    if event_id.strip_edges().is_empty():
        return
    if muted:
        $Cue.stop()
    if event_id == _event:
        return
    _event = event_id
    _accepted = accepted
    $Message.text = "ACCEPTED" if accepted else "REJECTED"
    $Message.modulate = ACCEPT if accepted else REJECT
    $Cue.stop()
    if not muted:
        $Cue.pitch_scale = 1.25 if accepted else 0.8
        $Cue.play()
    sample_at(0.0)

func sample_at(elapsed_s: float) -> void:
    if not is_finite(elapsed_s):
        return
    var t := clampf(elapsed_s, 0.0, DURATION)
    var progress := t / RISE if t < RISE else (DURATION - t) / (DURATION - RISE)
    visible = not _event.is_empty() and t < DURATION
    $Message.position.y = -12.0 * progress if _accepted else 8.0 * progress
    $Message.scale = Vector2.ONE * (1.0 + 0.08 * progress)

func clear() -> void:
    _event = ""
    $Cue.stop()
    visible = false

func _tone() -> AudioStreamWAV:
    var stream := AudioStreamWAV.new()
    stream.format = AudioStreamWAV.FORMAT_16_BITS
    stream.mix_rate = 22050
    var frames := 2205
    var data := PackedByteArray()
    data.resize(frames * 2)
    for i in frames:
        var phase := TAU * 440.0 * i / stream.mix_rate
        var envelope := sin(PI * i / frames)
        data.encode_s16(i * 2, int(24000 * sin(phase) * envelope))
    stream.data = data
    return stream
