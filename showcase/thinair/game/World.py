# object: World
# depth: 1000
# The whole climb, one screen per zone stacked from the meadow (bottom) to the moon
# (top): sprites zone_<key>. Only the zones on screen are drawn.

# === draw
for i, (key, _) in enumerate(ZONES):
    top = WORLD_H - (i + 1) * VIEW_H
    if top < view_y + VIEW_H and top + VIEW_H > view_y:
        draw_sprite(f"zone_{key}", 0, 0, top)
