# object: Broken
# depth: 1000
# Dread reached its most and the nerve broke: what it left (a Scar, or Resolve), told once
# before play goes on, mid-match or not. The descent's `broke` holds it until read.

# === create
global_vars.focus = None
global_vars.t = getattr(global_vars, "t", 0)
if run_now() is None:
    load_run()
self.go = make_button(VIEW_W / 2 - 130, 440, 260, 50, "Steel yourself", "read", None, 20)
self.go.hot = True
sound_play("lost", volume=0.4)

# === step
global_vars.t += 1
question_ok(True)
run_controls(self.go)
if act("go"):
    press(self.go)

# === draw
t = global_vars.t
draw_sprite("room_art", 0, 0, 0)
draw_set_alpha(0.8)
draw_set_color("#000000")
draw_rect(0, 0, VIEW_W, VIEW_H)
draw_set_alpha(1)
run = run_now()
scar = run is not None and run.get("broke") in SCAR_KEYS
flicker(t, VIEW_W / 2, 230, 220, "#c03020" if scar else "#f0c060", 0.08)
vignette(1.2)

# === draw_gui
run = run_now()
if run is not None and run.get("broke"):
    k = run["broke"]
    name, words = TRAIT_INFO[k]
    scar = k in SCAR_KEYS
    title(VIEW_W / 2, 40, "Your nerve breaks", RED, 44, "center")
    text(VIEW_W / 2, 100, "Dread filled you to the brim. It leaves its mark, and falls back.", INK, 18, "center")
    draw_sprite_ext(f"trait_{k}", 0, VIEW_W / 2 - 64, 150, 1, 1, 0, "white", 1)
    title(VIEW_W / 2, 296, f"{'A Scar' if scar else 'Resolve'}: {name}", RED if scar else GREEN, 28, "center")
    text(VIEW_W / 2, 340, words, INK, 19, "center")
    after = "If Dread fills you again while you bear a Scar, your candle goes out." if scar else \
        "Something in you held. It lasts the rest of the descent."
    text(VIEW_W / 2, 380, f"{after}   Dread is now {run['dread']}.", DIM, 16, "center")
draw_toasts()                   # a new award, told on any screen
