# object: Rustbug
# parent: Enemy
# sprite: rustbug_walk
# depth: 0
# A rusty beetle-bot that plods along and walks off ledges. One stomp flattens it.

# === create
super().on_create()

# === step
if enemy_common(self):
    return
walker_move(self)
