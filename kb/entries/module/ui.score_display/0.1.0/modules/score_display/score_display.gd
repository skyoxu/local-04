extends Label

## The host owns the score and decides when to update the display.
@export var prefix: String = ""

func show_value(value: int) -> void:
	text = prefix + str(value)
