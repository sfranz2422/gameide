/**
 * The API catalog: every name a student's Python can use, with its
 * parameters and a one-line description in beginner words.
 *
 * This is the single source of truth the spec asks for. Today it is checked
 * against the runtime both ways (catalog.test.ts: every entry exists in
 * runtime.py with exactly these parameters, and every public name in
 * runtime.py has an entry). Later phases read it to build autocomplete
 * (Phase 2), code blocks (Phase 7: blocks/catalogBlocks.ts makes one per
 * entry), event-sheet pickers (Phase 8) and the in-IDE docs — so a function added here and in runtime.py appears in all of
 * them, and one added to only one of the two fails the test.
 *
 * A function is listed only once it exists: a catalog entry is a promise
 * the runtime keeps.
 */

export type Category =
  | "Instances"
  | "Collision"
  | "Input"
  | "Motion"
  | "Physics"
  | "Drawing"
  | "Rooms"
  | "Camera"
  | "Sound"
  | "Saving"
  | "Multiplayer"
  | "Effects"
  | "Cutscenes"
  | "Debug";

/**
 * Every category, in the order the docs list them. The docs pane, the
 * blocks palette and the sheet pickers each list categories; catalog.test.ts
 * holds all three to this, so a new category can't go missing from one.
 */
export const CATEGORIES: Category[] = ["Instances", "Collision", "Input", "Motion", "Physics", "Drawing", "Sound", "Saving", "Multiplayer", "Rooms", "Camera", "Effects", "Cutscenes", "Debug"];

export type ParamType =
  | "number" | "string" | "object" | "sprite" | "key" | "button" | "color" | "boolean" | "room" | "instance" | "layer" | "any"
  | "sound" | "font" | "padbutton" | "axis";

export interface Param {
  name: string;
  type: ParamType;
  /** Shown in docs and used as the default in generated code. Present = optional. */
  default?: string;
}

export interface ApiFunction {
  kind: "function";
  name: string;
  category: Category;
  params: Param[];
  returns: string; // in words: "an instance or None"
  description: string;
  /**
   * Also worth calling for what it does, ignoring what it gives back
   * (instance_create, move_and_collide): code blocks then offer a statement
   * version beside the value one.
   */
  alsoStatement?: boolean;
}

export interface ApiVariable {
  kind: "variable";
  name: string;
  category: Category;
  type: string;
  description: string;
}

export type ApiEntry = ApiFunction | ApiVariable;

const fn = (
  category: Category,
  name: string,
  params: Param[],
  returns: string,
  description: string,
  extra: Partial<ApiFunction> = {},
): ApiFunction => ({ kind: "function", name, category, params, returns, description, ...extra });

const p = (name: string, type: ParamType, def?: string): Param => (def === undefined ? { name, type } : { name, type, default: def });

