# object: Person
# depth: 500
# Whoever is in the picture: at the place being investigated, or in court whoever is
# speaking, at their seat (the desk in front of them is drawn over them). A new face
# fades in, sliding a little, and the one speaking bobs gently as their words come.

# === create
self.who = None
self.scene = None
self.mood = None
self.fade = 0.0
self.hidden = False

# === step
cs = case_now()
# who was shown is kept while Juno speaks, but never carried into another place or scene
scene = (cs["place"], cs["bg"], cs["mode"]) if cs is not None else None
keep = self.who if scene == self.scene else None
self.scene = scene
who = shown_person(cs, keep) if cs is not None else None
if who != self.who:
    self.who = who
    self.fade = 0.0
# Examining, they step out of the picture so all of it can be seen: back while they speak.
b = beat(cs) if cs is not None else None
aside = cs is not None and cs["mode"] != "court" and getattr(global_vars, "menu", None) == "examine" and \
    not (b is not None and b[0] == "say" and b[1] == who)
self.fade = max(0.0, self.fade - 0.15) if aside else min(1.0, self.fade + 0.12)
self.mood = face(cs, who) if who else None
# the court looking at a photo (> point): nobody stands in front of it, not even the desk
self.hidden = b is not None and b[0] == "point"

# === draw
cs = case_now()
if cs is not None and not self.hidden:
    slide = (1 - self.fade) * 30
    if self.who is not None and self.fade > 0:
        draw_person(self.who, self.mood, self.fade, slide, 0, PERSON_X if cs["mode"] == "court" else PLACE_X)
    if cs["mode"] == "court":
        draw_sprite(f"bench_{seat_now(cs)}", 0, 0, 0)
