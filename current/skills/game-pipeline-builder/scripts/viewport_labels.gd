extends RefCounted

# Call after layout settles on a fixed-size, single-viewport test scene.
# Supply only the active HUD, excluding scrolling and animated offscreen UI.
static func violations(hud: Node, viewport_rect: Rect2) -> Array[String]:
	var issues: Array[String] = []
	for item in hud.find_children("*", "Label", true, false):
		var label := item as Label
		if not label.is_visible_in_tree() or label.text.is_empty():
			continue
		var bounds := label.get_global_transform_with_canvas() * Rect2(Vector2.ZERO, label.size)
		if not viewport_rect.grow(1.0).encloses(bounds):
			issues.append("%s outside viewport %s at %s" % [label.get_path(), viewport_rect, bounds])
	return issues