export const API: ApiEntry[] = [
  // Instances
  fn("Instances", "instance_create", [p("x", "number"), p("y", "number"), p("obj", "object")], "the new instance",
    "Makes a new instance of an object at (x, y). Its Create event runs straight away.", { alsoStatement: true }),
  fn("Instances", "instance_exists", [p("obj", "object")], "True or False",
    "Is there at least one instance of this object? Also takes an instance, to ask if it is still alive."),
  fn("Instances", "instance_number", [p("obj", "object")], "a whole number",
    "How many instances of this object there are, counting its children."),
  fn("Instances", "instance_nearest", [p("x", "number"), p("y", "number"), p("obj", "object")], "an instance or None",
    "The instance of this object closest to (x, y). Never the instance asking."),
  fn("Instances", "instances", [p("obj", "object")], "a list of instances",
    "Every instance of this object, for a for loop: for e in instances(\"Enemy\"):"),

  // Collision
  fn("Collision", "place_meeting", [p("x", "number"), p("y", "number"), p("obj", "object")], "True or False",
    "Would this instance touch that object — or that tile layer's solid tiles — if it were at (x, y)?"),
  fn("Collision", "place_free", [p("x", "number"), p("y", "number")], "True or False",
    "Is (x, y) free of every solid instance and solid tile?"),
  fn("Collision", "instance_place", [p("x", "number"), p("y", "number"), p("obj", "object")], "an instance or None",
    "Which instance of that object this one would touch at (x, y)."),
  fn("Collision", "collision_point", [p("x", "number"), p("y", "number"), p("obj", "object")], "an instance or None",
    "The instance of that object covering the point (x, y)."),
  fn("Collision", "tile_at", [p("x", "number"), p("y", "number"), p("layer", "layer", "None")], "a tile number or None",
    "Which tile is at (x, y) on a tile layer (or the top one). Tiles are numbered from 0, across then down the tileset."),
  fn("Collision", "tile_set", [p("x", "number"), p("y", "number"), p("tile", "number"), p("layer", "layer", "None")], "nothing",
    "Changes the tile at (x, y) — None removes it. Breakable blocks, doors that open."),

  fn("Collision", "collision_line", [p("x1", "number"), p("y1", "number"), p("x2", "number"), p("y2", "number"), p("obj", "object", "None")],
    "an instance, a tile layer's name, or None",
    "The first thing a straight line from (x1, y1) to (x2, y2) touches, nearest the start: an instance of that object, or that tile layer's solid tiles — or, with none named, anything solid. None means a clear line: can the guard see the player?"),
  fn("Collision", "path_find", [p("x1", "number"), p("y1", "number"), p("x2", "number"), p("y2", "number"), p("cell", "number", "16")],
    "a list of (x, y) points, or an empty list",
    "A way from (x1, y1) to (x2, y2) round every solid tile and solid instance, on a grid of `cell` pixels: the points to walk through, in order. Empty when there is no way. For games seen from above; follow it with move_towards."),

  // Physics (engine/physics.ts): self.physics = True and the properties beside it do most of it.
  fn("Physics", "physics_gravity", [p("x", "number"), p("y", "number")], "nothing",
    "Which way, and how hard, physics pulls everything with self.physics = True: pixels per step, added each step. It starts as physics_gravity(0, 0.3); (0, 0) floats, like space."),
  fn("Physics", "physics_join", [p("a", "instance"), p("b", "instance", "None"), p("kind", "string", '"hinge"'), p("x", "number", "None"), p("y", "number", "None"), p("strength", "number", "None")],
    "a joint, for physics_unjoin",
    `Joins two physics instances, or a to the room itself when b is None. "hinge": pinned at (x, y) and free to turn — wheels, doors, pendulums. "weld": stuck together as one. "shock": a is a wheel on b, on a spring that soaks up bumps. "rope": never further apart than now. "spring": a rope that pulls back. (x, y) is a's origin if left out (b's, for a rope or spring). Give a strength and a harder pull than that in one step breaks it (see physics_broken); left out, it never breaks.`),
  fn("Physics", "physics_unjoin", [p("joint", "any")], "nothing",
    "Ends a joint physics_join made: cut the rope. A joint already gone (one of its instances was destroyed) is no matter."),
  fn("Physics", "physics_broken", [], "a list of joints",
    "The joints that broke in the last step, because something pulled harder than their strength: if self.joint in physics_broken():"),
  fn("Physics", "physics_ground", [p("points", "any"), p("friction", "number", "0.5")], "nothing",
    "Sloping ground for physics things to rest on and roll along: a line through a list of (x, y) points, like [(0, 300), (200, 260), (400, 300)]. It can't be seen (draw over it), and it's gone when the room changes."),

  // Input
  fn("Input", "keyboard_check", [p("key", "key")], "True or False", "Is this key held down?"),
  fn("Input", "keyboard_check_pressed", [p("key", "key")], "True or False", "Was this key pressed this step?"),
  fn("Input", "keyboard_check_released", [p("key", "key")], "True or False", "Was this key let go this step?"),
  fn("Input", "touch_controls", [p("show", "boolean", "True"), p("buttons", "any", "('space', 'x')"), p("always", "boolean", "False")], "nothing",
    'On-screen controls for a touchscreen: arrows (the arrow keys) and a button for each key in buttons, up to 4. Pressing one holds that key, so keyboard_check code just works. Shown only on a touchscreen unless always=True; touch_controls(False) hides them.'),
  fn("Input", "keyboard_typed", [], "a list of key names",
    'The keys pressed this step, in the order they were pressed, like ["h", "i", "space"]; [] if none. Holding a key repeats it, as typing does. Use it to type words: keyboard_check_pressed can\'t tell which of two letters pressed in the same step came first.'),
  fn("Input", "mouse_check", [p("button", "button", '"left"')], "True or False", "Is this mouse button held down?"),
  fn("Input", "mouse_check_pressed", [p("button", "button", '"left"')], "True or False",
    "Was this mouse button pressed this step?"),
  fn("Input", "mouse_check_released", [p("button", "button", '"left"')], "True or False",
    "Was this mouse button let go this step?"),
  fn("Input", "mouse_wheel", [], "a whole number",
    "How far the mouse wheel turned this step, in notches: up (away from you) is positive, down negative, 0 if it didn't turn. A trackpad's scroll counts too."),
  fn("Input", "gamepad_check", [p("button", "padbutton"), p("pad", "number", "0")], "True or False",
    'Is this button held on a gamepad? "a", "b", "x", "y", "lb", "rb", "lt", "rt", "start", "select", "up", "down", "left", "right"… pad 0 is the first one plugged in.'),
  fn("Input", "gamepad_check_pressed", [p("button", "padbutton"), p("pad", "number", "0")], "True or False",
    "Was this gamepad button pressed this step?"),
  fn("Input", "gamepad_check_released", [p("button", "padbutton"), p("pad", "number", "0")], "True or False",
    "Was this gamepad button let go this step?"),
  fn("Input", "gamepad_axis", [p("axis", "axis"), p("pad", "number", "0")], "a number from -1 to 1",
    'How far a stick is pushed: "left_x", "left_y", "right_x" or "right_y". Right and down are positive; a stick at rest is 0.'),
  fn("Input", "gamepad_connected", [p("pad", "number", "0")], "True or False", "Is a gamepad plugged in as this number?"),
  { kind: "variable", name: "mouse_x", category: "Input", type: "number", description: "The mouse's x in the room." },
  { kind: "variable", name: "mouse_y", category: "Input", type: "number", description: "The mouse's y in the room." },

  // Motion
  fn("Motion", "move_towards", [p("x", "number"), p("y", "number"), p("speed", "number")], "nothing",
    "Points this instance at (x, y) and sets its speed."),
  fn("Motion", "point_direction", [p("x1", "number"), p("y1", "number"), p("x2", "number"), p("y2", "number")],
    "degrees", "The direction from one point to another: 0 is right, 90 is up."),
  fn("Motion", "point_distance", [p("x1", "number"), p("y1", "number"), p("x2", "number"), p("y2", "number")],
    "a number", "The distance between two points, in pixels."),
  fn("Motion", "move_and_collide", [p("dx", "number"), p("dy", "number"), p("obj", "object", "None")],
    "a list of the instances it bumped into",
    "Moves by (dx, dy), stopping flush against the object or tile layer — or, with none named, anything solid, solid tiles included.",
    { alsoStatement: true }),

  fn("Motion", "clamp", [p("value", "number"), p("low", "number"), p("high", "number")], "a number",
    "value, kept between low and high: clamp(hp, 0, 10)."),
  fn("Motion", "lerp", [p("a", "number"), p("b", "number"), p("t", "number")], "a number",
    "The point t of the way from a to b: lerp(0, 100, 0.25) is 25. A camera or a health bar easing towards a value."),
  fn("Motion", "approach", [p("value", "number"), p("target", "number"), p("step", "number")], "a number",
    "value moved towards target by at most step, never past it: speeding up and slowing down smoothly."),
  fn("Motion", "sign", [p("value", "number")], "1, -1 or 0", "1 for a positive number, -1 for a negative one, 0 for 0: which way something is going."),
  fn("Motion", "choose", [p("options", "any")], "one of them", 'One of a list, picked at random: choose(["red", "green", "blue"]).'),

  // Drawing
  fn("Drawing", "draw_self", [], "nothing", "Draws this instance's sprite as it would be drawn without a Draw event."),
  fn("Drawing", "draw_sprite", [p("sprite", "sprite"), p("frame", "number"), p("x", "number"), p("y", "number")],
    "nothing", "Draws one frame of a sprite at (x, y)."),
  fn("Drawing", "draw_text", [p("x", "number"), p("y", "number"), p("text", "any"), p("width", "number", "None")], "nothing",
    "Writes text with its top-left corner at (x, y). Given a width, long lines are broken between words to fit inside it."),
  fn("Drawing", "draw_rect",
    [p("x1", "number"), p("y1", "number"), p("x2", "number"), p("y2", "number"), p("outline", "boolean", "False")],
    "nothing", "Draws a rectangle between two corners, filled unless outline is True."),
  fn("Drawing", "draw_set_alpha", [p("alpha", "number")], "nothing",
    "How solid what you draw is from now on, in this event: 1 solid, 0.5 see-through, 0 invisible."),
  fn("Drawing", "draw_set_color", [p("color", "color")], "nothing",
    'Sets the colour for what is drawn next: "red", "#ff8800" or (255, 136, 0).'),
  fn("Drawing", "draw_set_font", [p("font", "font", "None"), p("size", "number", "16")], "nothing",
    "Sets the font for draw_text from now on: one from the Fonts folder, and its size. draw_set_font() goes back to the built-in font."),

  fn("Drawing", "draw_sprite_ext",
    [p("sprite", "sprite"), p("frame", "number"), p("x", "number"), p("y", "number"), p("xscale", "number", "1"), p("yscale", "number", "1"),
      p("angle", "number", "0"), p("color", "color", '"white"'), p("alpha", "number", "1")],
    "nothing", 'A frame of a sprite, scaled (2 is twice the size, -1 flipped), turned (degrees, anticlockwise), tinted ("white" leaves it alone) and faded (1 solid, 0 invisible).'),
  fn("Drawing", "draw_line", [p("x1", "number"), p("y1", "number"), p("x2", "number"), p("y2", "number"), p("width", "number", "1")], "nothing",
    "Draws a straight line from (x1, y1) to (x2, y2), `width` pixels thick."),
  fn("Drawing", "draw_circle", [p("x", "number"), p("y", "number"), p("r", "number"), p("outline", "boolean", "False")], "nothing",
    "Draws a circle round (x, y) with radius r, filled unless outline is True."),
  fn("Drawing", "draw_ellipse", [p("x1", "number"), p("y1", "number"), p("x2", "number"), p("y2", "number"), p("outline", "boolean", "False")], "nothing",
    "Draws an oval filling the box between two corners, filled unless outline is True."),
  fn("Drawing", "draw_triangle",
    [p("x1", "number"), p("y1", "number"), p("x2", "number"), p("y2", "number"), p("x3", "number"), p("y3", "number"), p("outline", "boolean", "False")],
    "nothing", "Draws a triangle with corners at three points, filled unless outline is True."),
  fn("Drawing", "draw_rect_gradient",
    [p("x1", "number"), p("y1", "number"), p("x2", "number"), p("y2", "number"), p("color1", "color"), p("color2", "color"), p("vertical", "boolean", "True")],
    "nothing", "A rectangle shading from color1 to color2: top to bottom, or left to right with vertical=False. Skies, health bars."),
  fn("Drawing", "draw_floor",
    [p("sprite", "sprite"), p("frame", "number"), p("x", "number"), p("y", "number"), p("angle", "number"), p("height", "number", "32"),
      p("horizon", "number", "120"), p("focal", "number", "320"), p("outside", "color", '"black"')],
    "nothing", 'Lays a picture flat and looks along it from just above, like the road in an old kart racer. (x, y) is where the camera stands on the picture, angle the way it faces (degrees, anticlockwise; 0 is right), height how far above the floor it is, horizon the screen row where the floor ends, focal how narrow the view is (bigger is more zoomed in), and outside the colour past the picture\'s edge.'),
  fn("Drawing", "floor_point", [p("x", "number"), p("y", "number")], "(screen x, screen y, scale), or None behind the camera",
    "Where a point on the last draw_floor's picture is on screen, and how many screen pixels one picture pixel covers there: draw a sprite at that place and scale and it stands on the floor."),
  fn("Drawing", "draw_set_halign", [p("align", "string")], "nothing",
    'Where draw_text\'s x is from now on, in this event: "left" (the start), "center" or "right" of the text. Centring a title: draw_set_halign("center").'),
  fn("Drawing", "draw_set_valign", [p("align", "string")], "nothing",
    'Where draw_text\'s y is from now on, in this event: "top", "middle" or "bottom" of the text.'),
  fn("Drawing", "string_width", [p("text", "any")], "a number of pixels", "How wide draw_text would write this, in the font set now."),
  fn("Drawing", "string_height", [p("text", "any")], "a number of pixels", "How tall draw_text would write this, in the font set now (more lines, taller)."),
  fn("Drawing", "string_wrap", [p("text", "any"), p("width", "number")], "text with line breaks",
    "The text broken between words so no line is wider than width, in the font set now. To type a page out letter by letter: draw_text(x, y, string_wrap(text, 300)[:n])."),

  // Rooms and the game
  fn("Rooms", "room_goto", [p("room", "room")], "nothing", "Goes to another room at the end of this step."),
  fn("Rooms", "room_restart", [], "nothing", "Starts this room again at the end of this step."),
  fn("Rooms", "room_name", [], "the room's name", 'The name of the room the game is in now: if room_name() == "Title":'),
  fn("Rooms", "game_restart", [], "nothing", "Starts the whole game again, from the first room."),
  fn("Rooms", "game_pause", [p("paused", "boolean", "True")], "nothing",
    "Pauses the game (or carries on, with False): nothing moves, animates, counts down or collides, and Step and key events run only for instances with self.ignore_pause = True — a pause menu. Everything is still drawn."),
  fn("Rooms", "question_ok", [p("ok", "boolean", "True")], "nothing",
    "In a showcase game, which stops for a Python question now and then: says whether now is a fair moment to stop. Call it every step, question_ok(standing_still), and a question never lands mid-jump. (After two minutes of not OK it's asked anyway.) Elsewhere it does nothing."),
  fn("Rooms", "question_waiting", [], "True or False",
    'Is a Python question waiting for a fair moment (question_ok)? Show "Question coming!" so the player can find somewhere safe.'),
  fn("Rooms", "game_paused", [], "True or False", "Is the game paused?"),
  { kind: "variable", name: "global_vars", category: "Rooms", type: "namespace",
    description: "Somewhere to keep values every object can see: global_vars.score = 0" },
  { kind: "variable", name: "room_width", category: "Rooms", type: "number", description: "The width of the room." },
  { kind: "variable", name: "room_height", category: "Rooms", type: "number", description: "The height of the room." },

  // Camera
  fn("Camera", "camera_follow", [p("instance", "instance"), p("smoothing", "number", "None")], "nothing",
    "Keeps the view centred on an instance (camera_follow(self)). smoothing: 1 sticks to it, 0.1 glides. None stops following."),
  fn("Camera", "camera_set", [p("x", "number"), p("y", "number")], "nothing",
    "Puts the view's top-left corner at (x, y) in the room, and stops following."),
  fn("Camera", "camera_zoom", [p("zoom", "number", "1"), p("steps", "number", "0")], "nothing",
    "Zooms the view in or out about its middle: 2 shows half as much, twice as big; 0.5 twice as much; 1 as drawn. Over `steps` steps, or at once. Draw GUI isn't zoomed."),
  fn("Camera", "camera_shake", [p("strength", "number", "4"), p("steps", "number", "15")], "nothing",
    "Shakes the screen by up to `strength` pixels, fading out over `steps` steps. Great for hits and explosions."),
  { kind: "variable", name: "view_x", category: "Camera", type: "number", description: "Where the view's left edge is in the room." },
  { kind: "variable", name: "view_y", category: "Camera", type: "number", description: "Where the view's top edge is in the room." },
  { kind: "variable", name: "view_width", category: "Camera", type: "number", description: "How wide the view is (the game window)." },
  { kind: "variable", name: "view_height", category: "Camera", type: "number", description: "How tall the view is." },

  // Sound
  fn("Sound", "sound_play", [p("sound", "sound"), p("loop", "boolean", "False"), p("volume", "number", "1")], "nothing",
    "Plays a sound from the Sounds folder. loop=True plays it again and again until sound_stop. volume: 0 (silent) to 1."),
  fn("Sound", "sound_stop", [p("sound", "sound", "None")], "nothing",
    "Stops a sound everywhere it is playing — or, with none named, every sound (not the music)."),
  fn("Sound", "sound_playing", [p("sound", "sound")], "True or False", "Is this sound playing right now?"),
  fn("Sound", "music_play", [p("sound", "sound"), p("loop", "boolean", "True"), p("volume", "number", "1")], "nothing",
    "Plays a sound as the music. There is only ever one music: this replaces any already playing."),
  fn("Sound", "music_stop", [], "nothing", "Stops the music."),

  // Saving
  fn("Saving", "save_set", [p("key", "string"), p("value", "any")], "nothing",
    'Keeps a value for next time the game is played, under a name: save_set("best", score). Numbers, text, True/False, lists and dicts.'),
  fn("Saving", "save_get", [p("key", "string"), p("default", "any", "None")], "the saved value, or default",
    'A value kept with save_set — or `default` if nothing is saved under that name: save_get("best", 0).'),
  fn("Saving", "save_delete", [p("key", "string")], "nothing", "Forgets one saved value."),
  fn("Saving", "save_clear", [], "nothing", "Forgets everything this game saved."),
  fn("Saving", "high_score", [p("score", "number"), p("board", "string", "None")], "nothing",
    'Puts a score on the board beside your game once it\'s published: high_score(score). Each player\'s best shows, by first name, to others at the same school. Nothing happens while you\'re playing it in the editor. If lowest wins, or the score is a time in seconds, say so in the game\'s Settings. A game can have more boards: name them in Settings ("Other boards") and say which, like high_score(1200, "Unlimited").'),

  // Multiplayer: a published game's room (runtime.py, player/net.ts)
  fn("Multiplayer", "net_room", [], "the room's code, or None",
    'The code of the room this game is in, like "KXTD", or None. A published game asks for a room before it starts, if its code uses net_ functions. In the editor it is always None, and every net_ function does nothing — so build the game alone first.'),
  fn("Multiplayer", "net_me", [], "you as a player, or None",
    "You, as the others see you: net_me().number (the number over your head), net_me().name, and what you last sent. The room keeps what you sent, so after a reload net_me().best is your best again."),
  fn("Multiplayer", "net_players", [], "a list of players",
    'Everyone else in the room now — not you, and not anyone away. Each has .number, .name, and what their game sent with net_send. Draw them at .draw_x and .draw_y: their x and y, smoothed between updates (send vx and vy too, and ay for gravity, and they keep moving between them): for p in net_players(): draw_sprite("ghost", 0, p.draw_x, p.draw_y)'),
  fn("Multiplayer", "net_send", [p("state", "any")], "nothing",
    'What the others see of you, as a dict of names and values: net_send({"x": self.x, "y": self.y}). Send it every step; the newest is what counts. Up to 2000 characters.'),
  fn("Multiplayer", "net_shout", [p("message", "any")], "nothing",
    'Sends a message once to everyone else in the room, for something that happens once: net_shout({"snowball": [self.x, self.y]}). They read it with net_messages().'),
  fn("Multiplayer", "net_tell", [p("number", "number"), p("message", "any")], "nothing",
    'Sends a message to ONE other player, by their number: net_tell(3, {"role": "mimic"}). Nobody else gets it, which is what keeps a secret (a role, a hand of cards) secret. They read it with net_messages(); its .private is True.'),
  fn("Multiplayer", "net_host", [], "a player's number, or None",
    "The number of the player whose game is in charge: it deals the roles, counts the votes, decides, so every game agrees. The room's maker while they're in it (and not away); if they leave, the next. if net_host() == net_me().number: this game decides."),
  fn("Multiplayer", "net_messages", [], "a list of messages",
    "The messages other players shouted (or told you alone: .private is True) that arrived this step. Each has .sender (their number), .data (what they sent) and .age (how many seconds ago). Read them every step: they are only there for one."),
  fn("Multiplayer", "net_away", [p("away", "boolean", "True")], "nothing",
    "Hides you from the others, for a pause menu: they don't see you, and their messages don't reach you. net_away(False) brings you back. A Python check question does this by itself."),

  // Raids: players' kingdoms kept on the server (runtime.py's raid_ section, player/raids.ts, backend/raids.py)
  fn("Multiplayer", "raid_online", [], "True or False",
    "True in a published game, signed in: raids between players' kingdoms can happen. In the editor it's False, and every raid_ function does nothing."),
  fn("Multiplayer", "raid_share", [p("buildings", "any"), p("gold", "number"), p("food", "number"), p("power", "number", "1")], "nothing",
    'Shares your kingdom for others at your school to raid while you\'re away: a list of {"kind", "gx", "gy", "level"}, and the gold and food in it. Only a change is sent.'),
  fn("Multiplayer", "raid_find", [], "nothing",
    "Asks the server for a kingdom to raid, near your trophies, at your school. The answer comes a moment later, in raid_found()."),
  fn("Multiplayer", "raid_found", [], "a dict, or None",
    'The kingdom found: {"id", "name", "trophies", "buildings", "gold", "food", "win", "lose"} (the loot on offer, the trophies at stake); {"id": None, "why": ...} with nobody to raid; None while it\'s coming.'),
  fn("Multiplayer", "raid_finish", [p("raid_id", "number"), p("stars", "number"), p("percent", "number"), p("gold", "number"), p("food", "number"), p("replay", "any", "None")], "nothing",
    "How the raid went: stars (0-3), percent knocked down, the gold and food taken, and a replay (a list of [seconds, troop, x, y]). The server checks it against what was on offer."),
  fn("Multiplayer", "raid_result", [], "a dict, or None",
    'After raid_finish: {"trophies": your change, "mine": your trophies now}, once the server has answered.'),
  fn("Multiplayer", "raid_news", [], "a dict, or None",
    'Your trophies, your shield (seconds left) and the raids on your kingdom: {"trophies", "shield", "defenses": [...]}, each defense with who, stars, what they took and whether it\'s new.'),
  fn("Multiplayer", "raid_seen", [p("ids", "any")], "nothing",
    "Tells the server your game has taken these raids' losses off your kingdom, so they're no longer new."),

  // Alliances: players at one school banded together (runtime.py's ally_ section, backend/alliances.py)
  fn("Multiplayer", "ally_news", [], "a dict, or None",
    'Your school\'s alliances and yours: {"school": [...], "alliance": None or {"members", "requests", "messages", "gifts", ...}}. None outside a published game.'),
  fn("Multiplayer", "ally_error", [], "words, or None",
    "Why the last alliance order was refused (the alliance is full, you asked a moment ago…), once; None if it wasn't."),
  fn("Multiplayer", "ally_create", [p("word1", "number"), p("word2", "number"), p("banner", "number")], "nothing",
    "Founds an alliance named by two of your game's words, by number, with a banner number: no typed name ever reaches anyone."),
  fn("Multiplayer", "ally_join", [p("alliance_id", "number")], "nothing", "Joins an alliance at your school, if it has room."),
  fn("Multiplayer", "ally_leave", [], "nothing", "Leaves your alliance. Its leader passes on; the last one out ends it."),
  fn("Multiplayer", "ally_ask", [p("room", "number")], "nothing", "Asks your alliance for troops: so much room."),
  fn("Multiplayer", "ally_give", [p("request_id", "number"), p("kind", "string"), p("count", "number"), p("space", "number")], "nothing",
    "Gives troops to an ally's request: how many of a kind, and the room each takes. The server checks they fit."),
  fn("Multiplayer", "ally_taken", [p("ids", "any")], "nothing", "Tells the server your game has put these gifts in your army."),
  fn("Multiplayer", "ally_say", [p("phrase", "number")], "nothing", "A message to your alliance: one of your game's phrases, by number."),

  // Effects: game feel (engine/effects.ts, render/feel.ts)
  fn("Effects", "effect", [p("kind", "string"), p("x", "number"), p("y", "number"), p("color", "color", "None"), p("scale", "number", "1")], "nothing",
    'A ready-made effect at (x, y): "explosion", "sparkle", "dust", "smoke", "confetti" or "hit". scale makes it bigger or smaller; color changes its colours.'),
  fn("Effects", "particles", [p("x", "number"), p("y", "number"), p("count", "number", "12"), p("color", "color", '"white"'), p("speed", "number", "3"),
    p("size", "number", "3"), p("life", "number", "30"), p("gravity", "number", "0"), p("spread", "number", "360"), p("direction", "number", "90"),
    p("shape", "string", '"square"'), p("depth", "number", "-1000")], "nothing",
    'A burst of particles at (x, y): how many, their colour (or a list of colours), speed, size and life in steps. spread is how wide a fan, in degrees, around direction (90 is up); shape "square" or "circle".'),
  fn("Effects", "weather", [p("kind", "string", "None"), p("amount", "number", "1")], "nothing",
    'Rain or snow across the screen until changed: weather("rain"), weather("snow", 3) for a blizzard, weather(None) to stop.'),
  fn("Effects", "particles_clear", [], "nothing", "Removes every particle, and stops the weather."),
  fn("Effects", "hit_pause", [p("steps", "number", "4")], "nothing",
    "Freezes the whole game for a few steps — the tiny stop that makes a hit feel hard. Pair it with camera_shake."),
  fn("Effects", "lighting", [p("darkness", "number", "0.8"), p("color", "color", '"black"')], "nothing",
    "Darkens this room (0 is daylight, 1 pitch black) everywhere light() doesn't shine. A new room starts in daylight."),
  fn("Effects", "light", [p("x", "number"), p("y", "number"), p("radius", "number", "100"), p("color", "color", '"white"'), p("strength", "number", "1")], "nothing",
    "A light at (x, y) for this step: call it every step (in Step) to keep it on — light(self.x, self.y, 120) carries a torch."),
  fn("Effects", "screen_effect", [p("name", "string", "None")], "nothing",
    'A look for the whole screen: "crt" (an old TV), "vignette" (dark corners), "grayscale", "sepia", "pixelate" — or None.'),
  fn("Effects", "screen_flash", [p("color", "color", '"white"'), p("steps", "number", "8")], "nothing",
    "Flashes the whole screen a colour, fading out over a few steps: a big hit, lightning, a power-up."),
  fn("Effects", "screen_fade", [p("to", "number", "1.0"), p("steps", "number", "30"), p("color", "color", '"black"')], "nothing",
    "Fades the screen to a colour (to=1) or back from it (to=0). Fade out, change room, fade in: it lasts across rooms."),
  fn("Effects", "tween", [p("target", "any"), p("prop", "string"), p("to", "number"), p("steps", "number", "30"), p("ease", "string", '"out_quad"')], "nothing",
    'Moves a property smoothly to a value over `steps` steps: tween(self, "y", 100, 30, "out_bounce"). Eases: linear, in_quad, out_quad, in_out_quad, in_cubic, out_cubic, in_out_cubic, in_sine, out_sine, in_out_sine, in_back, out_back, in_out_back, in_bounce, out_bounce, out_elastic.'),
  fn("Effects", "tween_stop", [p("target", "any"), p("prop", "string", "None")], "nothing",
    "Stops a target's tweens (or just the one moving prop), leaving it where it got to."),
  fn("Effects", "ease", [p("name", "string"), p("t", "number")], "a number",
    'An easing at t, from 0 to 1: the curve tween() moves along. ease("out_bounce", 0.5).'),
  fn("Cutscenes", "scene_move", [p("instance", "instance"), p("x", "number"), p("y", "number"), p("steps", "number", "60"), p("ease", "string", '"in_out_sine"'), p("wait", "boolean", "True")], "nothing",
    "A cutscene step: moves an instance to (x, y) over that many steps, animating as it goes. Each scene_ call lines up a step, and they play one after another while the game holds still. wait=False lets the next step start with it, so two can walk together. Esc or the Skip button on screen skips the scene."),
  fn("Cutscenes", "scene_wait", [p("steps", "number", "30")], "nothing", "A cutscene step: nothing happens for a while. 60 steps is about a second."),
  fn("Cutscenes", "scene_say", [p("text", "any"), p("name", "string", "None"), p("picture", "sprite", "None"), p("above", "instance", "None")], "nothing",
    'A cutscene step: shows text and waits for Space, Enter or a click. picture is a sprite shown beside the words, like a face: scene_say("Hello!", "Ann", picture="AnnFace"). above is an instance to speak from, in a speech bubble over its head: scene_say("Hello!", above=friend).'),
  fn("Cutscenes", "scene_ask", [p("question", "any"), p("choices", "any"), p("name", "string", "None"), p("then", "any", "None"), p("picture", "sprite", "None")], "nothing",
    'A cutscene step: asks a question and waits for a choice: scene_ask("Open it?", ["Yes", "No"]). answer() has it afterwards, or give a then function, called with the choice. Skipping the scene takes the first choice.'),
  fn("Cutscenes", "scene_camera", [p("x", "number"), p("y", "number"), p("steps", "number", "45"), p("ease", "string", '"in_out_sine"')], "nothing",
    "A cutscene step: glides the view until (x, y) is in its middle. When the scene ends, the camera goes back to following what it followed."),
  fn("Cutscenes", "scene_zoom", [p("zoom", "number", "1"), p("steps", "number", "30")], "nothing", "A cutscene step: zooms the view (2 is closer, 1 as drawn) and waits until it's there. It stays zoomed until you zoom back."),
  fn("Cutscenes", "scene_fade", [p("to", "number", "1.0"), p("steps", "number", "30"), p("color", "color", '"black"')], "nothing", "A cutscene step: fades the screen to a colour (to=1) or back from it (to=0), and waits until it's done."),
  fn("Cutscenes", "scene_shake", [p("strength", "number", "4"), p("steps", "number", "15")], "nothing", "A cutscene step: shakes the view, and goes straight on to the next step."),
  fn("Cutscenes", "scene_sound", [p("sound", "sound")], "nothing", "A cutscene step: plays a sound, and goes straight on to the next step."),
  fn("Cutscenes", "scene_do", [p("function", "any")], "nothing", "A cutscene step: calls a function of yours, for anything else: scene_do(open_door), with no () after its name."),
  fn("Cutscenes", "scene_room", [p("room", "room")], "nothing", "A cutscene step: goes to another room, which ends the scene. Steps after it never run."),
  fn("Cutscenes", "scene_bars", [p("on", "boolean", "True"), p("steps", "number", "20")], "nothing", "A cutscene step: slides black movie bars in at the top and bottom of the screen (or out, with False), and goes straight on. They always slide out when the scene ends."),
  fn("Cutscenes", "scene_flash", [p("color", "color", '"white"'), p("steps", "number", "8")], "nothing", "A cutscene step: flashes the whole screen a colour, and goes straight on."),
  fn("Cutscenes", "scene_caption", [p("text", "any"), p("steps", "number", "120"), p("color", "color", '"white"'), p("size", "number", "28")], "nothing",
    'A cutscene step: words in the middle of the screen, over everything, even a fade to black: scene_caption("Three days later..."). They fade in and out, and the next step waits for them.'),
  fn("Cutscenes", "scene_sprite", [p("instance", "instance"), p("sprite", "sprite")], "nothing", "A cutscene step: changes an instance's sprite, and goes straight on."),
  fn("Cutscenes", "scene_animate", [p("instance", "instance"), p("steps", "number", "60"), p("wait", "boolean", "True")], "nothing",
    "A cutscene step: plays an instance's animation on the spot for that many steps. The game holds still during a scene, so without this only moving instances animate. wait=False lets the next step start with it."),
  fn("Cutscenes", "scene_face", [p("instance", "instance"), p("target", "any")], "nothing",
    'A cutscene step: flips an instance to look "left", "right", or at another instance: scene_face(self, friend). It takes the sprite to be drawn facing right.'),
  fn("Cutscenes", "scene_show", [p("instance", "instance"), p("steps", "number", "0"), p("wait", "boolean", "True")], "nothing", "A cutscene step: makes a hidden instance appear, fading in over that many steps. 0 is at once."),
  fn("Cutscenes", "scene_hide", [p("instance", "instance"), p("steps", "number", "0"), p("wait", "boolean", "True")], "nothing", "A cutscene step: makes an instance disappear, fading out over that many steps. 0 is at once. It's still there, unseen; scene_destroy removes it."),
  fn("Cutscenes", "scene_tint", [p("instance", "instance"), p("color", "color", '"white"'), p("steps", "number", "0"), p("wait", "boolean", "True")], "nothing", 'A cutscene step: tints an instance a colour, over that many steps. "white" puts the sprite back as drawn.'),
  fn("Cutscenes", "scene_create", [p("x", "number"), p("y", "number"), p("obj", "object")], "the new instance",
    'A cutscene step: a new instance appears at (x, y) when the scene gets to this line. It hands the instance back straight away, so later steps can use it: ghost = scene_create(300, 200, "Ghost"). It exists from this line, with its Create event run, but stays hidden until its turn.', { alsoStatement: true }),
  fn("Cutscenes", "scene_destroy", [p("instance", "instance")], "nothing", "A cutscene step: destroys an instance, and goes straight on."),
  fn("Cutscenes", "scene_playing", [], "True or False", "Is a cutscene playing?"),
  fn("Cutscenes", "scene_skip", [], "nothing", "Plays the rest of the scene instantly, as Esc and the Skip button do. Anything it would have moved or changed still happens."),
  fn("Effects", "say", [p("text", "any"), p("name", "string", "None"), p("picture", "sprite", "None"), p("above", "instance", "None")], "nothing",
    "Shows text in a box at the bottom of the screen, typed out. Space, Enter or a click goes on to the next say(). picture is a sprite shown beside the words, like a face; above is an instance to speak from, in a speech bubble over its head."),
  fn("Effects", "ask", [p("question", "any"), p("choices", "any"), p("name", "string", "None"), p("then", "any", "None"), p("picture", "sprite", "None")], "nothing",
    'Asks a question in the dialogue box with choices under it: ask("Fight or run?", ["Fight", "Run"]). Click or tap one, use the arrow keys and Enter, or press its number. Comes after say() lines already waiting.'),
  fn("Effects", "answer", [], "the choice's text, or None",
    'The choice picked for the last ask(): if answer() == "Run": … None while the question is still up. Or give ask a then function, called with the choice.'),
  fn("Effects", "dialogue_open", [], "True or False", "True while say() has something on screen: stop the player moving while people talk."),
  fn("Effects", "dialogue_style", [p("speed", "number", "1"), p("sound", "sound", "None")], "nothing",
    "How the words of say() and scene_say() get typed out, from now on: speed is letters a step (0.5 is slower, 2 faster), and sound plays as they appear."),
  fn("Effects", "dialogue_clear", [], "nothing", "Closes the dialogue box and forgets lines still waiting."),

  // Debug
  fn("Debug", "show_debug", [p("text", "any")], "nothing",
    "Shows text in the corner of the game until it is changed. show_debug(None) hides it."),
];

