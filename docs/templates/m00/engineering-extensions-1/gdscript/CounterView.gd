extends Label

# The mounting code supplies the source before add_child. Main owns the state.
var source: Node
var deliveries := 0
var entries := 0
var exits := 0
var synchronized := true

func _enter_tree() -> void:
	entries += 1
	text = str(source.get("confirmation_count"))
	source.connect(&"confirmed", _on_confirmed)

func _exit_tree() -> void:
	if is_instance_valid(source) and source.is_connected(&"confirmed", _on_confirmed):
		source.disconnect(&"confirmed", _on_confirmed)
	exits += 1

func _on_confirmed(total: int) -> void:
	deliveries += 1
	text = str(total)
	synchronized = synchronized and source.get("confirmation_count") == total and source.get_node("Status").text == "Confirmations: %d" % total
