# object: Door
# sprite: door
# Walk into it and you're somewhere else. Each door's creation code says where:
# self.to (a room), self.at_x, self.at_y. A door can ask for a quest first.

# A closed one puts the hero back where they last stood clear of it. It used to shove them 8
# pixels up or down, whatever was there: into the wall by the west road, stuck for good,
# and out through the north and south roads, off the map.

# === create
self.visible = False
self.to = None
self.at_x, self.at_y = 0, 0
self.needs = None
self.needs_flag = None
self.sorry = "Not yet."
self.nag = 0
self.clear_of = None      # where the hero last stood clear of this door

# === step
self.nag -= 1
hero = instance_place(self.x, self.y, "Player")
if hero is None:
    found = instances("Player")
    if found and found[0].place_free(found[0].x, found[0].y):
        self.clear_of = (found[0].x, found[0].y)
elif not busy():
    if (self.needs and self.needs not in S["quests"] and self.needs not in S["done"]) or (self.needs_flag and not flag(self.needs_flag)):
        if self.clear_of:
            hero.x, hero.y = self.clear_of
        if self.nag <= 0:
            self.nag = 90
            say(self.sorry)
    else:
        go_to(self.to, self.at_x, self.at_y)