/**
 * Built-in instance properties, for autocomplete after `self.`. Kept beside
 * the functions so there is one place to look; catalog.test.ts checks each
 * one is really a property of GameObject.
 */
export const PROPERTIES: { name: string; description: string }[] = [
  { name: "x", description: "Position across the room." },
  { name: "y", description: "Position down the room." },
  { name: "xprevious", description: "x at the start of this step." },
  { name: "yprevious", description: "y at the start of this step." },
  { name: "hspeed", description: "Pixels moved right each step (negative is left)." },
  { name: "vspeed", description: "Pixels moved down each step (negative is up)." },
  { name: "speed", description: "Pixels moved each step, in `direction`." },
  { name: "direction", description: "Direction of travel in degrees: 0 right, 90 up." },
  { name: "gravity", description: "Added to the speed each step, in gravity_direction." },
  { name: "gravity_direction", description: "Direction gravity pulls: 270 is down." },
  { name: "friction", description: "Taken off the speed each step. With physics: how much it grips what it touches (0 slides like ice)." },
  { name: "sprite", description: "The name of the sprite drawn, or None." },
  { name: "image_index", description: "Which frame of the sprite is showing." },
  { name: "image_speed", description: "Animation speed: 1 is the sprite's own speed, 2 twice as fast, 0 stopped." },
  { name: "image_xscale", description: "Width multiplier; -1 flips the sprite." },
  { name: "image_yscale", description: "Height multiplier; -1 flips it upside down." },
  { name: "image_angle", description: "Rotation in degrees, counter-clockwise. The collision mask turns with it." },
  { name: "image_alpha", description: "1 is solid, 0 is invisible." },
  { name: "visible", description: "Whether it is drawn." },
  { name: "solid", description: "Whether place_free and move_and_collide treat it as a wall." },
  { name: "ignore_pause", description: "True keeps this instance running while the game is paused (game_pause): a pause menu, a blinking cursor." },
  { name: "drop_through", description: "Steps left of falling through one-way platforms: self.drop_through = 12 when Down is pressed drops off one. Counts down by itself." },
  { name: "physics", description: "True hands it to physics: it falls, bounces, stacks, tips over and rolls, its sprite's mask its shape. Its x, y, image_angle, hspeed and vspeed are still yours to set." },
  { name: "bounce", description: "With physics: how bouncy, 0 (lands dead) to 1 (bounces back as high)." },
  { name: "weight", description: "With physics: how heavy, 1 to start. Heavier things push lighter ones aside, and push() moves them less." },
  { name: "fixed", description: "With physics: True and it never moves — things land on it, bounce off it and hang from it." },
  { name: "spin", description: "With physics: how fast it turns, in degrees a step, counter-clockwise." },
  { name: "push", description: "other.push(dx, dy): shoves a physics instance — its speed changes by (dx, dy), divided by its weight." },
  { name: "depth", description: "Lower depth draws on top." },
  { name: "image_blend", description: 'A colour the sprite is tinted with: "red" makes it reddish; "white" is as drawn.' },
  { name: "blend_mode", description: '"normal", "add" (glowing: fire, lasers, magic), "multiply" (darker) or "screen" (lighter).' },
  { name: "outline", description: 'A coloured outline round the sprite: self.outline = "white"; None takes it off.' },
  { name: "glow", description: 'A soft glow round the sprite: self.glow = "yellow"; None takes it off.' },
  { name: "flash", description: 'self.flash("white", 6): drawn as one solid colour for a few steps — "I was hit".' },
  { name: "alarm", description: "Twelve countdown timers on each instance, alarm[0] to alarm[11]. self.alarm[0] = 60 runs this instance's Alarm 0 event once, 60 steps from now (one second, at 60 steps a second). Set it again inside that event to repeat it. Set it in Create or a collision, not in Step, or it starts over every step and never runs. Reading it gives the steps left, or -1 when it isn't running. Set it to -1 to cancel; 0 runs nothing. Alarms wait while the game is paused." },
  { name: "object_name", description: "The name of this instance's object." },
  { name: "once", description: 'self.once("key", condition): True the first step the condition is true, then not until it has been false. Event sheets\' "Trigger once".' },
];
