"""
GameIDE's Python runtime: GameObject, the engine API students call, and the
one function JavaScript calls every frame.

How the bridge works (read this before changing anything here)
----------------------------------------------------------------

Every instance's built-in properties (x, y, hspeed, sprite, alarm[3], ...)
live in ONE flat array of doubles, `_st`, STRIDE numbers per instance. This
module allocates it; JavaScript gets a view onto the very same bytes in the
WebAssembly heap (bridge.ts, `getBuffer`). So `self.x += 4` here and the
engine's motion code over there are touching the same number, and nothing
is copied across the bridge per frame.

The layout (which index is x, which is hspeed) is not written down in this
file. It is handed in from layout.ts by `_setup`, so the two sides cannot
disagree. If they ever did, `self.x` would read `self.y` and nothing would
fail loudly — keep it that way.

JavaScript calls `_frame()` once per step. Inside it, Python runs Begin
Step, Alarm, Keyboard, Mouse and Step events, then calls back into the
engine (`_js.motion()`) to apply speeds, gravity and friction and to find
collisions, then runs Collision, End Step and Draw events, and returns a
compact JSON string of what JavaScript must do (draw this text, change to
that room) — or None, the common case, when there is nothing.

Collision queries (place_meeting and friends) call into the engine's spatial
hash. They are the only other crossings, and they pass only numbers: the
type name is turned into an index here, so no string crosses per call.

What is never done here: rendering, collision detection, moving things.
Python is the scripting layer only; anything per-pixel or per-pair belongs
in the engine.
"""

import builtins
import difflib
import json
import linecache
import re
import math
import sys
import traceback
from array import array
from types import SimpleNamespace

import _engine as _js  # the Engine's query functions, registered by bridge.ts


# ---------------------------------------------------------------- what was printed

# Everything the game printed this run, for the tutorials' `prints` check
# (checks/checks.ts): "your program printed Hello, world!" is the first thing
# a beginner's lesson can ask. The first and the last 10 000 characters are
# kept — a print in a Step event writes sixty lines a second, and keeping
# only the latest would lose the Create event's "Hello" a few seconds in.
# sys.stdout is wrapped rather than print(), so a print anywhere counts; each
# run's fresh module unwraps the last one's first, or every Play would wrap
# the wrapper again.
_PRINTED_KEEP = 10_000
_printed_head = ""
_printed_tail = ""


class _Tee:
    def __init__(self, real):
        self._real = real

    def write(self, text):
        global _printed_head, _printed_tail
        rest = str(text)
        room = _PRINTED_KEEP - len(_printed_head)
        if room > 0:
            _printed_head += rest[:room]
            rest = rest[room:]
        if rest:
            _printed_tail = (_printed_tail + rest)[-_PRINTED_KEEP:]
        return self._real.write(text)

    def __getattr__(self, name):
        return getattr(self._real, name)


sys.stdout = _Tee(getattr(sys.stdout, "_real", sys.stdout))


def _printed():
    """What the game has printed this run (both ends of it, when it's long)."""
    return _printed_head + _printed_tail

# Every name a student's code can use without importing anything. The test
# suite checks this list against the API catalog (src/catalog/api.ts) both
# ways, so a function cannot be added here without docs, or listed in the
# docs without existing.
__all__ = [
    "GameObject",
    # instances
    "instance_create", "instance_exists", "instance_number", "instance_nearest", "instances",
    # collision
    "place_meeting", "place_free", "instance_place", "collision_point", "tile_at", "tile_set",
    "collision_line", "path_find",
    "physics_gravity", "physics_join", "physics_unjoin", "physics_broken", "physics_ground",
    # input
    "keyboard_check", "keyboard_check_pressed", "keyboard_check_released", "touch_controls",
    "keyboard_typed", "mouse_check", "mouse_check_pressed", "mouse_check_released", "mouse_wheel", "mouse_x", "mouse_y",
    "gamepad_check", "gamepad_check_pressed", "gamepad_check_released", "gamepad_axis", "gamepad_connected",
    # movement
    "move_towards", "point_direction", "point_distance", "move_and_collide",
    # drawing
    "draw_self", "draw_sprite", "draw_text", "draw_rect", "draw_set_color", "draw_set_font",
    "draw_sprite_ext", "draw_line", "draw_circle", "draw_ellipse", "draw_triangle", "draw_rect_gradient",
    "draw_set_halign", "draw_set_valign", "string_width", "string_height", "string_wrap",
    "draw_floor", "floor_point",
    # small maths
    "clamp", "lerp", "approach", "sign", "choose",
    # rooms and the game
    "room_goto", "room_restart", "room_name", "game_restart", "global_vars", "room_width", "room_height",
    "game_pause", "game_paused", "question_ok", "question_waiting",
    # the camera
    "scene_move", "scene_wait", "scene_say", "scene_ask", "scene_camera", "scene_zoom", "scene_fade", "scene_shake",
    "scene_sound", "scene_do", "scene_room", "scene_playing", "scene_skip",
    "scene_bars", "scene_flash", "scene_caption", "scene_sprite", "scene_animate", "scene_face",
    "scene_show", "scene_hide", "scene_tint", "scene_create", "scene_destroy", "dialogue_style",
    "camera_follow", "camera_set", "camera_shake", "camera_zoom", "view_x", "view_y", "view_width", "view_height",
    # sound
    "sound_play", "sound_stop", "sound_playing", "music_play", "music_stop",
    # saving
    "save_set", "save_get", "save_delete", "save_clear", "high_score",
    # multiplayer
    "net_room", "net_me", "net_players", "net_send", "net_shout", "net_messages", "net_away", "net_tell", "net_host",
    "raid_online", "raid_share", "raid_find", "raid_found", "raid_finish", "raid_result", "raid_news", "raid_seen",
    "ally_news", "ally_error", "ally_create", "ally_join", "ally_leave", "ally_ask", "ally_give", "ally_taken", "ally_say",
    # game feel
    "particles", "effect", "weather", "particles_clear", "hit_pause", "lighting", "light", "screen_effect",
    "screen_flash", "screen_fade", "tween", "tween_stop", "ease", "say", "ask", "answer", "dialogue_open", "dialogue_clear",
    "draw_set_alpha",
    # debugging
    "show_debug",
]

# Names in __all__ that are values, not functions. Their values change every
# frame, so they are re-written into the students' namespace each frame
# (`_publish_globals`) — `from x import *` would copy them once and leave
# them stale.
_LIVE_GLOBALS = ("mouse_x", "mouse_y", "room_width", "room_height", "view_x", "view_y", "view_width", "view_height")

mouse_x = 0.0
mouse_y = 0.0
room_width = 0
room_height = 0
view_x = 0.0
view_y = 0.0
view_width = 0
view_height = 0
global_vars = SimpleNamespace()

# ---------------------------------------------------------------- shared state
# All filled in by _setup(). Module globals rather than attributes of some
# object, because property getters run thousands of times a frame and a
# global lookup is the cheapest thing Python has.

_L = None            # the layout, as a namespace (L.F.X, L.STRIDE, ...)
STRIDE = 0
_st = array("d")     # instance state, STRIDE doubles per slot
_dirty = array("i")  # [count, slot, ...]   slots the spatial hash must re-file
_ev = array("i")     # [count, overflowed, kind, a, b, ...]   from the engine
_res = array("i")    # [count, slot, ...]   multi-instance query results
_keys = array("B")   # [held * K, pressed * K, released * K]
_g = array("d")      # mouse, room size, slots in use
_capacity = 0

_objs = []           # slot -> GameObject (or None)
_free = []           # slots free for reuse
_next = 0            # high-water mark of slots handed out
_all = []            # live instances, in creation order (GameMaker's order)
_by_type = []        # type index -> [instances of exactly that type]
_dead = []           # destroyed this frame; their slots are freed at frame end

_types = []          # type index -> SimpleNamespace(name, cls, parent, ...)
_type_index = {}     # object name -> type index
_lower_index = {}    # lower-case object name -> type index (collision events)
_descendants = []    # type index -> [it and every type inheriting from it]
_templates = []      # type index -> array of STRIDE doubles: a new instance
_sprite_index = {}   # sprite name -> index
_sprite_names = []   # index -> sprite name
_sprite_box = {}     # name -> (width, height, origin x, origin y): a portrait is fitted to its box, a bubble sits on a head
_sprite_rate = {}    # name -> (frames a step at image_speed 1, how many frames): a cutscene animates what it moves
_rooms = []          # room definitions from the game

# Event lists: the instances that have a given per-frame event. Built as
# instances are created, so a frame never asks every instance "do you have
# on_step?" — with 300 instances and a handful of objects that has them,
# that matters.
_lists = {}

_cur = None          # the instance whose event is running (for place_meeting(...))
_in_draw = False
_in_gui = False
_draw_depth = 0.0
_draw = []           # draw commands this frame, in the room
_gui = []            # …and on the screen, from Draw GUI events (not moved by the camera)
_draw_list = _draw   # where draw_* functions are writing now
_creation_fns = {}   # (room index, instance index) -> that instance's creation code
_color = 0xFFFFFF
_alpha = 1.0         # draw_set_alpha: how solid draw_* calls draw, 0 to 1
_debug = None
_debug_changed = False
_pending_room = None
_room_now = -1
_room_changed = False
_warned = set()
_warnings = []
_ns = {}             # the namespace student code runs in

# ---------------------------------------------------------------- events

# Events with a fixed name. Anything else starting with on_ must match one
# of the patterns in _classify, or the student gets a warning — a misspelt
# event (on_stepp) would otherwise be a method nobody ever calls, with no
# sign anything is wrong.
_SIMPLE_EVENTS = {
    "on_create", "on_destroy", "on_cleanup",
    "on_begin_step", "on_step", "on_end_step", "on_draw", "on_draw_gui",
    "on_room_start", "on_room_end", "on_game_start",
    "on_animation_end", "on_outside_room", "on_intersect_boundary",
}
_PER_FRAME = ("on_begin_step", "on_step", "on_end_step", "on_draw", "on_draw_gui")
_KEY_KINDS = ("down", "pressed", "released")
_BUTTONS = ("left", "right", "middle")
_EDGES = ("pressed", "released")


def _warn(message):
    """A problem worth telling the student about once, not sixty times a second."""
    if message not in _warned:
        _warned.add(message)
        _warnings.append(message)


def _suggest(word, choices):
    close = difflib.get_close_matches(word, list(choices), n=1)
    return f' Did you mean "{close[0]}"?' if close else ""


def _classify(cls, name, t):
    """
    Files one on_ method of an object's class. Returns False when the name
    is not an event, so the caller can warn.
    """
    h = _types[t].handlers
    if name in _SIMPLE_EVENTS:
        return True
    if name.startswith("on_collision_"):
        target = name[len("on_collision_"):]
        if target not in _lower_index:
            _warn(f'{cls.__name__} has {name}, but there is no object called "{target}".'
                  + _suggest(target, _lower_index))
            return True  # it is an event, just aimed at nothing
        h.collisions[_lower_index[target]] = name
        return True
    if name.startswith("on_key_"):
        rest = name[len("on_key_"):]
        kind, _, key = rest.partition("_")
        if kind in _KEY_KINDS and key in _KEY:
            h.keys.append((_KEY_KINDS.index(kind) * _KEY_COUNT + _KEY[key], name))
            return True
        return False
    if name.startswith("on_global_mouse_"):
        button, _, edge = name[len("on_global_mouse_"):].partition("_")
        if button in _BUTTONS and edge in _EDGES:
            base = _L.G.MOUSE_PRESSED if edge == "pressed" else _L.G.MOUSE_RELEASED
            h.global_mouse.append((base + _BUTTONS.index(button), name))
            return True
        return False
    if name.startswith("on_mouse_"):
        button, _, edge = name[len("on_mouse_"):].partition("_")
        if button in _BUTTONS and edge in _EDGES:
            h.mouse = True
            return True
        return False
    if name.startswith("on_alarm_"):
        n = name[len("on_alarm_"):]
        return n.isdigit() and 0 <= int(n) < _L.ALARM_COUNT
    return False


def _scan_handlers(t):
    cls = _types[t].cls
    h = SimpleNamespace(collisions={}, keys=[], global_mouse=[], mouse=False)
    _types[t].handlers = h
    known = _SIMPLE_EVENTS | {"on_key_down_left", "on_key_pressed_space", "on_alarm_0",
                              "on_mouse_left_pressed", "on_global_mouse_left_pressed"}
    for name in dir(cls):
        if not name.startswith("on_") or not callable(getattr(cls, name, None)):
            continue
        if not _classify(cls, name, t):
            _warn(f"{cls.__name__} has a method called {name}, which is not an event, so it never runs."
                  + _suggest(name, known))


# ---------------------------------------------------------------- GameObject

class GameObject:
    """
    The base of every object's class. Built-in properties (x, y, speed, ...)
    are attached by _setup as properties over the shared state array; a
    student's own attributes (self.lives = 3) are ordinary Python attributes.

    Instances are made with instance_create(), never by calling the class:
    an instance needs a slot in the shared array before it can have an x.
    """

    def __init__(self, *args, **kwargs):
        raise TypeError(
            f'Make a {type(self).__name__} with instance_create(x, y, "{type(self).__name__}"), '
            "not by calling the class.")

    def __repr__(self):
        if not self._alive:
            return f"<{type(self).__name__} (destroyed)>"
        return f"<{type(self).__name__} at ({self.x:g}, {self.y:g})>"

    @property
    def object_name(self):
        return _types[self._t].name

    @property
    def alarm(self):
        return _Alarms(self)

    def destroy(self):
        """Removes this instance, after running its Destroy and Clean Up events."""
        if not self._alive:
            return
        self._alive = False
        b = self._b
        _st[b + _F_ALIVE] = 0.0
        _mark_dirty(self._slot, b)
        _dead.append(self)
        _call(self, "on_destroy")
        _call(self, "on_cleanup")

    def flash(self, color="white", steps=6):
        """Draws this instance as one solid colour for a few steps: the classic "I was hit"."""
        b = self._b
        _st[b + _L.F.FLASH_COLOR] = _parse_color(color, "flash")
        _st[b + _L.F.FLASH] = max(0, int(steps))

    def once(self, key, condition):
        """
        True the first step `condition` is true, then not again until it has
        been false — GDevelop's "Trigger once", which event sheets write as
        `if self.once("a1b2c3", keyboard_check("space")):`. The key keeps one
        row's memory apart from another's; each instance has its own.
        """
        memory = self.__dict__.setdefault("_once", {})
        now = bool(condition)
        before = memory.get(key, False)
        memory[key] = now
        return now and not before

    # The collision helpers as methods, for students who prefer
    # self.place_meeting(...) — the global forms use the running instance.
    def place_meeting(self, x, y, obj):
        return _js_place_meeting(self._slot, x, y, _target_of(obj))

    def place_free(self, x, y):
        return _js_place_free(self._slot, x, y)

    def instance_place(self, x, y, obj):
        return _inst(_js_instance_place(self._slot, x, y, _target_of(obj)))

    def move_and_collide(self, dx, dy, obj=None):
        n = _js_move_and_collide(self._slot, dx, dy, -1 if obj is None else _target_of(obj))
        # Instances it bumped into, and the name of any tile layer — so
        # `if move_and_collide(0, self.vy):` is true when the floor stops it.
        return [_objs[c] if c >= 0 else _tile_layer_names()[-2 - c] for c in (_res[i] for i in range(1, n + 1))]

    def push(self, dx, dy):
        """
        Pushes a physics instance: its speed changes by (dx, dy) pixels per
        step, divided by its weight — so a heavy crate moves less for the
        same shove. A fixed one, or one without physics, doesn't move.
        """
        b = self._b
        if not _st[b + _L.F.PHYSICS] or _st[b + _L.F.FIXED]:
            return
        w = _st[b + _L.F.WEIGHT] or 1.0
        self.hspeed += _num(dx, "push", "dx") / w
        self.vspeed += _num(dy, "push", "dy") / w

    def move_towards(self, x, y, speed):
        self.direction = point_direction(self.x, self.y, x, y)
        self.speed = speed

    def draw_self(self):
        if _check_draw("draw_self"):
            _st[self._b + _F_DRAWN] = 1.0


class _Alarms:
    """self.alarm — indexable, backed by the shared array."""

    __slots__ = ("_b",)

    def __init__(self, inst):
        self._b = inst._b + _L.F.ALARM0

    def _check(self, i):
        if not isinstance(i, int) or not 0 <= i < _L.ALARM_COUNT:
            raise IndexError(f"alarm numbers go from 0 to {_L.ALARM_COUNT - 1}, not {i!r}")

    def __getitem__(self, i):
        self._check(i)
        return _st[self._b + i]

    def __setitem__(self, i, steps):
        self._check(i)
        _st[self._b + i] = steps

    def __len__(self):
        return _L.ALARM_COUNT


def _mark_dirty(slot, b):
    """Queue a slot for the spatial hash. See `dirty` in layout.ts."""
    if not _st[b + _F_DIRTY]:
        _st[b + _F_DIRTY] = 1.0
        n = _dirty[0] + 1
        _dirty[0] = n
        _dirty[n] = slot


def _install_properties():
    """Attaches the built-in properties to GameObject, using the layout from JS."""
    F = _L.F

    def plain(i):
        def get(self):
            return _st[self._b + i]

        def set_(self, v):
            _st[self._b + i] = v
        return property(get, set_)

    def boxy(i):
        # Moving, rescaling or changing sprite changes the collision box,
        # so the spatial hash must hear about it before the next query.
        def get(self):
            return _st[self._b + i]

        def set_(self, v):
            b = self._b
            _st[b + i] = v
            if not _st[b + _F_DIRTY]:
                _mark_dirty(self._slot, b)
        return property(get, set_)

    def flag(i):
        def get(self):
            return _st[self._b + i] != 0

        def set_(self, v):
            _st[self._b + i] = 1.0 if v else 0.0
        return property(get, set_)

    # hspeed/vspeed and speed/direction describe the same motion two ways;
    # setting either pair recalculates the other, as in GameMaker.
    def set_polar(b):
        h = _st[b + F.HSPEED]
        v = _st[b + F.VSPEED]
        _st[b + F.SPEED] = math.hypot(h, v)
        if h or v:
            _st[b + F.DIRECTION] = math.degrees(math.atan2(-v, h)) % 360

    def set_cartesian(b):
        s = _st[b + F.SPEED]
        d = math.radians(_st[b + F.DIRECTION])
        h = math.cos(d) * s
        v = -math.sin(d) * s
        # cos(90°) is 6e-17, not 0. A student who sets direction = 90 and
        # prints hspeed should see 0.
        _st[b + F.HSPEED] = 0.0 if abs(h) < 1e-9 else h
        _st[b + F.VSPEED] = 0.0 if abs(v) < 1e-9 else v

    def cartesian(i):
        def get(self):
            return _st[self._b + i]

        def set_(self, v):
            b = self._b
            _st[b + i] = v
            set_polar(b)
        return property(get, set_)

    def polar(i):
        def get(self):
            return _st[self._b + i]

        def set_(self, v):
            b = self._b
            _st[b + i] = v
            set_cartesian(b)
        return property(get, set_)

    def sprite_get(self):
        i = int(_st[self._b + F.SPRITE])
        return _sprite_names[i] if i >= 0 else None

    def sprite_set(self, name):
        _st[self._b + F.SPRITE] = _sprite_of(name)
        _mark_dirty(self._slot, self._b)

    def blend_get(self):
        return "#%06x" % int(_st[self._b + F.TINT])

    def blend_set(self, color):
        _st[self._b + F.TINT] = _parse_color(color, "image_blend")

    def mode_get(self):
        return _L.BLEND_MODES[int(_st[self._b + F.BLEND])]

    def mode_set(self, mode):
        if mode not in _L.BLEND_MODES:
            raise ValueError(f"blend_mode is one of {', '.join(repr(m) for m in _L.BLEND_MODES)}, not {mode!r}."
                             + _suggest(str(mode), _L.BLEND_MODES))
        _st[self._b + F.BLEND] = _L.BLEND_MODES.index(mode)

    def edge(kind, name):
        # outline and glow are one setting, two looks: setting one replaces the other.
        def get(self):
            b = self._b
            return "#%06x" % int(_st[b + F.OUTLINE_COLOR]) if _st[b + F.OUTLINE] == kind else None

        def set_(self, color):
            b = self._b
            if color is None:
                if _st[b + F.OUTLINE] == kind:
                    _st[b + F.OUTLINE] = 0.0
                return
            _st[b + F.OUTLINE_COLOR] = _parse_color(color, name)
            _st[b + F.OUTLINE] = kind
        return property(get, set_)

    def physics_get(self):
        return _st[self._b + F.PHYSICS] != 0

    def physics_set(self, on):
        b = self._b
        if on and not _st[b + F.PHYSICS] and _st[b + F.FRICTION] == 0:
            # friction is a physics body's grip on what it touches. None at
            # all and a crate slides off every slope like ice, so turning
            # physics on gives it some; set friction after to change it.
            _st[b + F.FRICTION] = 0.3
        _st[b + F.PHYSICS] = 1.0 if on else 0.0

    def weight_get(self):
        return _st[self._b + F.WEIGHT]

    def weight_set(self, w):
        w = _num(w, "weight", "weight")
        if w <= 0:
            raise ValueError(f"weight must be more than 0 (1 is usual, 5 is heavy), not {w!r}.")
        _st[self._b + F.WEIGHT] = w

    props = {
        "x": boxy(F.X), "y": boxy(F.Y),
        "xprevious": plain(F.XPREV), "yprevious": plain(F.YPREV),
        "hspeed": cartesian(F.HSPEED), "vspeed": cartesian(F.VSPEED),
        "speed": polar(F.SPEED), "direction": polar(F.DIRECTION),
        "gravity": plain(F.GRAVITY), "gravity_direction": plain(F.GRAVITY_DIR),
        "friction": plain(F.FRICTION),
        "sprite": property(sprite_get, sprite_set),
        "image_index": plain(F.IMAGE_INDEX), "image_speed": plain(F.IMAGE_SPEED),
        "image_xscale": boxy(F.XSCALE), "image_yscale": boxy(F.YSCALE),
        "image_angle": plain(F.ANGLE), "image_alpha": plain(F.ALPHA),
        "visible": flag(F.VISIBLE), "solid": flag(F.SOLID), "drop_through": plain(F.DROP),
        "ignore_pause": flag(F.UNPAUSED),
        "depth": plain(F.DEPTH),
        "image_blend": property(blend_get, blend_set), "blend_mode": property(mode_get, mode_set),
        "outline": edge(1, "outline"), "glow": edge(2, "glow"),
        "physics": property(physics_get, physics_set), "bounce": plain(F.BOUNCE),
        "weight": property(weight_get, weight_set), "fixed": flag(F.FIXED), "spin": plain(F.SPIN),
    }
    for name, prop in props.items():
        setattr(GameObject, name, prop)
    global _BUILTIN_PROPS
    _BUILTIN_PROPS = tuple(props) + ("object_name", "alarm")


_BUILTIN_PROPS = ()
_ghosts = {}


def _ghost(cls):
    """
    The class a destroyed instance becomes once its slot is handed to someone
    else. Its built-in properties become plain attributes holding their last
    values, so code that kept a reference — `instance_create(e.x, e.y,
    "Explosion")` a frame after `e.destroy()` — reads where it really was,
    instead of the position of whatever new instance now owns the slot.
    """
    g = _ghosts.get(cls)
    if g is None:
        body = {name: None for name in _BUILTIN_PROPS}
        body["destroy"] = lambda self: None
        body["__repr__"] = lambda self: f"<{cls.__name__} (destroyed)>"
        g = type(cls.__name__, (cls,), body)
        _ghosts[cls] = g
    return g


# Field indices the hottest paths use, copied out of _L for speed.
_F_ALIVE = _F_DIRTY = _F_DRAWN = 0

# ---------------------------------------------------------------- names -> indices

_KEY = {}
_KEY_COUNT = 0
_COLORS = {
    "aqua": 0x00FFFF, "black": 0x000000, "blue": 0x0000FF, "dkgray": 0x404040,
    "fuchsia": 0xFF00FF, "gray": 0x808080, "green": 0x008000, "lime": 0x00FF00,
    "ltgray": 0xC0C0C0, "maroon": 0x800000, "navy": 0x000080, "olive": 0x808000,
    "orange": 0xFFA040, "purple": 0x800080, "red": 0xFF0000, "silver": 0xC0C0C0,
    "teal": 0x008080, "white": 0xFFFFFF, "yellow": 0xFFFF00,
    # Beyond GameMaker's list: colours effects and glows reach for.
    "cyan": 0x00FFFF, "magenta": 0xFF00FF, "pink": 0xFF8FB1, "gold": 0xFFD166, "brown": 0x8B5A2B,
}


def _tile_layer_names():
    """This room's tile layers, by name, in the order the engine numbers them."""
    if _room_now < 0:
        return []
    return [l["name"] for l in _rooms[_room_now].get("tileLayers", [])]


def _target_of(obj):
    """
    What a collision check is aimed at: an object (its type index), or a
    tile layer of this room by name (as -2 - its number, the engine's code
    for "that layer's solid tiles"). Objects win if a name is both.
    """
    if isinstance(obj, str) and obj not in _type_index:
        layers = _tile_layer_names()
        if obj in layers:
            return -2 - layers.index(obj)
        raise NameError(f'There is no object or tile layer called "{obj}".'
                        + _suggest(obj, list(_type_index) + layers))
    return _type_of(obj)


def _type_of(obj):
    """An object name (or class) as its type index, with a helpful error."""
    if isinstance(obj, str):
        t = _type_index.get(obj)
        if t is None:
            raise NameError(f'There is no object called "{obj}".' + _suggest(obj, _type_index))
        return t
    if isinstance(obj, type) and issubclass(obj, GameObject):
        return _type_of(obj.__name__)
    raise TypeError(f'Name an object with a string, like "Wall" — not {obj!r}.')


def _sprite_of(name):
    if name is None:
        return -1
    i = _sprite_index.get(name)
    if i is None:
        raise NameError(f'There is no sprite called "{name}".' + _suggest(str(name), _sprite_index))
    return i


def _key_code(key):
    c = _KEY.get(key)
    if c is None:
        c = _KEY.get(str(key).lower())
        if c is None:
            raise ValueError(f'"{key}" is not a key GameIDE knows.' + _suggest(str(key).lower(), _KEY)
                             + ' Keys are named like "left", "space", "a", "1".')
    return c


def _button(button):
    try:
        return _BUTTONS.index(button)
    except ValueError:
        raise ValueError(f'Mouse buttons are "left", "right" or "middle", not {button!r}.') from None


def _inst(slot):
    return _objs[slot] if slot >= 0 else None


def _me(fn):
    """The instance whose event is running, for the global collision functions."""
    if _cur is None:
        raise RuntimeError(f"{fn}() needs an instance — call it from inside an event like on_step.")
    return _cur


# ---------------------------------------------------------------- the public API

def instance_create(x, y, obj):
    """Makes a new instance at (x, y) and runs its Create event straight away."""
    return _create(_type_of(obj), x, y)


def instance_exists(obj):
    if isinstance(obj, GameObject):
        return obj._alive
    return instance_number(obj) > 0


def instance_number(obj):
    n = 0
    for t in _descendants[_type_of(obj)]:
        for o in _by_type[t]:
            if o._alive:
                n += 1
    return n


def instance_nearest(x, y, obj):
    me = _cur._slot if _cur is not None else -1
    return _inst(_js_instance_nearest(x, y, _type_of(obj), me))


def instances(obj):
    out = []
    for t in _descendants[_type_of(obj)]:
        out.extend(o for o in _by_type[t] if o._alive)
    return out


def place_meeting(x, y, obj):
    return _me("place_meeting").place_meeting(x, y, obj)


def place_free(x, y):
    return _me("place_free").place_free(x, y)


def instance_place(x, y, obj):
    return _me("instance_place").instance_place(x, y, obj)


def collision_point(x, y, obj):
    return _inst(_js_collision_point(x, y, _type_of(obj)))


def move_and_collide(dx, dy, obj=None):
    return _me("move_and_collide").move_and_collide(dx, dy, obj)


def collision_line(x1, y1, x2, y2, obj=None):
    """The first instance (or tile layer's name) the line touches, nearest (x1, y1); None for a clear line."""
    me = _cur._slot if _cur is not None else -1
    c = _js.collision_line(x1, y1, x2, y2, -1 if obj is None else _target_of(obj), me)
    if c >= 0:
        return _objs[c]
    if c <= -2:
        return _tile_layer_names()[-2 - c]
    return None


def path_find(x1, y1, x2, y2, cell=16):
    """The points of a way round everything solid, from (x1, y1) to (x2, y2) — or [] when there is none."""
    cell = _num(cell, "path_find", "cell")
    if cell < 2:
        raise ValueError("path_find: cell is the size of the grid's squares in pixels, 2 or more (16 is usual).")
    me = _cur._slot if _cur is not None else -1
    return [tuple(p) for p in json.loads(_js.path_find(x1, y1, x2, y2, cell, me))]


def move_towards(x, y, speed):
    _me("move_towards").move_towards(x, y, speed)


# ---------------------------------------------------------------- physics (engine/physics.ts)

_JOINTS = ("hinge", "rope", "weld", "spring", "shock")


def physics_gravity(x, y):
    """Which way, and how hard, physics pulls everything: pixels per step per step (0, 0.3 to start)."""
    _js.physics_gravity(_num(x, "physics_gravity", "x"), _num(y, "physics_gravity", "y"))


def physics_join(a, b=None, kind="hinge", x=None, y=None, strength=None):
    """
    Joins two physics instances (or `a` to the room itself, when b is None)
    and gives back the joint, for physics_unjoin:
      "hinge"   pinned at (x, y), free to turn: a wheel, a door, a pendulum
      "weld"    pinned at (x, y), held at the angle they are now: one thing
      "shock"   a is a wheel on b, free to turn, on a spring that soaks up bumps
      "rope"    a's middle tied to (x, y) on b, never further than now apart
      "spring"  like a rope that pulls back, and pushes back too
    (x, y) is in the room. A hinge, weld or shock is at a's origin if it's left out,
    a rope or spring at b's (or a's own place, for the room).
    strength is the hardest pull it takes in one step before it breaks, counted
    as push() counts (weight times speed); left out, it never breaks.
    """
    if kind not in _JOINTS:
        raise ValueError(f"physics_join: kind is one of {', '.join(repr(k) for k in _JOINTS)}, not {kind!r}."
                         + _suggest(str(kind), _JOINTS))
    for name, inst in (("a", a), ("b", b)):
        if inst is None and name == "b":
            continue
        if not isinstance(inst, GameObject) or not inst._alive:
            raise TypeError(f"physics_join: {name} is an instance (like self or other), not {inst!r}.")
        if not inst.physics:
            raise ValueError(f"physics_join: {inst!r} needs self.physics = True before it can be joined.")
        if inst.sprite is None:
            raise ValueError(f"physics_join: {inst!r} has no sprite, so physics has no shape for it.")
    if b is a:
        raise ValueError("physics_join: an instance can't be joined to itself.")
    has_point = x is not None or y is not None
    if has_point and (x is None or y is None):
        raise ValueError("physics_join: give both x and y, or neither.")
    if strength is not None and _num(strength, "physics_join", "strength") <= 0:
        raise ValueError("physics_join: strength is more than 0. Leave it out for a joint that never breaks.")
    j = _js.physics_join(a._slot, -1 if b is None else b._slot, kind,
                         _num(x, "physics_join", "x") if has_point else 0.0,
                         _num(y, "physics_join", "y") if has_point else 0.0, has_point,
                         0.0 if strength is None else float(strength))
    return j or None


def physics_unjoin(joint):
    """Ends a joint physics_join made. One already ended (an instance in it was destroyed) is no matter."""
    if joint is not None:
        _js.physics_unjoin(int(joint))


def physics_broken():
    """The joints that broke in the last step, each a number physics_join gave back (see its strength)."""
    ids = str(_js.physics_broken())
    return [int(i) for i in ids.split(",")] if ids else []


def physics_ground(points, friction=0.5):
    """
    Sloping ground: a line through these (x, y) points that physics things
    rest on and roll along. It can't be seen, so draw your own over it, and
    it's gone when the room changes.
    """
    flat = []
    try:
        for px, py in points:
            flat += [float(_num(px, "physics_ground", "x")), float(_num(py, "physics_ground", "y"))]
    except (TypeError, ValueError) as err:
        raise ValueError("physics_ground: points is a list of (x, y) pairs, like [(0, 300), (200, 260)].") from err
    if len(flat) < 4:
        raise ValueError("physics_ground: a line of ground needs at least two points.")
    _js.physics_ground(json.dumps(flat), _num(friction, "physics_ground", "friction"))


def point_direction(x1, y1, x2, y2):
    """Degrees from (x1, y1) to (x2, y2): 0 is right, 90 is up."""
    return math.degrees(math.atan2(y1 - y2, x2 - x1)) % 360


def point_distance(x1, y1, x2, y2):
    return math.hypot(x2 - x1, y2 - y1)


def keyboard_check(key):
    return _keys[_key_code(key)] == 1


def keyboard_check_pressed(key):
    return _keys[_KEY_COUNT + _key_code(key)] == 1


def keyboard_check_released(key):
    return _keys[2 * _KEY_COUNT + _key_code(key)] == 1


_touch = False      # what touch_controls() last asked for, until it is sent: a dict, None to hide, or False for nothing new


def touch_controls(show=True, buttons=("space", "x"), always=False):
    """
    On-screen controls for a touchscreen: arrows on the left (the arrow keys)
    and a button for each key in `buttons` on the right. Pressing one is
    holding that key, so the game's keyboard_check code works unchanged.
    Shown only on a touchscreen, unless always=True. show=False hides them.
    """
    global _touch
    if not show:
        _touch = None
        return
    keys = [buttons] if isinstance(buttons, str) else list(buttons)
    if len(keys) > 4:
        raise ValueError("touch_controls: up to 4 buttons fit on the screen.")
    for k in keys:
        _key_code(k)
    _touch = {"buttons": [str(k).lower() for k in keys], "always": bool(always)}


def mouse_check(button="left"):
    return _g[_L.G.MOUSE_DOWN + _button(button)] == 1


def mouse_check_pressed(button="left"):
    return _g[_L.G.MOUSE_PRESSED + _button(button)] == 1


def mouse_check_released(button="left"):
    return _g[_L.G.MOUSE_RELEASED + _button(button)] == 1


def keyboard_typed():
    """The keys pressed this step, in the order they were pressed: a list of key names
    like ["h", "i", "space"], empty if none. Holding a key down repeats it, as typing
    does. For typing words: keyboard_check_pressed can't tell which of two letters
    pressed in the same step came first."""
    n = int(_g[_L.G.TYPED_COUNT])
    return [_L.KEY_NAMES[int(_g[_L.G.TYPED + i])] for i in range(n)]


def mouse_wheel():
    """How far the mouse wheel turned this step, in notches: up (away from you) is
    positive, down negative, 0 if it didn't turn. A trackpad's scroll counts too."""
    return int(_g[_L.G.WHEEL])


def _check_draw(fn):
    # Drawing outside a Draw event does nothing in GameMaker either, but
    # there it is silent, and "my text doesn't show" is an afternoon lost.
    if not _in_draw:
        _warn(f"{fn}() only draws inside an on_draw or on_draw_gui event.")
        return False
    return True


def draw_self():
    if _check_draw("draw_self"):
        _me("draw_self").draw_self()


def draw_sprite(sprite, frame, x, y):
    if _check_draw("draw_sprite"):
        _draw_list.append(["sprite", _draw_depth, _sprite_of(sprite), frame, x, y, _alpha])


def draw_text(x, y, text, width=None):
    """Writes text at (x, y). With a width, long lines are broken between words to fit it."""
    if _check_draw("draw_text"):
        text = str(text) if width is None else string_wrap(text, width)
        _draw_list.append(["text", _draw_depth, x, y, text, _color, _font, _font_size, _alpha, _halign, _valign])


def draw_sprite_ext(sprite, frame, x, y, xscale=1, yscale=1, angle=0, color="white", alpha=1):
    """A frame of a sprite, scaled, turned (degrees, anticlockwise), tinted and faded."""
    if _check_draw("draw_sprite_ext"):
        _draw_list.append(["sprite", _draw_depth, _sprite_of(sprite), frame, x, y,
                           _alpha * max(0.0, min(1.0, _num(alpha, "draw_sprite_ext", "alpha"))),
                           _num(xscale, "draw_sprite_ext", "xscale"), _num(yscale, "draw_sprite_ext", "yscale"),
                           _num(angle, "draw_sprite_ext", "angle"), _parse_color(color, "draw_sprite_ext")])


def draw_line(x1, y1, x2, y2, width=1):
    if _check_draw("draw_line"):
        _draw_list.append(["line", _draw_depth, x1, y1, x2, y2, _color, max(0.0, _num(width, "draw_line", "width")), _alpha])


def draw_circle(x, y, r, outline=False):
    if _check_draw("draw_circle"):
        _draw_list.append(["circle", _draw_depth, x, y, abs(_num(r, "draw_circle", "r")), _color, 1 if outline else 0, _alpha])


def draw_ellipse(x1, y1, x2, y2, outline=False):
    if _check_draw("draw_ellipse"):
        _draw_list.append(["ellipse", _draw_depth, x1, y1, x2, y2, _color, 1 if outline else 0, _alpha])


def draw_triangle(x1, y1, x2, y2, x3, y3, outline=False):
    if _check_draw("draw_triangle"):
        _draw_list.append(["tri", _draw_depth, x1, y1, x2, y2, x3, y3, _color, 1 if outline else 0, _alpha])


def draw_rect_gradient(x1, y1, x2, y2, color1, color2, vertical=True):
    """A rectangle shading from color1 to color2: top to bottom, or left to right with vertical=False."""
    if _check_draw("draw_rect_gradient"):
        _draw_list.append(["grad", _draw_depth, x1, y1, x2, y2, _parse_color(color1, "draw_rect_gradient"),
                           _parse_color(color2, "draw_rect_gradient"), 1 if vertical else 0, _alpha])


_halign = "left"
_valign = "top"


# The camera of the last draw_floor, for floor_point: x, y, forward x, forward y,
# height, horizon, focal, the layer's left and top, and the view's width.
_floor_camera = None


def draw_floor(sprite, frame, x, y, angle, height=32, horizon=120, focal=320, outside="black"):
    """A picture laid flat and seen from just above it, like the road in an old kart racer."""
    global _floor_camera
    if not _check_draw("draw_floor"):
        return
    fn = "draw_floor"
    x, y, angle = _num(x, fn, "x"), _num(y, fn, "y"), _num(angle, fn, "angle")
    height, horizon, focal = _num(height, fn, "height"), _num(horizon, fn, "horizon"), _num(focal, fn, "focal")
    if height <= 0 or focal <= 0:
        raise ValueError(f"draw_floor wants a height and a focal above 0, not height={height}, focal={focal}: the camera has to be above the floor.")
    a = math.radians(angle)
    left, top = (0, 0) if _in_gui else (view_x, view_y)
    _floor_camera = (x, y, math.cos(a), -math.sin(a), height, horizon, focal, left, top, view_width or room_width)
    _draw_list.append(["floor", _draw_depth, _sprite_of(sprite), frame, x, y, angle, height, horizon, focal, _parse_color(outside, fn)])


def floor_point(x, y):
    """Where (x, y) on the last draw_floor's picture is on screen: (screen x, screen y, scale),
    or None if it's behind the camera. Scale is how many screen pixels one picture pixel
    covers there, so a sprite drawn at that scale sits on the floor at the right size."""
    if _floor_camera is None:
        raise ValueError("floor_point needs a draw_floor first: it answers for the floor drawn last.")
    cx, cy, fx, fy, height, horizon, focal, left, top, w = _floor_camera
    dx, dy = _num(x, "floor_point", "x") - cx, _num(y, "floor_point", "y") - cy
    dist = dx * fx + dy * fy
    if dist < 1:
        return None
    side = dx * -fy + dy * fx
    scale = focal / dist
    # See FLOOR_FRAGMENT in engine/render/feel.ts: the same sum, the other way round.
    return (left + w / 2 + side * scale, top + horizon + height * scale, scale)


def draw_set_halign(align):
    """Where draw_text's x is: "left" (the default), "center" or "right" of the text."""
    global _halign
    _halign = _named(align, ("left", "center", "right"), "draw_set_halign", "a way to line text up")


def draw_set_valign(align):
    """Where draw_text's y is: "top" (the default), "middle" or "bottom" of the text."""
    global _valign
    _valign = _named(align, ("top", "middle", "bottom"), "draw_set_valign", "a way to line text up")


def string_width(text):
    """How wide draw_text would draw this, in pixels, in the font set now."""
    return _js.text_size(str(text), _font, _font_size, 0)


def string_height(text):
    """How tall draw_text would draw this, in pixels, in the font set now (more lines, taller)."""
    return _js.text_size(str(text), _font, _font_size, 1)


# Wrapped text, by what it was wrapped with. Measuring is a call out to the
# page's fonts per word, and a story's page is drawn sixty times a second.
_wrapped = {}


def string_wrap(text, width):
    """The text with line breaks put between words, so no line is wider than width in the font set now.
    Type it out with string_wrap(text, w)[:n]: wrapping only what is typed so far moves words between lines as they appear."""
    width = _num(width, "string_wrap", "width")
    text = str(text)
    key = (text, _font, _font_size, width)
    got = _wrapped.get(key)
    if got is None:
        lines = []
        for para in text.split("\n"):
            line = ""
            for word in para.split(" "):
                longer = f"{line} {word}" if line else word
                # A word wider than the whole width keeps a line to itself, unbroken.
                if line and string_width(longer) > width:
                    lines.append(line)
                    line = word
                else:
                    line = longer
            lines.append(line)
        got = "\n".join(lines)
        if len(_wrapped) > 400:
            _wrapped.clear()
        _wrapped[key] = got
    return got


# ---------------------------------------------------------------- small maths

def clamp(value, low, high):
    """value, kept between low and high."""
    return max(low, min(high, value))


def lerp(a, b, t):
    """The point t of the way from a to b: lerp(0, 100, 0.25) is 25."""
    return a + (b - a) * t


def approach(value, target, step):
    """value moved towards target by at most step, never past it: smooth speeding up and slowing down."""
    step = abs(step)
    return min(value + step, target) if value < target else max(value - step, target)


def sign(value):
    """1 for a positive number, -1 for a negative one, 0 for 0."""
    return (value > 0) - (value < 0)


def choose(options):
    """One of a list, picked at random: choose(["red", "green", "blue"])."""
    import random
    options = list(options)
    if not options:
        raise ValueError("choose needs a list with something in it.")
    return random.choice(options)


_font = -1        # index into the game's fonts, or -1 for the built-in one
_font_size = 16
_font_index = {}  # name -> index, from the game's fonts


def draw_set_font(font=None, size=16):
    """Sets the font for draw_text from now on: one from the Fonts folder (None: the built-in one), and its size."""
    global _font, _font_size
    if font is None:
        _font = -1
    elif font in _font_index:
        _font = _font_index[font]
    else:
        known = ", ".join(sorted(_font_index)) or "none yet — add one in the Fonts folder"
        raise NameError(f"There is no font called {font!r}. Fonts: {known}.")
    if not isinstance(size, (int, float)) or size <= 0:
        raise ValueError(f"A font size is a number above 0, like 16, not {size!r}.")
    _font_size = float(size)


def draw_rect(x1, y1, x2, y2, outline=False):
    if _check_draw("draw_rect"):
        _draw_list.append(["rect", _draw_depth, x1, y1, x2, y2, _color, 1 if outline else 0, _alpha])


def _parse_color(color, fn="draw_set_color"):
    """A colour as 0xRRGGBB: a name ("red"), "#rrggbb", an (r, g, b) tuple, or a number."""
    if isinstance(color, str):
        c = color.strip().lower()
        if c.startswith("#") and len(c) == 7:
            try:
                return int(c[1:], 16)
            except ValueError:
                pass
        if c in _COLORS:
            return _COLORS[c]
        raise ValueError(f'"{color}" is not a colour GameIDE knows.' + _suggest(c, _COLORS)
                         + ' Use a name like "red", or "#ff8800".')
    if isinstance(color, tuple) and len(color) == 3:
        r, g, b = (max(0, min(255, int(v))) for v in color)
        return (r << 16) | (g << 8) | b
    if isinstance(color, int) and not isinstance(color, bool):
        return color & 0xFFFFFF
    raise TypeError(f"{fn} wants a colour: a name, \"#rrggbb\" or (r, g, b), not {color!r}")


def draw_set_color(color):
    """A colour name ("red"), "#rrggbb", an (r, g, b) tuple, or 0xRRGGBB."""
    global _color
    _color = _parse_color(color)


def draw_set_alpha(alpha):
    """How solid draw_* calls draw from now on in this event: 1 solid, 0.5 see-through, 0 invisible."""
    global _alpha
    if not isinstance(alpha, (int, float)) or isinstance(alpha, bool):
        raise TypeError(f"draw_set_alpha wants a number from 0 to 1, not {alpha!r}.")
    _alpha = max(0.0, min(1.0, float(alpha)))


# ---------------------------------------------------------------- game feel
# Particles, weather, lighting, screen effects and hit-pause are the engine's
# (engine/effects.ts): per-particle work belongs there. Python only checks
# what the student asked for — in words, at their line — and sends it on with
# the step's commands (`fx`, `lights`). Tweens, dialogue and fades are plain
# Python: a value or two a step, drawn with the ordinary draw commands.

_fx = []             # orders for effects.ts this step
_lights = []         # light() calls this step; none sent is none shining


def _num(v, fn, name):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise TypeError(f"{fn}: {name} should be a number, not {v!r}.")
    return float(v)


def _named(value, names, fn, what):
    if value not in names:
        raise ValueError(f"{fn}: {value!r} isn't {what} GameIDE knows. Try one of: {', '.join(names)}."
                         + _suggest(str(value), names))
    return value


def particles(x, y, count=12, color="white", speed=3, size=3, life=30, gravity=0, spread=360, direction=90,
              shape="square", depth=-1000):
    """A burst of particles at (x, y). color can be a list: each particle picks one."""
    # A list is several colours, one picked per particle; anything else (a tuple included) is one colour.
    colors = [_parse_color(c, "particles") for c in color] if isinstance(color, list) else _parse_color(color, "particles")
    _named(shape, ("square", "circle"), "particles", "a shape")
    _fx.append(["burst", {
        "x": _num(x, "particles", "x"), "y": _num(y, "particles", "y"),
        "count": max(0, min(500, int(_num(count, "particles", "count")))), "color": colors,
        "speed": _num(speed, "particles", "speed"), "size": _num(size, "particles", "size"),
        "life": max(1, int(_num(life, "particles", "life"))), "gravity": _num(gravity, "particles", "gravity"),
        "spread": _num(spread, "particles", "spread"), "direction": _num(direction, "particles", "direction"),
        "shape": shape, "depth": _num(depth, "particles", "depth"),
    }])


def effect(kind, x, y, color=None, scale=1):
    """A ready-made effect at (x, y): "explosion", "sparkle", "dust", "smoke", "confetti" or "hit"."""
    _named(kind, _L.EFFECT_NAMES, "effect", "an effect")
    _fx.append(["effect", kind, _num(x, "effect", "x"), _num(y, "effect", "y"),
                None if color is None else _parse_color(color, "effect"), _num(scale, "effect", "scale")])


def weather(kind=None, amount=1):
    """Rain or snow across the screen until changed: "rain", "snow", or None to stop. amount: 1 some, 3 a storm."""
    if kind is not None:
        _named(kind, _L.WEATHER, "weather", "weather")
    _fx.append(["weather", kind, max(0.0, _num(amount, "weather", "amount"))])


def particles_clear():
    """Removes every particle, and stops the weather."""
    _fx.append(["clear"])
    _fx.append(["weather", None, 1])


def hit_pause(steps=4):
    """Freezes the whole game for a few steps — the little stop that makes a hit feel hard."""
    _js.hit_pause(max(0, int(_num(steps, "hit_pause", "steps"))))


def lighting(darkness=0.8, color="black"):
    """Darkens this room (0 = daylight, 1 = pitch black) except where light() shines."""
    _fx.append(["lighting", max(0.0, min(1.0, _num(darkness, "lighting", "darkness"))), _parse_color(color, "lighting")])


def light(x, y, radius=100, color="white", strength=1):
    """A light at (x, y) for this step — call it every step (in Step) to keep it shining."""
    _lights.append([_num(x, "light", "x"), _num(y, "light", "y"), max(1.0, _num(radius, "light", "radius")),
                    _parse_color(color, "light"), max(0.0, min(1.0, _num(strength, "light", "strength")))])


def screen_effect(name=None):
    """A look for the whole screen: "crt", "vignette", "grayscale", "pixelate", "sepia" — or None for none."""
    if name is not None:
        _named(name, _L.SCREEN_EFFECTS, "screen_effect", "a screen effect")
    _fx.append(["screen", name])


# Easings: how a tween gets from start to end. t goes 0 → 1; most give 0 → 1 too,
# back and elastic overshoot on the way.
_C1 = 1.70158
_C3 = _C1 + 1
_C2 = _C1 * 1.525


def _out_bounce(t):
    n, d = 7.5625, 2.75
    if t < 1 / d:
        return n * t * t
    if t < 2 / d:
        t -= 1.5 / d
        return n * t * t + 0.75
    if t < 2.5 / d:
        t -= 2.25 / d
        return n * t * t + 0.9375
    t -= 2.625 / d
    return n * t * t + 0.984375


_EASES = {
    "linear": lambda t: t,
    "in_quad": lambda t: t * t,
    "out_quad": lambda t: 1 - (1 - t) ** 2,
    "in_out_quad": lambda t: 2 * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 2 / 2,
    "in_cubic": lambda t: t ** 3,
    "out_cubic": lambda t: 1 - (1 - t) ** 3,
    "in_out_cubic": lambda t: 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2,
    "in_sine": lambda t: 1 - math.cos(t * math.pi / 2),
    "out_sine": lambda t: math.sin(t * math.pi / 2),
    "in_out_sine": lambda t: -(math.cos(math.pi * t) - 1) / 2,
    "in_back": lambda t: _C3 * t ** 3 - _C1 * t * t,
    "out_back": lambda t: 1 + _C3 * (t - 1) ** 3 + _C1 * (t - 1) ** 2,
    "in_out_back": lambda t: ((2 * t) ** 2 * ((_C2 + 1) * 2 * t - _C2)) / 2 if t < 0.5
    else ((2 * t - 2) ** 2 * ((_C2 + 1) * (t * 2 - 2) + _C2) + 2) / 2,
    "in_bounce": lambda t: 1 - _out_bounce(1 - t),
    "out_bounce": _out_bounce,
    "out_elastic": lambda t: 0.0 if t <= 0 else 1.0 if t >= 1
    else 2 ** (-10 * t) * math.sin((t * 10 - 0.75) * (2 * math.pi / 3)) + 1,
}


def ease(name, t):
    """An easing's value at t (0 to 1): ease("out_bounce", 0.5). The curves tween() moves along."""
    fn = _EASES.get(name)
    if fn is None:
        _named(name, list(_EASES), "ease", "an easing")
    return float(fn(max(0.0, min(1.0, _num(t, "ease", "t")))))


_tweens = {}   # (id(target), prop) -> [target, prop, start, end, steps, done, ease]


def tween(target, prop, to, steps=30, ease="out_quad"):
    """Moves target.prop smoothly to `to` over `steps` steps: tween(self, "y", 100, 30, "out_bounce")."""
    if not isinstance(prop, str):
        raise TypeError(f'tween: the property is named in quotes, like tween(self, "x", 200), not {prop!r}.')
    if ease not in _EASES:
        _named(ease, list(_EASES), "tween", "an easing")
    try:
        start = getattr(target, prop)
    except AttributeError:
        raise AttributeError(f"tween: {target!r} has no {prop!r} to move.") from None
    start = _num(start, "tween", f"{prop} (now {start!r})")
    setattr(target, prop, start)  # a read-only one says so here, at this line, not later
    _tweens[(id(target), prop)] = [target, prop, start, _num(to, "tween", "to"), max(1, int(_num(steps, "tween", "steps"))), 0, _EASES[ease]]


def tween_stop(target, prop=None):
    """Stops target's tweens (or just the one moving prop), leaving it where it got to."""
    for key in [k for k, t in _tweens.items() if t[0] is target and (prop is None or t[1] == prop)]:
        del _tweens[key]


def _step_tweens():
    for key, t in list(_tweens.items()):
        target = t[0]
        if isinstance(target, GameObject) and not target._alive:
            del _tweens[key]
            continue
        t[5] += 1
        k = min(1.0, t[5] / t[4])
        setattr(target, t[1], t[3] if k >= 1 else t[2] + (t[3] - t[2]) * t[6](k))
        if k >= 1:
            del _tweens[key]


# Dialogue: say() queues lines; a box at the bottom of the screen types each
# one out, and Space, Enter or a click shows it all, then goes on. ask()
# queues a question in the same line, so it comes after what was said
# before it: its choices appear under it once it's typed out.
_dialogue = []    # [(name or None, text, choices or None, then or None, picture or None, speaker or None)]
_dlg_chars = 0.0
_dlg_age = 0      # steps the current line has been up: the key that said it doesn't also skip it
_dlg_pick = 0     # the choice lit up
_dlg_mouse = None # where the mouse was: only moving it lights a choice, or a still mouse would fight the keys
_answer = None
_dlg_speed = 1.0  # letters typed a step (dialogue_style)
_dlg_sound = None # played as letters are typed


def _dialogue_picture(picture):
    """A portrait's sprite, checked here so a misspelt one is an error on the student's own line."""
    if picture is not None:
        _sprite_of(picture)
    return picture


def say(text, name=None, picture=None, above=None):
    """Shows text in a box at the bottom of the screen, typed out. Space, Enter or a click goes on.
    picture is a sprite to show beside the words; above is an instance to speak from, in a speech bubble over its head."""
    if above is not None and not isinstance(above, GameObject):
        raise TypeError(f"say's above is an instance to speak from, like above=self, not {above!r}.")
    _dialogue.append((None if name is None else str(name), str(text), None, None, _dialogue_picture(picture), above))


def dialogue_style(speed=1, sound=None):
    """How words get typed out, from now on: speed is letters a step (0.5 is slower, 2 faster), sound plays as they appear."""
    global _dlg_speed, _dlg_sound
    speed = _num(speed, "dialogue_style", "speed")
    if speed <= 0:
        raise ValueError("dialogue_style: speed is above 0: 1 is a letter a step, 0.5 slower, 2 faster.")
    _dlg_speed = speed
    _dlg_sound = None if sound is None else _sound(sound)


def ask(question, choices, name=None, then=None, picture=None):
    """Asks a question in the dialogue box, with choices under it: click or tap one, or pick with the arrow keys
    and Enter, or press its number. answer() is the choice made; then, if given, is a function called with it."""
    if isinstance(choices, str) or not hasattr(choices, "__iter__"):
        raise TypeError(f'ask needs a list of choices, like ["Fight", "Run"], not {choices!r}.')
    choices = [str(c) for c in choices]
    if not 1 <= len(choices) <= 9:
        raise ValueError(f"ask takes 1 to 9 choices, not {len(choices)}: they're picked with the keys 1 to 9.")
    if then is not None and not callable(then):
        raise TypeError(f"ask's then is a function to call with the choice (its name, no brackets), not {then!r}.")
    global _answer
    _answer = None
    _dialogue.append((None if name is None else str(name), str(question), choices, then, _dialogue_picture(picture), None))


def answer():
    """The choice picked for the last ask(), as its text; None while it is still being asked."""
    return _answer


def dialogue_open():
    """True while say() has something on screen: a good time to stop the player moving."""
    return bool(_dialogue)


def dialogue_clear():
    """Closes the dialogue box and forgets lines still waiting."""
    global _dlg_chars, _dlg_age, _dlg_pick, _dlg_mouse, _answer
    _dialogue.clear()
    _dlg_chars = 0.0
    _dlg_age = 0
    _dlg_pick = 0
    _dlg_mouse = None
    _answer = None


def _wrap(text, width):
    out = []
    for para in text.split("\n"):
        line = ""
        for word in para.split(" "):
            if line and len(line) + 1 + len(word) > width:
                out.append(line)
                line = word
            else:
                line = f"{line} {word}" if line else word
        out.append(line)
    return out


_fade = [0.0, 0.0, 0.0, 0, 1, 0]   # value, from, to, steps done, steps, colour
_sflash = [0, 0, 0xFFFFFF]         # steps left, steps, colour


def screen_fade(to=1.0, steps=30, color="black"):
    """Fades the screen to a colour (to=1) or back (to=0) over `steps` steps. Lasts across rooms."""
    _fade[1] = _fade[0]
    _fade[2] = max(0.0, min(1.0, _num(to, "screen_fade", "to")))
    _fade[3] = 0
    _fade[4] = max(1, int(_num(steps, "screen_fade", "steps")))
    _fade[5] = _parse_color(color, "screen_fade")


def screen_flash(color="white", steps=8):
    """Flashes the whole screen a colour, fading out over `steps` steps."""
    _sflash[0] = _sflash[1] = max(1, int(_num(steps, "screen_flash", "steps")))
    _sflash[2] = _parse_color(color, "screen_flash")


def _screen_size():
    """The game window, in Draw GUI's pixels. view_width won't do: it's how much of the
    room shows, which camera_zoom shrinks, and the GUI layer doesn't zoom. Using it put
    a fade in a box in the window's corner, with no error."""
    zoom = _g[_L.G.ZOOM] or 1.0
    return round(_g[_L.G.VIEW_W] * zoom) or room_width, round(_g[_L.G.VIEW_H] * zoom) or room_height


_DLG_PICTURE = 64   # the portrait's box, on the screen
_char_widths = {}


def _char_width(size):
    """How wide a letter of the built-in font is, measured: words were wrapped by a guess
    that was too narrow, and a long line ran off the window's edge, with no error."""
    got = _char_widths.get(size)
    if got is None:
        got = _char_widths[size] = _js.text_size("0" * 20, -1, size, 0) / 20
    return got


_CAPTION_FADE = 15  # steps a caption takes to appear, and to go


def _dlg_layout(name, text, choices, picture, w, h):
    """How wide the words run, and where the box's top is: both its reader and its drawing need them to agree."""
    cols = max(12, int((w - 56 - (_DLG_PICTURE + 12 if picture else 0)) / _char_width(16)))
    top = h - 20 - 24 * len(_wrap(text, cols)) - (26 if name else 12) - (24 * len(choices) + 8 if choices else 0)
    return cols, min(top, h - 12 - _DLG_PICTURE - 20) if picture else top


def _dlg_bubble(who, name, text, w, h, d):
    """The line in a bubble over who's head. In screen pixels, worked out each frame, so it stays there as the camera moves."""
    zoom = _g[_L.G.ZOOM] or 1.0
    cols = max(8, min(28, int((w - 40) / _char_width(16))))
    all_lines = _wrap(text, cols)
    lines = _wrap(text[: int(_dlg_chars)], cols)
    # Sized for the whole line, so it doesn't grow as the letters arrive.
    bw = _char_width(16) * max(len(l) for l in all_lines + [name or ""]) + 20
    bh = 24 * len(all_lines) + (24 if name else 0) + 12
    box = _sprite_box.get(who.sprite, (0, 0, 0, 0))
    size = abs(who.image_yscale)
    cx = (who.x - view_x) * zoom
    head = (who.y - box[3] * size - view_y) * zoom
    feet = (who.y + (box[1] - box[3]) * size - view_y) * zoom
    left = max(6, min(w - bw - 6, cx - bw / 2))
    # No room over the head (someone at the top of the screen): under the feet, or it covers who's talking.
    under = head - 12 - bh < 6
    top = max(6, min(h - bh - 6, feet + 12 if under else head - 12 - bh))
    _gui.append(["rect", d, left, top, left + bw, top + bh, 0x10141F, 0, 0.9])
    _gui.append(["rect", d + 0.1, left, top, left + bw, top + bh, 0xFFFFFF, 1, 0.85])
    tip = max(left + 8, min(left + bw - 8, cx))
    edge, point = (top, top - 9) if under else (top + bh, top + bh + 9)
    _gui.append(["tri", d, tip - 7, edge, tip + 7, edge, tip, point, 0x10141F, 0, 0.9])
    y = top + 6
    if name:
        _gui.append(["text", d - 0.1, left + 10, y, name, 0xFFD166, -1, 16, 1.0])
        y += 24
    if lines:
        _gui.append(["text", d - 0.1, left + 10, y, "\n".join(lines), 0xFFFFFF, -1, 16, 1.0])


def _overlays():
    """After Draw GUI: the dialogue box, then flashes and fades over everything."""
    global _dlg_chars, _dlg_age, _dlg_pick, _dlg_mouse, _answer
    w, h = _screen_size()
    rows = []   # a question's choices: (top, bottom) of each on screen, from the last frame's layout
    if _dialogue:
        name, text, choices, then, picture, speaker = _dialogue[0]
        cols, top = _dlg_layout(name, text, choices, picture, w, h)
        y = top + 10 + (24 if name else 0) + 24 * len(_wrap(text, cols)) + 8
        rows = [(y + 24 * i - 2, y + 24 * i + 22) for i in range(len(choices or ()))]
        typed = _dlg_chars >= len(text)
        click = mouse_check_pressed("left")
        go = _dlg_age > 0 and (keyboard_check_pressed("space") or keyboard_check_pressed("enter") or click)
        picked = None
        if choices and typed and _dlg_age > 0:
            # The mouse is in the room; the box is on the screen, where the view and its zoom put it.
            zoom = _g[_L.G.ZOOM] or 1.0
            mx, my = (mouse_x - view_x) * zoom, (mouse_y - view_y) * zoom
            over = next((i for i, (a, b) in enumerate(rows) if a <= my < b and 12 <= mx < w - 12), None)
            if over is not None and (mx, my) != _dlg_mouse:
                _dlg_pick = over
            _dlg_mouse = (mx, my)
            if keyboard_check_pressed("up"):
                _dlg_pick = (_dlg_pick - 1) % len(choices)
            if keyboard_check_pressed("down"):
                _dlg_pick = (_dlg_pick + 1) % len(choices)
            for i in range(len(choices)):
                if keyboard_check_pressed(str(i + 1)):
                    picked = i
            if click:
                # A click picks the choice under it; anywhere else it does nothing (a tap that missed).
                picked = over if picked is None else picked
            elif picked is None and (keyboard_check_pressed("space") or keyboard_check_pressed("enter")):
                picked = _dlg_pick
        if choices and typed:
            if picked is not None:
                _dialogue.pop(0)
                _dlg_chars = 0.0
                _dlg_age = 0
                _dlg_pick = 0
                _dlg_mouse = None
                _answer = choices[picked]
                if then is not None:
                    then(_answer)
            else:
                _dlg_age += 1
        elif go and not typed:
            _dlg_chars = len(text)
        elif go:
            _dialogue.pop(0)
            _dlg_chars = 0.0
            _dlg_age = 0
        else:
            before = int(_dlg_chars)
            _dlg_chars = min(len(text), _dlg_chars + _dlg_speed)
            _dlg_age += 1
            # Every fourth letter: one a letter, sixty a second, is a buzz.
            if _dlg_sound is not None and int(_dlg_chars) // 4 != before // 4 and text[int(_dlg_chars) - 1:int(_dlg_chars)].strip():
                sound_play(_dlg_sound)
    if _dialogue:
        name, text, choices, then, picture, speaker = _dialogue[0]
        d = -1e6
        typed = _dlg_chars >= len(text)
        # A speaker destroyed mid-line leaves no head to speak from: the words go in the box.
        if speaker is not None and speaker._alive and not choices:
            _dlg_bubble(speaker, name, text, w, h, d)
        else:
            cols, top = _dlg_layout(name, text, choices, picture, w, h)
            lines = _wrap(text[: int(_dlg_chars)], cols)
            all_lines = _wrap(text, cols)
            left = 26 + (_DLG_PICTURE + 12 if picture else 0)
            _gui.append(["rect", d, 12, top, w - 12, h - 12, 0x10141F, 0, 0.9])
            _gui.append(["rect", d + 0.1, 12, top, w - 12, h - 12, 0xFFFFFF, 1, 0.85])
            if picture:
                pw, ph, ox, oy = _sprite_box[picture]
                fit = _DLG_PICTURE / max(pw, ph)
                _gui.append(["sprite", d - 0.1, _sprite_of(picture), 0,
                             20 + (_DLG_PICTURE - pw * fit) / 2 + ox * fit, top + 10 + (_DLG_PICTURE - ph * fit) / 2 + oy * fit, 1.0, fit, fit])
            y = top + 10
            if name:
                _gui.append(["text", d - 0.1, left, y, name, 0xFFD166, -1, 16, 1.0])
                y += 24
            if lines:
                _gui.append(["text", d - 0.1, left, y, "\n".join(lines), 0xFFFFFF, -1, 16, 1.0])
            if choices and typed:
                y += 24 * len(all_lines) + 8
                for i, c in enumerate(choices):
                    lit = i == _dlg_pick
                    if lit:
                        _gui.append(["rect", d + 0.05, 18, y - 2, w - 18, y + 22, 0xFFD166, 0, 0.18])
                    _gui.append(["text", d - 0.1, left, y, f"{i + 1}. {c}", 0xFFD166 if lit else 0xFFFFFF, -1, 16, 1.0])
                    y += 24
            elif typed and (_step_count // 20) % 2 == 0:
                _gui.append(["text", d - 0.1, w - 34, h - 36, "▼", 0xFFD166, -1, 14, 1.0])
    # Letterbox bars go under the words and the Skip button, over the game.
    if _bars[0] != _bars[1]:
        _bars[0] = min(_bars[1], _bars[0] + _bars[2]) if _bars[1] > _bars[0] else max(_bars[1], _bars[0] - _bars[2])
    if _bars[0] > 0:
        bar = round(h * 0.11 * _bars[0])
        _gui.append(["rect", -0.5e6, 0, 0, w, bar, 0x000000, 0, 1.0])
        _gui.append(["rect", -0.5e6, 0, h - bar, w, h, 0x000000, 0, 1.0])
    if _scene_on:
        # A real button: a phone has no Esc key, and tapping the screen only moves the words on.
        left, top, right, bottom = _scene_skip_box()
        _gui.append(["rect", -1e6, left, top, right, bottom, 0x10141F, 0, 0.7])
        _gui.append(["text", -1e6 - 0.1, left + 12, top + 9, "Skip (Esc)", 0xFFFFFF, -1, 14, 0.95])
    if _sflash[0] > 0:
        _gui.append(["rect", -2e6, 0, 0, w, h, _sflash[2], 0, 0.85 * _sflash[0] / _sflash[1]])
        _sflash[0] -= 1
    if _fade[3] < _fade[4]:
        _fade[3] += 1
        _fade[0] = _fade[1] + (_fade[2] - _fade[1]) * (_fade[3] / _fade[4])
    if _fade[0] > 0:
        _gui.append(["rect", -3e6, 0, 0, w, h, _fade[5], 0, _fade[0]])
    # Over the fade: "Three days later..." is usually on black.
    if _scene_now is not None and _scene_now[0] == "caption":
        _, text, steps, color, size, done = _scene_now
        cols = max(8, int((w - 40) / _char_width(size)))
        alpha = max(0.0, min(1.0, done / _CAPTION_FADE, (steps - done) / _CAPTION_FADE))
        _gui.append(["text", -4e6, w / 2, h / 2, "\n".join(_wrap(text, cols)), color, -1, size, alpha, "center", "middle"])


# ---------------------------------------------------------------- cutscenes
# scene_ calls line up steps, played one after another, while the game holds
# still (the same pause as game_pause), so nothing can hurt the player halfway
# through. Plain Python, one step a frame, run first thing in _frame. Moved
# instances are moved here, because a paused engine moves and animates nothing.
# Esc plays the rest instantly, so a skipped scene leaves the game exactly where
# a watched one would. A room change ends a scene: its instances are gone.
_scene = []          # steps not started yet: each [kind, ...]
_scene_now = None    # the step being waited for
_scene_moves = []    # moves under way, some with nothing waiting for them
_scene_changes = []  # an actor's fades, tints and animations under way: tick(0..1) each step, end() when done or skipped
_bars = [0.0, 0.0, 0.05]   # letterbox bars: how far in (0 to 1), where they're going, how far a step
_scene_was_paused = False
_scene_on = False
_scene_camera_moved = False


def _scene_add(step):
    global _scene_on, _scene_was_paused, _scene_camera_moved
    if not _scene_on:
        _scene_on = True
        _scene_was_paused = _g[_L.G.PAUSED] == 1
        _scene_camera_moved = False
        _g[_L.G.PAUSED] = 1.0
    _scene.append(step)


def scene_move(instance, x, y, steps=60, ease="in_out_sine", wait=True):
    """A step: moves an instance to (x, y) over `steps` steps. wait=False lets the next step start with it."""
    if not isinstance(instance, GameObject):
        raise TypeError(f"scene_move wants an instance, like scene_move(self, 300, 200), not {instance!r}.")
    if ease not in _EASES:
        _named(ease, list(_EASES), "scene_move", "an easing")
    _scene_add(["move", instance, _num(x, "scene_move", "x"), _num(y, "scene_move", "y"),
                max(1, int(_num(steps, "scene_move", "steps"))), ease, bool(wait)])


def scene_wait(steps=30):
    """A step: nothing happens for a while. 60 steps is about a second."""
    _scene_add(["wait", max(1, int(_num(steps, "scene_wait", "steps")))])


def scene_say(text, name=None, picture=None, above=None):
    """A step: shows text and waits for Space, Enter or a click. picture is a sprite beside the words; above is an instance to speak from, in a bubble."""
    if above is not None and not isinstance(above, GameObject):
        raise TypeError(f"scene_say's above is an instance to speak from, like above=self, not {above!r}.")
    _scene_add(["say", text, name, _dialogue_picture(picture), above])


def scene_ask(question, choices, name=None, then=None, picture=None):
    """A step: asks a question with choices and waits for one. answer() has it afterwards, or give a then function."""
    if not isinstance(choices, (list, tuple)) or not choices:
        raise TypeError(f'scene_ask wants a list of choices, like ["Yes", "No"], not {choices!r}.')
    _scene_add(["ask", question, list(choices), name, then, _dialogue_picture(picture)])


def scene_camera(x, y, steps=45, ease="in_out_sine"):
    """A step: glides the view until (x, y) is in its middle. When the scene ends it goes back to following what it followed."""
    if ease not in _EASES:
        _named(ease, list(_EASES), "scene_camera", "an easing")
    _scene_add(["camera", _num(x, "scene_camera", "x"), _num(y, "scene_camera", "y"),
                max(1, int(_num(steps, "scene_camera", "steps"))), ease])


def scene_zoom(zoom=1, steps=30):
    """A step: zooms the view (2 is closer, 1 as drawn), and waits until it's there."""
    zoom = _num(zoom, "scene_zoom", "zoom")
    if zoom <= 0:
        raise ValueError("scene_zoom: zoom is above 0: 2 is closer, 0.5 further out, 1 as drawn.")
    _scene_add(["zoom", zoom, max(0, int(_num(steps, "scene_zoom", "steps")))])


def scene_fade(to=1.0, steps=30, color="black"):
    """A step: fades the screen to a colour (to=1) or back from it (to=0), and waits until it's done."""
    _scene_add(["fade", _num(to, "scene_fade", "to"), max(1, int(_num(steps, "scene_fade", "steps"))), color])


def scene_shake(strength=4, steps=15):
    """A step: shakes the view, and goes straight on to the next step."""
    _scene_add(["shake", strength, steps])


def scene_sound(sound):
    """A step: plays a sound, and goes straight on to the next step."""
    _scene_add(["sound", sound])


def scene_do(function):
    """A step: calls a function of yours with no arguments, for anything else: a new sprite, a door opening."""
    if not callable(function):
        raise TypeError(f"scene_do wants a function, like scene_do(open_door), with no () after its name, not {function!r}.")
    _scene_add(["do", function])


def scene_room(room):
    """A step: goes to another room, which ends the scene. Steps after it never run."""
    _scene_add(["room", room])


def scene_bars(on=True, steps=20):
    """A step: slides black movie bars in (or out with on=False), and goes straight on. They always go when the scene ends."""
    steps = max(1, int(_num(steps, "scene_bars", "steps")))
    _scene_add(["bars", 1.0 if on else 0.0, steps])


def scene_flash(color="white", steps=8):
    """A step: flashes the whole screen a colour, and goes straight on."""
    _parse_color(color, "scene_flash")
    _scene_add(["flash", color, max(1, int(_num(steps, "scene_flash", "steps")))])


def scene_caption(text, steps=120, color="white", size=28):
    """A step: words in the middle of the screen, over everything, like "Three days later...". Waits while they show."""
    size = _num(size, "scene_caption", "size")
    if size <= 0:
        raise ValueError("scene_caption: size is above 0: 28 is about right.")
    _scene_add(["caption", str(text), max(1, int(_num(steps, "scene_caption", "steps"))), _parse_color(color, "scene_caption"), size])


def _scene_actor(instance, fn):
    if not isinstance(instance, GameObject):
        raise TypeError(f"{fn} wants an instance, like {fn}(self), not {instance!r}.")
    return instance


def scene_sprite(instance, sprite):
    """A step: changes an instance's sprite, and goes straight on."""
    _sprite_of(sprite)
    _scene_add(["sprite", _scene_actor(instance, "scene_sprite"), sprite])


def scene_animate(instance, steps=60, wait=True):
    """A step: plays an instance's animation on the spot for that many steps. wait=False lets the next step start with it."""
    _scene_add(["animate", _scene_actor(instance, "scene_animate"), max(1, int(_num(steps, "scene_animate", "steps"))), bool(wait)])


def scene_face(instance, target):
    """A step: flips an instance to look "left", "right", or at another instance. Sprites are taken to be drawn facing right."""
    _scene_actor(instance, "scene_face")
    if not isinstance(target, GameObject) and target not in ("left", "right"):
        raise ValueError(f'scene_face looks "left", "right" or at an instance, not {target!r}.')
    _scene_add(["face", instance, target])


def scene_show(instance, steps=0, wait=True):
    """A step: makes a hidden instance appear, fading in over that many steps (0 is at once)."""
    _scene_add(["show", _scene_actor(instance, "scene_show"), max(0, int(_num(steps, "scene_show", "steps"))), bool(wait)])


def scene_hide(instance, steps=0, wait=True):
    """A step: makes an instance disappear, fading out over that many steps (0 is at once). It's still there, unseen."""
    _scene_add(["hide", _scene_actor(instance, "scene_hide"), max(0, int(_num(steps, "scene_hide", "steps"))), bool(wait)])


def scene_tint(instance, color="white", steps=0, wait=True):
    """A step: tints an instance a colour, over that many steps (0 is at once). "white" is the sprite as drawn."""
    _scene_add(["tint", _scene_actor(instance, "scene_tint"), _parse_color(color, "scene_tint"),
                max(0, int(_num(steps, "scene_tint", "steps"))), bool(wait)])


def scene_create(x, y, obj):
    """A step: a new instance appears at (x, y). Unlike the other steps it hands the instance back at once, so
    later steps can use it. It exists from this line, with its Create event run, but stays hidden until its turn."""
    who = instance_create(x, y, obj)
    was = who.visible
    who.visible = False
    _scene_add(["create", who, was])
    return who


def scene_destroy(instance):
    """A step: destroys an instance, and goes straight on."""
    _scene_add(["destroy", _scene_actor(instance, "scene_destroy")])


def scene_playing():
    """Is a cutscene playing?"""
    return _scene_on


def scene_skip():
    """Plays the rest of the scene instantly, as Esc does. Anything it would have moved or changed still happens."""
    global _scene_now
    if not _scene_on:
        return
    for m in _scene_moves:
        if m["who"]._alive:
            m["who"].x, m["who"].y = m["x1"], m["y1"]
    _scene_moves.clear()
    _scene_finish_changes()
    if _scene_now is not None and _scene_now[0] in ("say", "ask"):
        # The box is up already: its line ends here.
        was = _scene_now
        dialogue_clear()
        _scene_now = None
        if was[0] == "ask":
            _scene_answer(was[2], was[4])
    elif _scene_now is not None and _scene_now[0] == "camera":
        _js.camera_set(_scene_now[3], _scene_now[4])
        _scene_now = None
    elif _scene_now is not None and _scene_now[0] == "fade":
        screen_fade(_scene_now[1], 1, _scene_now[3])
        _scene_now = None
    elif _scene_now is not None and _scene_now[0] == "zoom":
        camera_zoom(_scene_now[1], 0)
        _scene_now = None
    else:
        _scene_now = None
    while _scene and _scene_on:
        s = _scene.pop(0)
        k = s[0]
        if k == "move":
            if s[1]._alive:
                s[1].x, s[1].y = s[2], s[3]
        elif k == "ask":
            _scene_answer(s[2], s[4])
        elif k == "camera":
            _scene_look(s[1], s[2], 1, s[4])
            _js.camera_set(_scene_now[3], _scene_now[4])
            _scene_now = None
        elif k == "zoom":
            camera_zoom(s[1], 0)
        elif k == "fade":
            screen_fade(s[1], 1, s[3])
        elif k in _SCENE_INSTANT:
            _SCENE_INSTANT[k](s)
        elif k in ("show", "hide", "tint"):
            _scene_change_start(s, instantly=True)
        elif k == "do":
            s[1]()
        elif k == "room":
            room_goto(s[1])
            _scene_stop()
    _scene_end()


def _scene_answer(choices, then):
    """A question skipped takes its first choice, so code reading answer() still has one."""
    global _answer
    _answer = choices[0]
    if then is not None:
        then(_answer)


def _scene_look(x, y, steps, how):
    """Starts the view on its way to having (x, y) in the middle."""
    global _scene_now, _scene_camera_moved
    if not _scene_camera_moved:
        _scene_camera_moved = True
        _js.camera_park()
    w, h = view_width or room_width, view_height or room_height
    _scene_now = ["camera", view_x, view_y, x - w / 2, y - h / 2, 0, steps, how]


def _scene_finish_changes():
    """Whatever's mid-fade or mid-tint jumps to where it was going."""
    for c in _scene_changes:
        if c["who"]._alive:
            c["end"]()
    _scene_changes.clear()


def _scene_set_sprite(s):
    if s[1]._alive:
        s[1].sprite = s[2]


def _scene_set_face(s):
    who, target = s[1], s[2]
    if not who._alive:
        return
    if isinstance(target, GameObject):
        if not target._alive or target.x == who.x:
            return
        left = target.x < who.x
    else:
        left = target == "left"
    who.image_xscale = -abs(who.image_xscale) if left else abs(who.image_xscale)


def _scene_appear(s):
    if s[1]._alive:
        s[1].visible = s[2]


def _scene_remove(s):
    if s[1]._alive:
        s[1].destroy()


# The steps with an end state and no time: the same when watched and when skipped.
_SCENE_INSTANT = {"sprite": _scene_set_sprite, "face": _scene_set_face, "create": _scene_appear, "destroy": _scene_remove}


def _scene_change_start(s, instantly=False):
    """Starts a show, hide, tint or animation. Instantly, or with no steps, it just ends: a skip goes through here too."""
    global _scene_now
    who = s[1]
    if not who._alive:
        return
    k = s[0]
    tick = lambda t: None
    end = lambda: None
    if k == "show":
        steps, wait = s[2], s[3]
        # Already showing: there's nothing to fade in, and starting from nothing would blink.
        if who.visible:
            return
        alpha = who.image_alpha
        def end():
            who.visible, who.image_alpha = True, alpha
        def tick(t):
            who.visible, who.image_alpha = True, alpha * t
        if steps and not instantly:
            tick(0)
    elif k == "hide":
        steps, wait = s[2], s[3]
        alpha = who.image_alpha
        def end():
            # Faded out and put back, so a later scene_show has the alpha it started with.
            who.visible, who.image_alpha = False, alpha
        def tick(t):
            who.image_alpha = alpha * (1 - t)
    elif k == "tint":
        color, steps, wait = s[2], s[3], s[4]
        was = int(who.image_blend[1:], 16)
        def end():
            who.image_blend = color
        def tick(t):
            who.image_blend = tuple(round(((was >> b) & 255) + (((color >> b) & 255) - ((was >> b) & 255)) * t) for b in (16, 8, 0))
    else:  # animate: nothing to end, it just stops
        steps, wait = s[2], s[3]
        def tick(t):
            sprite = who.sprite
            if sprite in _sprite_rate:
                rate, frames = _sprite_rate[sprite]
                who.image_index = (who.image_index + who.image_speed * rate) % frames
    if instantly or not steps:
        end()
        return
    _scene_changes.append({"who": who, "t": 0, "steps": steps, "tick": tick, "end": end, "step": s})
    if wait:
        _scene_now = s


def _scene_end():
    """Everything back as it was before the scene."""
    global _scene_on
    if _scene_on:
        _scene_on = False
        _bars[1] = 0.0   # They slide out by themselves, and a skip gets there the same way.
        _g[_L.G.PAUSED] = 1.0 if _scene_was_paused else 0.0
        if _scene_camera_moved:
            _js.camera_unpark()


def _scene_stop():
    """A room change or a restart: the scene's over and what it was following has gone."""
    global _scene_on, _scene_now
    if _scene_on:
        _scene_on = False
        _g[_L.G.PAUSED] = 1.0 if _scene_was_paused else 0.0
    _scene.clear()
    _scene_moves.clear()
    _scene_finish_changes()
    _bars[0] = _bars[1] = 0.0   # A new room starts with a clear picture.
    _scene_now = None


def _scene_skip_box():
    """Where the Skip button is on the screen: big enough for a thumb, at any size of game."""
    w = _screen_size()[0]
    return (w - 104, 6, w - 6, 40)


def _scene_skip_pressed():
    """Was the Skip button just clicked or tapped? The mouse is in the room; the button is on the screen."""
    if not mouse_check_pressed("left"):
        return False
    zoom = _g[_L.G.ZOOM] or 1.0
    mx, my = (mouse_x - view_x) * zoom, (mouse_y - view_y) * zoom
    left, top, right, bottom = _scene_skip_box()
    return left <= mx < right and top <= my < bottom


def _step_scene():
    """One frame of the scene, first thing in _frame."""
    global _scene_now
    if not _scene_on:
        return
    _g[_L.G.PAUSED] = 1.0   # a pause menu's "unpause" mustn't set the game going under the scene
    if keyboard_check_pressed("escape") or _scene_skip_pressed():
        scene_skip()
        return
    for m in list(_scene_moves):
        who = m["who"]
        if not who._alive:   # destroyed mid-move: nothing left to move, and nothing to wait for
            _scene_moves.remove(m)
            if _scene_now is m["step"]:
                _scene_now = None
            continue
        m["t"] += 1
        k = ease(m["ease"], m["t"] / m["steps"])
        who.x = m["x0"] + (m["x1"] - m["x0"]) * k
        who.y = m["y0"] + (m["y1"] - m["y0"]) * k
        # The engine animates nothing while paused, so a walk would slide.
        sprite = who.sprite
        if sprite in _sprite_rate:
            rate, frames = _sprite_rate[sprite]
            who.image_index = (who.image_index + who.image_speed * rate) % frames
        if m["t"] >= m["steps"]:
            _scene_moves.remove(m)
            if _scene_now is m["step"]:
                _scene_now = None
    for c in list(_scene_changes):
        if c["who"]._alive:
            c["t"] += 1
            c["tick"](min(1.0, c["t"] / c["steps"]))
            if c["t"] < c["steps"]:
                continue
            c["end"]()
        # Finished, or its instance destroyed: either way nothing's left to wait for.
        _scene_changes.remove(c)
        if _scene_now is c["step"]:
            _scene_now = None
    while _scene_on:
        if _scene_now is not None and not _scene_wait_on():
            return
        if _scene_now is not None:
            _scene_now = None
        if not _scene:
            if not _scene_moves and not _scene_changes:
                _scene_end()
            return
        _scene_start(_scene.pop(0))


def _scene_wait_on():
    """Is the step under way finished? (Moves finish themselves, above.)"""
    global _scene_now
    s = _scene_now
    k = s[0]
    if k == "wait":
        s[1] -= 1
        return s[1] < 0
    if k in ("say", "ask"):
        return not _dialogue
    if k == "camera":
        s[5] += 1
        t = s[5] / s[6]
        e = ease(s[7], min(1.0, t))
        _js.camera_set(s[1] + (s[3] - s[1]) * e, s[2] + (s[4] - s[2]) * e)
        return t >= 1
    if k in ("zoom", "fade"):
        s[2] -= 1
        return s[2] < 0
    if k == "caption":
        s[5] += 1
        return s[5] >= s[2]
    return False


def _scene_start(s):
    global _scene_now
    k = s[0]
    if k == "move":
        if not s[1]._alive:
            return
        m = {"who": s[1], "x0": s[1].x, "y0": s[1].y, "x1": s[2], "y1": s[3], "t": 0, "steps": s[4], "ease": s[5], "step": s}
        _scene_moves.append(m)
        if s[6]:
            _scene_now = s
    elif k == "wait":
        _scene_now = ["wait", s[1]]
    elif k == "say":
        say(s[1], s[2], s[3], s[4])
        _scene_now = s
    elif k == "ask":
        ask(s[1], s[2], s[3], s[4], s[5])
        _scene_now = s
    elif k == "camera":
        _scene_look(s[1], s[2], s[3], s[4])
    elif k == "zoom":
        camera_zoom(s[1], s[2])
        _scene_now = ["zoom", s[1], s[2]]
    elif k == "fade":
        screen_fade(s[1], s[2], s[3])
        _scene_now = ["fade", s[1], s[2], s[3]]
    elif k == "shake":
        camera_shake(s[1], s[2])
    elif k == "sound":
        sound_play(s[1])
    elif k == "bars":
        _bars[1] = s[1]
        _bars[2] = 1.0 / s[2]
    elif k == "flash":
        screen_flash(s[1], s[2])
    elif k == "caption":
        _scene_now = ["caption", s[1], s[2], s[3], s[4], 0]
    elif k in _SCENE_INSTANT:
        _SCENE_INSTANT[k](s)
    elif k in ("show", "hide", "tint", "animate"):
        _scene_change_start(s)
    elif k == "do":
        s[1]()
    elif k == "room":
        room_goto(s[1])
        _scene_stop()


def room_goto(room):
    """Changes room at the end of this step, as GameMaker does."""
    global _pending_room
    for i, r in enumerate(_rooms):
        if r["name"] == room:
            _pending_room = i
            return
    raise NameError(f'There is no room called "{room}".' + _suggest(str(room), [r["name"] for r in _rooms]))


def room_name():
    """The name of the room the game is in now: `if room_name() == "Title":`."""
    return _rooms[_room_now]["name"] if _room_now >= 0 else None


def room_restart():
    global _pending_room, _restarting_room
    _pending_room = _room_now
    _restarting_room = True   # a persistent room starts afresh, not as it was left


def game_restart():
    global _pending_room
    _pending_room = "restart"


def game_pause(paused=True):
    """
    Stops the game (or starts it again, with False): nothing moves, animates,
    counts down or collides, and Step and key events run only for instances
    with ignore_pause = True — a pause menu. Everything is still drawn.
    """
    _g[_L.G.PAUSED] = 1.0 if paused else 0.0


def game_paused():
    """Is the game paused (game_pause)?"""
    return _g[_L.G.PAUSED] == 1


# The Python check (a showcase game stops for a question now and then): the
# game says when stopping would be fair. The page waits for that moment, up to
# a limit, so a question never lands in the middle of a jump. A game that
# never says is stopped whenever a question is due. Outside a showcase game
# nothing asks, so this does nothing.
_question_ok = True          # what the game last said
_question_ok_sent = True     # what the page last heard
_question_waiting = False    # the page has a question waiting for a good moment


def question_ok(ok=True):
    """Says whether now is a fair moment for a Python check question: question_ok(self.on_ground). Call it every step."""
    global _question_ok
    _question_ok = bool(ok)


def question_waiting():
    """Is a Python check question waiting for a good moment (question_ok)? A game can show "Question coming!"."""
    return _question_waiting


# The engine sets up a new room's camera after Python's frame (endStep), so an
# order given in a Create event, straight to the engine, was wiped a moment
# later with no error: camera_follow(self) in Create silently did nothing. While
# a room is starting, orders wait and go with the frame's commands, after it.
_camera_later = []


def _camera_order(name, *args):
    if _room_changed:
        _camera_later.append([name, *args])
    else:
        getattr(_js, name)(*args)


def camera_follow(instance, smoothing=None):
    """Keeps the view centred on an instance (None stops). smoothing: 1 sticks, 0.1 glides."""
    if instance is None:
        _camera_order("camera_follow", -1, -1.0)
        return
    if not isinstance(instance, GameObject):
        raise TypeError(f"camera_follow wants an instance, like camera_follow(self), not {instance!r}.")
    _camera_order("camera_follow", instance._slot, -1.0 if smoothing is None else max(0.0, min(1.0, float(smoothing))))


def camera_set(x, y):
    """Puts the view's top-left corner at (x, y), and stops following."""
    _camera_order("camera_set", x, y)


def camera_shake(strength=4, steps=15):
    """Shakes the view by up to `strength` pixels, fading out over `steps` steps."""
    _camera_order("camera_shake", strength, steps)


def camera_zoom(zoom=1, steps=0):
    """Zooms the view about its middle: 2 shows half as much, twice the size; 1 is as drawn. Over `steps` steps, or at once."""
    zoom = _num(zoom, "camera_zoom", "zoom")
    if zoom <= 0:
        raise ValueError("camera_zoom: zoom is above 0 — 2 is closer, 0.5 further out, 1 as drawn.")
    _camera_order("camera_zoom", zoom, max(0, int(_num(steps, "camera_zoom", "steps"))))


def _layer_number(layer):
    layers = _tile_layer_names()
    if layer is None:
        return -1
    if layer not in layers:
        raise NameError(f'This room has no tile layer called "{layer}".' + _suggest(str(layer), layers)
                        + ("" if layers else " It has no tile layers at all."))
    return layers.index(layer)


def tile_at(x, y, layer=None):
    """The tile number at (x, y) on a tile layer (or the topmost one), or None if empty."""
    t = _js.tile_at(x, y, _layer_number(layer))
    return None if t < 0 else t


def tile_set(x, y, tile, layer=None):
    """Puts tile number `tile` at (x, y) (None clears it), on a tile layer or the room's first."""
    n = _layer_number(layer)
    if n < 0:
        if not _tile_layer_names():
            raise NameError("This room has no tile layers to change.")
        n = 0
    _js.tile_set(x, y, -1 if tile is None else int(tile), n)


def show_debug(text):
    """Shows text in the corner of the game, over everything, until changed."""
    global _debug, _debug_changed
    _debug = None if text is None else str(text)
    _debug_changed = True


# ---------------------------------------------------------------- sound
#
# The game runs in a worker, where browsers have no audio, so Python only
# says what to play: each frame's orders go out with its other commands
# (_commands) and the page plays them (editor/sound.ts). The page measured
# every sound before the game started, so whether one is still playing is
# worked out here, from when it started and how long it is — nothing has
# to come back from the page.

_sound_length = {}   # name -> seconds
_sound_orders = []   # this frame's orders for the page
_playing = {}        # name -> [step each play ends at, or None while looping]
_music = None        # the name of the music playing, or None
_steps_per_second = 60
_step_count = 0


def _sound(sound):
    if isinstance(sound, str) and sound in _sound_length:
        return sound
    known = ", ".join(sorted(_sound_length)) or "none yet — add one in the Sounds folder"
    raise NameError(f"There is no sound called {sound!r}. Sounds: {known}.")


def _volume(volume):
    if not isinstance(volume, (int, float)) or not 0 <= volume <= 1:
        raise ValueError(f"A volume is from 0 (silent) to 1 (full), not {volume!r}.")
    return float(volume)


def sound_play(sound, loop=False, volume=1):
    """Plays a sound from the Sounds folder. loop=True plays it until sound_stop."""
    name, vol = _sound(sound), _volume(volume)
    _sound_orders.append(["play", name, 1 if loop else 0, vol])
    ends = None if loop else _step_count + max(1, round(_sound_length[name] * _steps_per_second))
    _playing.setdefault(name, []).append(ends)


def sound_stop(sound=None):
    """Stops a sound wherever it is playing — or, with none named, every sound (not the music)."""
    if sound is None:
        _sound_orders.append(["stop_all"])
        _playing.clear()
    else:
        name = _sound(sound)
        _sound_orders.append(["stop", name])
        _playing.pop(name, None)


def sound_playing(sound):
    name = _sound(sound)
    if _music == name:
        return True
    return any(end is None or end > _step_count for end in _playing.get(name, []))


def music_play(sound, loop=True, volume=1):
    """Plays a sound as the music: only one at a time, so it replaces any music playing."""
    global _music
    name, vol = _sound(sound), _volume(volume)
    _sound_orders.append(["music", name, 1 if loop else 0, vol])
    _music = name if loop else None


def music_stop():
    global _music
    _sound_orders.append(["music_stop"])
    _music = None


# ---------------------------------------------------------------- gamepads

_PAD_BUTTONS = {}   # name -> index, from layout.ts


def _pad(pad):
    if not isinstance(pad, int) or not 0 <= pad < _L.PAD_COUNT:
        raise ValueError(f"Gamepads are numbered 0 to {_L.PAD_COUNT - 1}, not {pad!r}.")
    return pad


def _pad_button(button):
    if button in _PAD_BUTTONS:
        return _PAD_BUTTONS[button]
    raise NameError(f"There is no gamepad button called {button!r}. Buttons: {', '.join(_L.PAD_BUTTONS)}.")


def gamepad_check(button, pad=0):
    """Is this button held on that gamepad? "a", "b", "x", "y", "lb", "rb", "lt", "rt", "start", "up"…"""
    return _g[_L.G.PAD_DOWN + _pad(pad) * len(_L.PAD_BUTTONS) + _pad_button(button)] == 1


def gamepad_check_pressed(button, pad=0):
    return _g[_L.G.PAD_PRESSED + _pad(pad) * len(_L.PAD_BUTTONS) + _pad_button(button)] == 1


def gamepad_check_released(button, pad=0):
    return _g[_L.G.PAD_RELEASED + _pad(pad) * len(_L.PAD_BUTTONS) + _pad_button(button)] == 1


def gamepad_axis(axis, pad=0):
    """How far a stick is pushed, -1 to 1: "left_x", "left_y", "right_x", "right_y" (down is +)."""
    if axis not in _L.PAD_AXES:
        raise NameError(f"There is no gamepad axis called {axis!r}. Axes: {', '.join(_L.PAD_AXES)}.")
    return _g[_L.G.PAD_AXIS + _pad(pad) * len(_L.PAD_AXES) + _L.PAD_AXES.index(axis)]


def gamepad_connected(pad=0):
    return _g[_L.G.PAD_CONNECTED + _pad(pad)] == 1


# ---------------------------------------------------------------- save files
#
# What a game keeps between plays — progress, high scores — in the
# player's browser. The page hands the saved data over as the game starts;
# a change goes out with the frame's commands (whole: it is small) and the
# page stores it. Values are copied in and out through JSON, so a list
# changed after saving doesn't change the save behind the game's back.

SAVE_LIMIT = 1_000_000  # characters of JSON
_save = {}
_save_changed = False


# The school's board. Only a changed score is sent, so calling this every step is
# no matter; whether it's better is for the page and the server, which know if
# lowest wins. Nothing happens outside a published game: there's no board to put it on.
_score_last = {}        # board -> the score last sent ("" is the game's own board)
_score_new = {}


def high_score(score, board=None):
    """Puts a score on the board beside a published game. Each player's best is what shows.
    board: another of the game's boards, by its name (named in Game settings), like
    high_score(1200, "Unlimited"); None is the game's own."""
    if isinstance(score, bool) or not isinstance(score, (int, float)) or score != score or score in (float("inf"), float("-inf")):
        raise TypeError(f"high_score takes a number, like high_score(1200), not {score!r}.")
    if board is not None and (not isinstance(board, str) or not board.strip() or len(board) > 24):
        raise TypeError(f'A board is a name of up to 24 letters, like high_score(1200, "Unlimited"), not {board!r}.')
    key = (board or "").strip()
    if score != _score_last.get(key):
        _score_last[key] = _score_new[key] = score


# ---------------------------------------------------------------- multiplayer
#
# A published game's room (multiplayer.py on the server, player/net.ts on the
# page). The page joins the room before the game starts and hands it over as
# `def.net`; then, a few times a second, it sends this player's state and
# messages and brings back everyone else's. Those arrive with a frame
# (`_frame(net)`) — still one call from JavaScript a frame — and go out with
# the frame's commands. Outside a room (the editor, an exported game) every
# net_ function quietly does nothing, so a game can be built and tested
# alone: net_room() is None and net_players() is empty.

NET_STATE_LIMIT = 2000      # characters of JSON, as the server allows
NET_MESSAGE_LIMIT = 500
_net = None                 # {"code", "number", "name", "state"} once in a room
_net_players = []
_net_messages = []          # what arrived this step: kept one step only
_net_state = None           # JSON text of the last net_send, to send only a change
_net_out = {}
_net_away = False
#: How long a player is carried on as they were going between words, at most
#: (steps): guessing longer could put them through a wall.
NET_PREDICT_STEPS = 12
_net_smooth = {}            # their number -> where they're being drawn, and the guess
_net_host = None            # the number of the game in charge, as the room last said


class NetPlayer:
    """
    Another player in the room: .number and .name, and whatever their game
    last sent with net_send, by name — p.x for net_send({"x": ...}). A name
    they never sent is an error naming what they did send; p.get("x", 0)
    gives a default instead.

    .draw_x and .draw_y are where to DRAW them: their x and y, smoothed. Word of
    where they are comes a few times a second and a little late, so between
    words they carry on as they were going (vx, vy, and ay if they send it: a
    jump's gravity) for up to NET_PREDICT_STEPS, and glide onto each new word
    rather than jumping. None if they don't send an x and a y.
    """

    def __init__(self, number, name, state):
        self.number, self.name, self._state = number, name, state
        self.draw_x = self.draw_y = None

    def __getattr__(self, key):
        state = self.__dict__.get("_state", {})
        if key in state:
            return state[key]
        sent = ", ".join(sorted(state)) or "nothing yet"
        raise AttributeError(f"Player {self.__dict__.get('number')} didn't send {key!r} with net_send. They sent: {sent}.")

    def get(self, key, default=None):
        return self._state.get(key, default)

    def __repr__(self):
        return f"<player {self.number} {self.name!r} {self._state!r}>"


class NetMessage:
    """
    A message another player sent: .sender (their number), .data, .age in seconds,
    and .private, True if it was sent to you alone (net_tell), False if to everyone (net_shout).
    """

    def __init__(self, sender, data, age, private=False):
        self.sender, self.data, self.age, self.private = sender, data, age, private

    def __repr__(self):
        return f"<message from {self.sender}: {self.data!r}>"


def _net_json(value, limit, what, example):
    try:
        text = json.dumps(value, separators=(",", ":"))
    except (TypeError, ValueError):
        raise TypeError(f"{what} can send numbers, text, True/False, None and lists or dicts of those — not {value!r}. "
                        f"For example {example}.") from None
    if len(text) > limit:
        raise ValueError(f"That's too much for {what}: {limit} characters of JSON at most. Send less, more often.")
    return text


def net_room():
    """The room's code, like "KXTD" — or None when the game isn't in a room (in the editor, it never is)."""
    return _net["code"] if _net else None


def net_me():
    """You, as the others see you: .number, .name, and what you last sent (kept by the room, so it's there again after a reload). None outside a room."""
    return NetPlayer(_net["number"], _net["name"], _net["state"]) if _net else None


def net_players():
    """Everyone else in the room right now (not you, and not anyone away), each with .number, .name and what they net_send."""
    return list(_net_players)


def net_send(state):
    """What the others see of you, as a dict: net_send({"x": self.x, "y": self.y}). The newest one counts; send it every step."""
    global _net_state
    if not isinstance(state, dict):
        raise TypeError(f'net_send takes a dict, like net_send({{"x": self.x, "y": self.y}}), not {state!r}.')
    for key in state:
        if not isinstance(key, str) or not key.isidentifier() or key in ("number", "name", "get"):
            raise ValueError(f"{key!r} can't be a name in net_send: use plain names like \"x\" or \"height\" "
                             f"(not number, name or get, which every player has already).")
    text = _net_json(state, NET_STATE_LIMIT, "net_send", 'net_send({"x": self.x, "y": self.y})')
    if _net is not None:
        _net["state"] = json.loads(text)
        if text != _net_state:
            _net_state = text
            _net_out["state"] = _net["state"]


def net_shout(message):
    """Sends a message once to everyone else in the room: net_shout({"snowball": [self.x, self.y]}). They get it from net_messages()."""
    text = _net_json(message, NET_MESSAGE_LIMIT, "net_shout", 'net_shout({"snowball": [self.x, self.y]})')
    if _net is not None and not _net_away:
        _net_out.setdefault("msgs", []).append(json.loads(text))


def net_tell(number, message):
    """
    Sends a message to ONE other player, by their number: net_tell(3, {"role": "mimic"}).
    Nobody else gets it, not even in their browser's tools, which is what makes
    a secret (a role, a hand of cards) secret. They read it with net_messages(), .private True.
    """
    if isinstance(number, bool) or not isinstance(number, int):
        raise TypeError(f"net_tell needs a player's number first, like net_tell(3, {{\"role\": \"mimic\"}}), not {number!r}.")
    text = _net_json(message, NET_MESSAGE_LIMIT, "net_tell", 'net_tell(3, {"role": "mimic"})')
    if _net is not None and not _net_away:
        _net_out.setdefault("tells", []).append([number, json.loads(text)])


def net_host():
    """
    The number of the player whose game is in charge: the one that deals the roles
    and counts the votes, so every game agrees. The lowest number in the room and
    not away (the room's maker, while they're in it); if they leave, the next.
    `if net_host() == net_me().number:` this game decides. None outside a room.
    """
    if _net is None:
        return None
    return _net_host if _net_host is not None else _net["number"]


def net_messages():
    """The messages that arrived this step from other players (net_shout), oldest first. Each has .sender, .data and .age."""
    return list(_net_messages)


def net_away(away=True):
    """Hides you from the others (a pause menu, say): they don't see you, and their messages don't reach you. net_away(False) to come back."""
    global _net_away
    away = bool(away)
    if away != _net_away:
        _net_away = away
        _net_out["away"] = away
        if away:
            _net_out.pop("msgs", None)
            _net_out.pop("tells", None)


def _net_smooth_step():
    """Once a step, in a room: each player's draw_x and draw_y (NetPlayer)."""
    here = set()
    for p in _net_players:
        st = p._state
        x, y = st.get("x"), st.get("y")
        if isinstance(x, bool) or isinstance(y, bool) or not isinstance(x, (int, float)) or not isinstance(y, (int, float)):
            continue
        num = lambda k: st.get(k) if isinstance(st.get(k), (int, float)) and not isinstance(st.get(k), bool) else 0
        here.add(p.number)
        s = _net_smooth.get(p.number)
        if s is None:
            s = _net_smooth[p.number] = {"word": None, "x": x, "y": y, "since": 0}
        word = (x, y, st.get("vx"), st.get("vy"), st.get("ay"), st.get("s"))
        if word != s["word"]:
            s.update(word=word, bx=x, by=y, vx=num("vx"), vy=num("vy"), ay=num("ay"), since=0)
        else:
            s["since"] += 1
        t = min(s["since"], NET_PREDICT_STEPS)
        gx = s["bx"] + s["vx"] * t
        gy = s["by"] + s["vy"] * t + s["ay"] * t * t / 2
        if (gx - s["x"]) ** 2 + (gy - s["y"]) ** 2 > 400 ** 2:
            s["x"], s["y"] = gx, gy          # a long way off (a reload, a long fall): no gliding there
        else:
            s["x"] += (gx - s["x"]) * 0.4
            s["y"] += (gy - s["y"]) * 0.4
        p.draw_x, p.draw_y = s["x"], s["y"]
    for n in list(_net_smooth):
        if n not in here:
            del _net_smooth[n]


# ---- raids: a published game's kingdoms, kept on the server (raids.py; the page's side is
# player/raids.ts). A game shares its kingdom now and then; raid_find asks the server for
# someone at the same school to raid, and the answer arrives a moment later (raid_found);
# raid_finish says how it went. The server decides who, the loot on offer, the trophies and
# the shields, never the game. Outside a published game, signed in, they quietly do nothing:
# raid_online() is False and raid_found() stays None.

RAID_SHARE_LIMIT = 60000    # characters of JSON a kingdom may be
_raid_online = False
_raid_found = None
_raid_result = None
_raid_news = None
_raid_shared = None         # the JSON last shared, to send only a change
_raid_out = []


def raid_online():
    """True in a published game, signed in: raids can happen."""
    return _raid_online


def _raid_order(order):
    if _raid_online:
        _raid_out.append(order)


def raid_share(buildings, gold, food, power=1):
    """Shares your kingdom, for others to raid while you're away: its buildings, as a list
    of {"kind", "gx", "gy", "level"}, and the gold and food in it. Sent only when it's
    changed, and the page sends it at most every few seconds."""
    global _raid_shared
    clean = []
    for b in buildings:
        clean.append({"kind": str(b["kind"]), "gx": int(b["gx"]), "gy": int(b["gy"]), "level": int(b["level"])})
    base = {"buildings": clean, "gold": int(gold), "food": int(food), "power": int(power)}
    text = json.dumps(base, separators=(",", ":"))
    if len(text) > RAID_SHARE_LIMIT:
        raise ValueError(f"raid_share: a kingdom is {RAID_SHARE_LIMIT} characters at most; this one is {len(text)}.")
    if text != _raid_shared:
        _raid_shared = text
        _raid_order({"op": "share", "base": base})


def raid_find():
    """Asks the server for a kingdom to raid. The answer comes a moment later: raid_found()."""
    global _raid_found
    _raid_found = None
    _raid_order({"op": "find"})


def raid_found():
    """The kingdom found to raid, once it's come: {"id", "name", "trophies", "buildings",
    "gold", "food" (the loot on offer), "win", "lose" (trophies at stake)}; with nobody to
    raid, {"id": None, "why": "…"}. None while it's coming, or never asked."""
    return _raid_found


def raid_finish(raid_id, stars, percent, gold, food, replay=None):
    """How a raid went: stars (0-3), percent knocked down, the gold and food taken (no more
    than was on offer), and the replay, a list of [seconds, troop, x, y], so the defender
    can watch it. The trophies won or lost come back in raid_result()."""
    global _raid_result
    _raid_result = None
    _raid_order({"op": "finish", "id": raid_id, "stars": int(stars), "percent": int(percent), "gold": int(gold),
                 "food": int(food), "replay": list(replay or [])})


def raid_result():
    """After raid_finish: {"trophies" (your change), "mine" (your trophies now)}, once the
    server's answered; None before."""
    return _raid_result


def raid_news():
    """Your trophies, your shield (seconds left) and the raids on your kingdom:
    {"trophies", "shield", "defenses": [{"id", "name", "stars", "percent", "gold", "food",
    "trophies", "new", "buildings", "replay"}]}, kept up to date by the page; None until the
    first comes, or outside a published game."""
    return _raid_news


def raid_seen(ids):
    """Tells the server your game has taken these raids' losses off (so they're not new)."""
    _raid_order({"op": "seen", "ids": [int(i) for i in ids]})


# ---- alliances: players of a raid game at one school, banded together (the server's
# alliances.py). No typed words ever reach anyone: an alliance's name is two word numbers
# and a banner number, a message a phrase number, and the game turns them into its own
# words. Like raids, nothing happens outside a published game, signed in.
_ally_news = None


def ally_news():
    """Your school's alliances and yours: {"school": [{"id", "words", "banner", "members",
    "trophies"}], "alliance": None or {..., "members", "requests", "messages", "gifts"},
    "can"}; None until it comes, or outside a published game."""
    return _ally_news


_ally_error = None


def ally_error():
    """Why the last alliance order was refused, in words, once; None if it wasn't."""
    global _ally_error
    e, _ally_error = _ally_error, None
    return e


def ally_create(word1, word2, banner):
    """Founds an alliance named by two of your game's words (by number) with a banner (a number)."""
    _raid_order({"op": "ally_create", "words": [int(word1), int(word2)], "banner": int(banner)})


def ally_join(alliance_id):
    _raid_order({"op": "ally_join", "id": int(alliance_id)})


def ally_leave():
    _raid_order({"op": "ally_leave"})


def ally_ask(room):
    """Asks your alliance for troops: so much room."""
    _raid_order({"op": "ally_ask", "room": int(room)})


def ally_give(request_id, kind, count, space):
    """Gives troops to an ally's request: count of a kind, each taking `space` room."""
    _raid_order({"op": "ally_give", "request": int(request_id), "kind": str(kind), "count": int(count), "space": int(space)})


def ally_taken(ids):
    """Tells the server your game has put these gifts in your army."""
    _raid_order({"op": "ally_taken", "ids": [int(i) for i in ids]})


def ally_say(phrase):
    """A message to your alliance: one of your game's phrases, by number."""
    _raid_order({"op": "ally_say", "phrase": int(phrase)})


def _raid_arrive(got):
    global _raid_online, _raid_found, _raid_result, _raid_news, _ally_news
    global _ally_error
    if "ally" in got:
        _ally_news = got["ally"]
    if "ally_error" in got:
        _ally_error = got["ally_error"]
    if "online" in got:
        _raid_online = bool(got["online"])
    if "found" in got:
        _raid_found = got["found"]
    if "result" in got:
        _raid_result = got["result"]
    if "news" in got:
        _raid_news = got["news"]


def _net_arrive(text):
    """What the page brought back: from the room, everyone's state and new messages; and whether a question is waiting."""
    global _net_players, _question_waiting
    got = json.loads(text)
    for r in got.get("raid", []):
        _raid_arrive(r)
    if "question" in got:
        _question_waiting = bool(got["question"])
    if "players" in got:
        _net_players = [NetPlayer(p["number"], p["name"], p.get("state") or {}) for p in got["players"]]
    global _net_host
    if "host" in got:
        _net_host = got["host"]
    if not _net_away:
        _net_messages.extend(NetMessage(m["from"], m["data"], m.get("age", 0), bool(m.get("private"))) for m in got.get("msgs", []))


def save_set(key, value):
    """Keeps a value (number, text, True/False, None, or a list/dict of those) under a name, for next time."""
    global _save_changed
    if not isinstance(key, str):
        raise TypeError(f"A save name is text, like save_set(\"best\", 10), not {key!r}.")
    try:
        text = json.dumps(value)
    except (TypeError, ValueError):
        raise TypeError(f"save_set can keep numbers, text, True/False, None and lists or dicts of those — not {value!r}.") from None
    if len(json.dumps(_save)) + len(text) > SAVE_LIMIT:
        raise ValueError("There's too much saved: a game can keep about 1 MB. Save less, or save_delete what isn't needed.")
    _save[key] = json.loads(text)
    _save_changed = True


def save_get(key, default=None):
    """A value kept with save_set — or `default` if nothing was saved under that name."""
    return json.loads(json.dumps(_save[key])) if key in _save else default


def save_delete(key):
    global _save_changed
    if key in _save:
        del _save[key]
        _save_changed = True


def save_clear():
    global _save_changed
    _save.clear()
    _save_changed = True


# ---------------------------------------------------------------- lifecycle

def _call(o, name):
    """Runs one event on one instance, if it has it, as the running instance."""
    global _cur
    m = getattr(o, name, None)
    if m is None:
        return
    prev = _cur
    _cur = o
    try:
        m()
    finally:
        _cur = prev


def _call_unpaused(lst, name):
    """_call_all for a paused game: only the instances with ignore_pause set."""
    global _cur
    unpaused = _L.F.UNPAUSED
    for i in range(len(lst)):
        o = lst[i]
        if o._alive and _st[o._b + unpaused]:
            _cur = o
            getattr(o, name)()
    _cur = None


def _call_all(lst, name):
    """
    Runs an event on every instance in a list. Only the instances there when
    it started: ones created during the loop wait for the next step, and
    destroyed ones are skipped (they leave the list at frame end).
    """
    global _cur
    for i in range(len(lst)):
        o = lst[i]
        if o._alive:
            _cur = o
            getattr(o, name)()
    _cur = None


def _new_slot():
    """A free slot in the shared array: one given back, or a new one (growing the arrays when full)."""
    global _next
    if _free:
        return _free.pop()
    slot = _next
    if slot >= _capacity:
        _grow()
    _next += 1
    _g[_L.G.SLOTS] = _next
    return slot


def _create(t, x, y, placed=None):
    """A new instance. `placed` is a room instance's overrides (scale,
    angle), applied before its Create event as GameMaker does."""
    slot = _new_slot()
    b = slot * STRIDE
    F = _L.F
    gen = _st[b + F.GEN] + 1
    was_dirty = _st[b + _F_DIRTY]
    _st[b:b + STRIDE] = _templates[t]
    _st[b + F.GEN] = gen
    # A reused slot may still be queued from its last owner's destroy; keep
    # the flag so it is not queued twice (the queue is sized to one per slot).
    _st[b + _F_DIRTY] = was_dirty
    _st[b + F.X] = _st[b + F.XPREV] = x
    _st[b + F.Y] = _st[b + F.YPREV] = y
    if placed:
        _st[b + F.XSCALE] = placed.get("scaleX", 1)
        _st[b + F.YSCALE] = placed.get("scaleY", 1)
        _st[b + F.ANGLE] = placed.get("angle", 0)
    _mark_dirty(slot, b)

    ty = _types[t]
    o = ty.cls.__new__(ty.cls)
    o._slot = slot
    o._b = b
    o._t = t
    o._alive = True
    _objs[slot] = o
    _all.append(o)
    _by_type[t].append(o)
    for name in ty.per_frame:
        _lists[name].append(o)
    _call(o, "on_create")
    return o


def _grow():
    """Doubles every per-slot array. JavaScript is told to take new views."""
    global _st, _dirty, _res, _ev, _capacity
    cap = max(64, _capacity * 2)
    st = array("d", bytes(8 * cap * STRIDE))
    st[0:len(_st)] = _st
    dirty = array("i", bytes(4 * (cap + 1)))
    dirty[0:len(_dirty)] = _dirty
    _st, _dirty = st, dirty
    _res = array("i", bytes(4 * (cap + 1)))
    _ev = array("i", bytes(4 * (_L.EVENTS_HEADER + 3 * max(4096, cap * 8))))
    _objs.extend([None] * (cap - _capacity))
    _capacity = cap
    _js.rebind()


def _reap():
    """
    End of frame: the slots of instances destroyed this frame are freed, and
    the instances themselves become ghosts (see _ghost).
    """
    global _all
    if not _dead:
        return
    for o in _dead:
        b = o._b
        values = {name: getattr(o, name) for name in _BUILTIN_PROPS if name not in ("alarm",)}
        o.__class__ = _ghost(type(o))
        o.__dict__.update(values)
        _objs[o._slot] = None
        _free.append(o._slot)
        # A ghost must never reach the engine with its old slot, which now
        # belongs to someone else: -1 matches no instance on the JS side.
        o._slot = -1
    _dead.clear()
    _prune()


def _prune():
    """Takes instances that are no longer alive (destroyed, or parked by a persistent room) off every list."""
    global _all
    _all = [o for o in _all if o._alive]
    for t in range(len(_by_type)):
        if any(not o._alive for o in _by_type[t]):
            _by_type[t] = [o for o in _by_type[t] if o._alive]
    for name in _lists:
        lst = _lists[name]
        if any(not o._alive for o in lst):
            lst[:] = [o for o in lst if o._alive]


def _kill_quietly(o):
    """Removes an instance at a room change: Clean Up runs, Destroy does not."""
    if not o._alive:
        return
    _call(o, "on_cleanup")
    o._alive = False
    _st[o._b + _F_ALIVE] = 0.0
    _mark_dirty(o._slot, o._b)
    _dead.append(o)


# Persistent rooms (RoomDef.persistent): a room left is kept here, by its
# index, as its instances — the same Python objects, so references between
# them still work — with each one's built-in state, and its tile layers as
# they were. Going back puts them in again instead of building the room
# from the room editor's instances. room_restart() starts one afresh.
_parked = {}
_restarting_room = False
_tiles_back = None   # a parked room's tiles, sent to the engine with this frame's commands


def _park(o):
    """
    Takes an instance out of the game without ending it (no Destroy, no
    Clean Up): its persistent room keeps it. While parked it is a ghost like a
    destroyed instance — its slot belongs to someone else now — so a
    reference kept elsewhere reads where it was, not another instance's x.
    """
    b = o._b
    state = _st[b:b + STRIDE]
    values = {name: getattr(o, name) for name in _BUILTIN_PROPS if name not in ("alarm",)}
    o._alive = False
    _st[b + _F_ALIVE] = 0.0
    _mark_dirty(o._slot, b)
    _objs[o._slot] = None
    _free.append(o._slot)
    o._slot = -1
    o.__class__ = _ghost(type(o))
    o.__dict__.update(values)
    return state


def _unpark(o, state):
    """Puts a parked instance back in the game as it was: its own class, a slot, and its state."""
    ty = _types[o._t]
    for name in _BUILTIN_PROPS:
        o.__dict__.pop(name, None)
    o.__class__ = ty.cls
    slot = _new_slot()
    b = slot * STRIDE
    gen = _st[b + _L.F.GEN] + 1
    was_dirty = _st[b + _F_DIRTY]
    _st[b:b + STRIDE] = state
    _st[b + _L.F.GEN] = gen
    _st[b + _F_DIRTY] = was_dirty
    _st[b + _F_ALIVE] = 1.0
    o._slot, o._b, o._alive = slot, b, True
    _mark_dirty(slot, b)
    _objs[slot] = o
    _all.append(o)
    _by_type[o._t].append(o)
    for name in ty.per_frame:
        _lists[name].append(o)


def _goto(index, first=False):
    """Leaves the current room (if any) and builds room `index` — or, for a persistent room left before, puts it back."""
    global _room_now, _room_changed, room_width, room_height, _cur, _restarting_room, _tiles_back
    _scene_stop()
    if _room_now >= 0:
        for o in list(_all):
            if o._alive:
                _call(o, "on_room_end")
        keep = _rooms[_room_now].get("persistent") and not _restarting_room
        kept = []
        for o in list(_all):
            if o._alive and not _types[o._t].persistent:
                if keep:
                    kept.append((o, _park(o)))
                else:
                    _kill_quietly(o)
        if keep:
            _parked[_room_now] = (kept, json.loads(_js.tiles_get()))
        else:
            _parked.pop(_room_now, None)
        _reap()
        # _reap only tidies when something was destroyed: parked instances
        # must leave the lists too, or coming back would list them twice.
        _prune()
    _restarting_room = False
    _js.physics_reset()      # now, not as the engine changes room: that's after the Create events below
    room = _rooms[index]
    _room_now = index
    _room_changed = True
    room_width = room["width"]
    room_height = room["height"]
    _g[_L.G.ROOM_WIDTH] = room_width
    _g[_L.G.ROOM_HEIGHT] = room_height
    _publish_globals()
    back = _parked.pop(index, None)
    if back is not None:
        # A persistent room as it was left: no Create events, no creation code.
        for o, state in back[0]:
            _unpark(o, state)
        _tiles_back = back[1]
    # GameMaker's order: each instance's Create then its creation code, then
    # Game Start (first room only), then Room Start.
    for i, inst in enumerate(room["instances"] if back is None else []):
        o = _create(_type_of(inst["object"]), inst["x"], inst["y"], inst)
        code = _creation_fns.get((index, i))
        if code is not None and o._alive:
            prev, _cur = _cur, o
            try:
                code(o)
            finally:
                _cur = prev
    if first:
        for o in list(_all):
            if o._alive:
                _call(o, "on_game_start")
    for o in list(_all):
        if o._alive:
            _call(o, "on_room_start")


def _restart_game():
    global _room_now, _music
    # Starting again silences the old game: its sounds and music stop.
    _sound_orders.append(["stop_all"])
    _sound_orders.append(["music_stop"])
    _playing.clear()
    _music = None
    for o in list(_all):
        _kill_quietly(o)
    _reap()
    _parked.clear()   # every room afresh
    _g[_L.G.PAUSED] = 0.0
    global_vars.__dict__.clear()
    # The game's feel starts over too: no tweens, lines, fades or effects left from the last go.
    _tweens.clear()
    dialogue_clear()
    _scene_stop()
    _camera_later.clear()
    _fade[:] = [0.0, 0.0, 0.0, 0, 1, 0]
    _sflash[0] = 0
    dialogue_style()
    _fx.append(["screen", None])
    _room_now = -1
    _goto(0, first=True)


def _publish_globals():
    global mouse_x, mouse_y, view_x, view_y, view_width, view_height
    G = _L.G
    mouse_x = _g[G.MOUSE_X]
    mouse_y = _g[G.MOUSE_Y]
    view_x, view_y = _g[G.VIEW_X], _g[G.VIEW_Y]
    view_width, view_height = int(_g[G.VIEW_W]), int(_g[G.VIEW_H])
    ns = _ns
    ns["mouse_x"] = mouse_x
    ns["mouse_y"] = mouse_y
    ns["room_width"] = room_width
    ns["room_height"] = room_height
    ns["view_x"] = view_x
    ns["view_y"] = view_y
    ns["view_width"] = view_width
    ns["view_height"] = view_height


# ---------------------------------------------------------------- the frame

def _dispatch_engine_events():
    """Turns what the engine wrote into `_ev` into event calls."""
    global _cur
    EV = _L.EV
    ev = _ev
    n = ev[0]
    if ev[1]:
        _warn("More collisions happened in one step than GameIDE can report; some were skipped.")
    i = _L.EVENTS_HEADER
    for _ in range(n):
        kind, a, b = ev[i], ev[i + 1], ev[i + 2]
        i += 3
        o = _objs[a]
        if o is None or not o._alive:
            continue
        if kind == EV.COLLISION:
            other = _objs[b]
            if other is None or not other._alive:
                continue
            name = _types[o._t].coll_for[other._t]
            if name is None:
                continue
            # GameMaker: touching a solid instance puts you back where you
            # were before the step's movement, then the event runs. Not when
            # physics is in it: planck has already kept them apart, and the
            # put-back would undo its move every step they touch.
            if other.solid and not o.physics and not other.physics:
                o.x = o.xprevious
                o.y = o.yprevious
            _cur = o
            getattr(o, name)(other)
        elif kind == EV.ALARM:
            _call(o, f"on_alarm_{b}")
        elif kind == EV.MOUSE:
            _call(o, f"on_mouse_{_BUTTONS[b >> 1]}_{_EDGES[b & 1]}")
        elif kind == EV.ANIMATION_END:
            _call(o, "on_animation_end")
        elif kind == EV.OUTSIDE_ROOM:
            _call(o, "on_outside_room")
        elif kind == EV.INTERSECT_BOUNDARY:
            _call(o, "on_intersect_boundary")
    _cur = None


def _input_events(paused=False):
    """Keyboard and global mouse events, for the instances that have any (paused: that ignore the pause)."""
    global _cur
    keys = _keys
    lst = _lists["keyboard"]
    for i in range(len(lst)):
        o = lst[i]
        if not o._alive or (paused and not _st[o._b + _L.F.UNPAUSED]):
            continue
        for index, name in _types[o._t].handlers.keys:
            if keys[index]:
                _cur = o
                getattr(o, name)()
                if not o._alive:
                    break
    g = _g
    lst = _lists["global_mouse"]
    for i in range(len(lst)):
        o = lst[i]
        if not o._alive or (paused and not _st[o._b + _L.F.UNPAUSED]):
            continue
        for index, name in _types[o._t].handlers.global_mouse:
            if g[index]:
                _cur = o
                getattr(o, name)()
                if not o._alive:
                    break
    _cur = None


def _draw_events():
    """Draw, into the room, then Draw GUI, onto the screen over everything."""
    global _in_draw, _in_gui, _draw_depth, _cur, _color, _draw_list, _alpha, _halign, _valign
    for name, target in (("on_draw", _draw), ("on_draw_gui", _gui)):
        lst = _lists[name]
        if not lst:
            continue
        _in_draw = True
        _in_gui = name == "on_draw_gui"
        _draw_list = target
        _color = 0xFFFFFF
        _alpha = 1.0
        _halign, _valign = "left", "top"
        try:
            for i in range(len(lst)):
                o = lst[i]
                if o._alive:
                    _cur = o
                    _draw_depth = o.depth
                    getattr(o, name)()
        finally:
            _in_draw = False
            _cur = None


def _end_of_frame():
    global _pending_room
    _reap()
    if _pending_room is not None:
        target, _pending_room = _pending_room, None
        if target == "restart":
            _restart_game()
        else:
            _goto(target)


def _commands():
    """What JavaScript must do after this frame, as JSON — or None for nothing."""
    global _draw, _gui, _debug_changed, _room_changed, _save_changed, _tiles_back, _touch, _score_new
    out = {}
    if _touch is not False:
        out["touch"] = _touch
        _touch = False
    if _tiles_back is not None:
        out["tiles"] = _tiles_back
        _tiles_back = None
    if _fx:
        out["fx"] = list(_fx)
        _fx.clear()
    if _lights:
        out["lights"] = list(_lights)
        _lights.clear()
    if _sound_orders:
        out["sounds"] = list(_sound_orders)
        _sound_orders.clear()
    if _save_changed:
        out["save"] = _save
        _save_changed = False
    if _camera_later:
        out["camera"] = list(_camera_later)
        _camera_later.clear()
    if _score_new:
        if "" in _score_new:
            out["score"] = _score_new.pop("")
        if _score_new:
            out["boardScores"] = dict(_score_new)     # the game's other boards, by name
        _score_new.clear()
    if _net_out:
        out["net"] = dict(_net_out)
        _net_out.clear()
    if _raid_out:
        out["raid"] = list(_raid_out)
        _raid_out.clear()
    global _question_ok_sent
    if _question_ok != _question_ok_sent:
        out["question_ok"] = _question_ok_sent = _question_ok
    if _draw:
        out["draw"] = _draw
        _draw = []
    if _gui:
        out["gui"] = _gui
        _gui = []
    if _debug_changed:
        out["debug"] = _debug
        _debug_changed = False
    if _room_changed:
        out["room"] = _room_now
        _room_changed = False
    if _warnings:
        out["warnings"] = list(_warnings)
        _warnings.clear()
    return json.dumps(out) if out else None


def _frame(net=None):
    """
    One step of the game. Called by JavaScript, once per frame, after the
    engine's beginStep(). Never raises: a student's error comes back as
    {"error": ...} so the engine can stop and show it. `net` is what came
    back from a multiplayer room since the last step, as JSON, if anything.
    """
    global _cur, _in_draw, _step_count
    try:
        _step_count += 1
        _net_messages.clear()
        if net is not None:
            _net_arrive(net)
        if _net is not None:
            _net_smooth_step()
        _publish_globals()
        # Paused (game_pause): only instances that ignore the pause run their
        # events; the engine holds everyone else still. Tweens wait too.
        _step_scene()
        paused = _g[_L.G.PAUSED] == 1
        run = _call_unpaused if paused else _call_all
        if not paused:
            _step_tweens()
        run(_lists["on_begin_step"], "on_begin_step")
        _dispatch_engine_events()        # alarms and mouse-on-instance
        _input_events(paused)
        run(_lists["on_step"], "on_step")
        _js_motion()                     # engine: move, animate, collide
        _dispatch_engine_events()        # collisions, animation end, outside room
        run(_lists["on_end_step"], "on_end_step")
        _draw_events()
        _overlays()
        _end_of_frame()
        return _commands()
    except (Exception, KeyboardInterrupt) as e:  # noqa: BLE001 — every student error must reach the IDE
        _cur = None
        _in_draw = False
        return _error_json(e)


def _inspect(slot):
    """
    The debugger's look at a running game (Debug, then click an instance):
    one instance's built-in properties and its own variables, and
    global_vars, as JSON with every value as repr. Long values are cut short.
    """
    def show(v):
        r = repr(v)
        return r if len(r) <= 80 else r[:77] + "..."
    out = {"globals": {k: show(v) for k, v in sorted(vars(global_vars).items()) if not k.startswith("_")}}
    o = _objs[slot] if 0 <= slot < len(_objs) else None
    if o is not None and o._alive:
        props = {name: show(getattr(o, name)) for name in _BUILTIN_PROPS if name not in ("alarm", "object_name")}
        props["alarm"] = show([_st[o._b + _L.F.ALARM0 + i] for i in range(_L.ALARM_COUNT)])
        out.update(object=_types[o._t].name, slot=slot, props=props,
                   vars={k: show(v) for k, v in o.__dict__.items() if not k.startswith("_")})
    return json.dumps(out)


def _start():
    """Builds the first room. Called once, after _setup."""
    try:
        _goto(0, first=True)
        _reap()
        return _commands()
    except (Exception, KeyboardInterrupt) as e:  # noqa: BLE001
        return _error_json(e)


# ---------------------------------------------------------------- errors

def _student_frame(filename):
    return filename.startswith(("<object ", "<script ", "<instance "))


def _quotes_hint(e):
    """
    room_goto(Level2) instead of room_goto("Level2"): the commonest slip of
    all, because objects *are* Python names (each is a class) while rooms,
    sprites, sounds and fonts are only text. Python's own message, "name
    'Level2' is not defined", is true and no help; this says what it is.
    """
    name = getattr(e, "name", None)
    if not isinstance(e, NameError) or not isinstance(name, str):
        return ""
    for kind, names in (("room", [r["name"] for r in _rooms]), ("sprite", _sprite_names),
                        ("sound", _sound_length), ("font", _font_index)):
        if name in names:
            return (f"\n{name} is a {kind}. A {kind} is named in quotes, as text: "
                    f'"{name}" — for example {_QUOTE_EXAMPLE[kind].format(name)}.')
    return ""


_QUOTE_EXAMPLE = {
    "room": 'room_goto("{}")',
    "sprite": 'self.sprite = "{}"',
    "sound": 'sound_play("{}")',
    "font": 'draw_set_font("{}")',
}


def _error_report(e):
    """
    A Python exception as Object → Event → line, using only the student's
    own frames. The runtime's frames (this file) are dropped: "line 612 in
    _call_all" says nothing to a student.
    """
    frames = [f for f in traceback.extract_tb(e.__traceback__) if _student_frame(f.filename)]
    kind = obj = event = line = None
    where = None
    if isinstance(e, SyntaxError) and e.filename and _student_frame(e.filename):
        where = e.filename
        line = e.lineno
    elif frames:
        last = frames[-1]
        where = last.filename
        event = last.name if last.name != "<module>" else None
        line = last.lineno
    if where:
        # "<object Player>" -> ("object", "Player")
        kind, _, obj = where[1:-1].partition(" ")
    hang = isinstance(e, KeyboardInterrupt)
    if hang:
        # Raised by the editor through Pyodide's interrupt buffer when the
        # game stops answering. "KeyboardInterrupt" means nothing to a
        # student; where it was when it was stopped means a great deal.
        message = ("This game stopped responding, so GameIDE stopped it. The line shown was "
                   "still running — is there a loop that never ends?")
    else:
        message = "".join(traceback.format_exception_only(type(e), e)).strip() + _quotes_hint(e)
    tb = "".join(traceback.format_list(frames)) if frames else ""
    return {"kind": kind, "object": obj, "event": event, "line": line, "message": message,
            "traceback": tb, "hang": hang}


def _error_json(e):
    out = {"error": _error_report(e)}
    if _warnings:
        out["warnings"] = list(_warnings)
        _warnings.clear()
    return json.dumps(out)


# ---------------------------------------------------------------- setup

def _arrays():
    """The shared arrays, for bridge.ts to take views of. Order matters there."""
    return (_st, _dirty, _ev, _res, _keys, _g)


def _setup(layout_json, game_json):
    """
    Loads a game: the layout from layout.ts, then the game's objects, rooms
    and code. Returns None, or an error as JSON (a syntax error in an
    object's code, a class that is not a GameObject).
    """
    global _L, STRIDE, _keys, _g, _KEY, _KEY_COUNT, _rooms, _ns
    global _F_ALIVE, _F_DIRTY, _F_DRAWN

    def ns(d):
        return SimpleNamespace(**{k: ns(v) if isinstance(v, dict) else v for k, v in d.items()})

    _L = ns(json.loads(layout_json))
    STRIDE = _L.STRIDE
    F = _L.F
    _F_ALIVE, _F_DIRTY, _F_DRAWN = F.ALIVE, F.DIRTY, F.DRAWN
    _KEY = {k: i for i, k in enumerate(_L.KEY_NAMES)}
    _KEY_COUNT = len(_L.KEY_NAMES)
    _keys = array("B", bytes(3 * _KEY_COUNT))
    _g = array("d", bytes(8 * _L.G_SIZE))
    _install_properties()
    _grow()  # the first allocation; also tells JS to take its views

    game = json.loads(game_json)
    for i, s in enumerate(game["sprites"]):
        _sprite_index[s["name"]] = i
        _sprite_names.append(s["name"])
        _sprite_box[s["name"]] = (s.get("width") or 1, s.get("height") or 1, s.get("originX") or 0, s.get("originY") or 0)
        _sprite_rate[s["name"]] = ((s.get("fps") or (game.get("stepsPerSecond") or 60)) / (game.get("stepsPerSecond") or 60), max(1, s.get("frameCount") or 1))
    _rooms = game["rooms"]
    global _steps_per_second, _save, _font, _step_count, _music
    _steps_per_second = game.get("stepsPerSecond") or 60
    _step_count = 0
    _music = None
    _playing.clear()
    _sound_orders.clear()
    _sound_length.clear()
    for snd in game.get("sounds", []):
        _sound_length[snd["name"]] = snd.get("duration", 0)
    _font_index.clear()
    for i, f in enumerate(game.get("fonts", [])):
        _font_index[f["name"]] = i
    _font = -1
    _save = json.loads(json.dumps(game.get("save") or {}))
    global _net, _net_players, _net_state, _net_away
    net = game.get("net")
    _net = {"code": net["code"], "number": net["number"], "name": net["name"], "state": net.get("state") or {}} if net else None
    _net_players, _net_state, _net_away = [], None, False
    global _question_ok, _question_ok_sent, _question_waiting
    _question_ok = _question_ok_sent = True
    _question_waiting = False
    _net_messages.clear()
    _net_out.clear()
    _net_smooth.clear()
    global _net_host
    _net_host = None
    _PAD_BUTTONS.clear()
    _PAD_BUTTONS.update({b: i for i, b in enumerate(_L.PAD_BUTTONS)})
    for name in ("on_begin_step", "on_step", "on_end_step", "on_draw", "on_draw_gui", "keyboard", "global_mouse"):
        _lists[name] = []

    _ns = {"__name__": "game", "__builtins__": builtins}
    for name in __all__:
        _ns[name] = globals()[name]

    try:
        return _load_game(game)
    except (Exception, KeyboardInterrupt) as e:  # noqa: BLE001
        return _error_json(e)


def _compile_into_ns(kind, name, source):
    """
    Runs one object's (or script's) code in the shared namespace, under a
    filename that says whose code it is. The source is put in linecache so
    tracebacks can quote the student's line.
    """
    filename = f"<{kind} {name}>"
    linecache.cache[filename] = (len(source), None, source.splitlines(True), filename)
    exec(compile(source, filename, "exec"), _ns)


def _load_game(game):
    objects = game["objects"]
    for i, o in enumerate(objects):
        _type_index[o["name"]] = i
        _lower_index[o["name"].lower()] = i

    for name, source in (game.get("scripts") or {}).items():
        _compile_into_ns("script", name, source)
    for name, source in game["code"].items():
        if name not in _type_index:
            _warn(f'There is code for "{name}", but no object called that.')
        _compile_into_ns("object", name, source)

    # Each room instance's creation code, as a function of `self`, under a
    # filename naming the room and instance so errors can point at it.
    for ri, room in enumerate(game["rooms"]):
        for ii, inst in enumerate(room["instances"]):
            code = inst.get("code") or ""
            if not code.strip():
                continue
            # Leading tabs become 4 spaces, as in object code (codegen.ts).
            body = [("    " + re.sub(r"^\t+", lambda m: "    " * len(m.group()), line)) if line.strip() else ""
                    for line in code.replace("\r\n", "\n").split("\n")]
            if not any(l.strip() and not l.strip().startswith("#") for l in body):
                body.append("    pass")
            source = "def _creation(self):\n" + "\n".join(body) + "\n"
            filename = f"<instance {ri}:{ii}>"
            linecache.cache[filename] = (len(source), None, source.splitlines(True), filename)
            scope = {}
            exec(compile(source, filename, "exec"), _ns, scope)
            _creation_fns[(ri, ii)] = scope["_creation"]

    # One class per object. Objects with no code still get one, inheriting
    # from their parent's, so a child with no events behaves like its parent.
    making = set()

    def class_for(i):
        o = objects[i]
        if i < len(_types) and _types[i] is not None:
            return _types[i].cls
        if i in making:
            raise TypeError(f'{o["name"]} is its own ancestor — check the parent settings.')
        making.add(i)
        parent = o.get("parent")
        base = class_for(_type_of(parent)) if parent else GameObject
        cls = _ns.get(o["name"]) if o["name"] in game["code"] else None
        if cls is None:
            cls = type(o["name"], (base,), {})
        elif not (isinstance(cls, type) and issubclass(cls, GameObject)):
            raise TypeError(f'The code for {o["name"]} must define "class {o["name"]}(GameObject):".')
        while len(_types) <= i:
            _types.append(None)
        _types[i] = SimpleNamespace(name=o["name"], cls=cls, parent=parent,
                                    persistent=bool(o.get("persistent", False)))
        return cls

    for i in range(len(objects)):
        class_for(i)

    n = len(objects)
    for t in range(n):
        _by_type.append([])
        _descendants.append([u for u in range(n) if _inherits(u, t, objects)])
    for t in range(n):
        _scan_handlers(t)

    # Which collision method fires for each pair of types. A handler for a
    # parent fires for its children, unless the child has its own: walk the
    # other type up its ancestry and take the first handler found.
    H = _L.HANDLES
    collides = [0] * (n * n)
    flags = [0] * n
    for t in range(n):
        ty = _types[t]
        h = ty.handlers
        ty.coll_for = [None] * n
        for u in range(n):
            cur = u
            seen = set()
            while cur is not None and cur not in seen:
                seen.add(cur)
                if cur in h.collisions:
                    ty.coll_for[u] = h.collisions[cur]
                    collides[t * n + u] = 1
                    break
                p = objects[cur].get("parent")
                cur = _type_index.get(p) if p else None
        cls = ty.cls
        f = 0
        if h.collisions:
            f |= H.COLLISION
        if hasattr(cls, "on_outside_room"):
            f |= H.OUTSIDE_ROOM
        if hasattr(cls, "on_intersect_boundary"):
            f |= H.INTERSECT_BOUNDARY
        if hasattr(cls, "on_animation_end"):
            f |= H.ANIMATION_END
        if hasattr(cls, "on_draw"):
            f |= H.DRAW
        if h.mouse:
            f |= H.MOUSE
        flags[t] = f
        ty.per_frame = [name for name in _PER_FRAME if hasattr(cls, name)]
        if h.keys:
            ty.per_frame.append("keyboard")
        if h.global_mouse:
            ty.per_frame.append("global_mouse")

        # The block a new instance of this type starts from.
        F = _L.F
        tpl = array("d", bytes(8 * STRIDE))
        o = objects[t]
        tpl[F.ALIVE] = 1.0
        tpl[F.TYPE] = t
        tpl[F.SPRITE] = _sprite_of(o.get("sprite"))
        tpl[F.IMAGE_SPEED] = 1.0
        tpl[F.XSCALE] = tpl[F.YSCALE] = tpl[F.ALPHA] = 1.0
        tpl[F.TINT] = 0xFFFFFF  # image_blend white: the sprite as drawn
        tpl[F.VISIBLE] = 1.0 if o.get("visible", True) else 0.0
        tpl[F.SOLID] = 1.0 if o.get("solid", False) else 0.0
        tpl[F.DEPTH] = o.get("depth", 0)
        tpl[F.WEIGHT] = 1.0
        for a in range(_L.ALARM_COUNT):
            tpl[F.ALARM0 + a] = -1.0
        _templates.append(tpl)

    _js.configure(json.dumps({"collides": collides, "flags": flags}))
    if _warnings:
        out = {"warnings": list(_warnings)}
        _warnings.clear()
        return json.dumps(out)
    return None


def _inherits(u, t, objects):
    """Is type u type t, or a descendant of it?"""
    seen = set()
    while u is not None and u not in seen:
        if u == t:
            return True
        seen.add(u)
        p = objects[u].get("parent")
        u = _type_index.get(p) if p else None
    return False


# The engine's functions, looked up once. Attribute access on a JsProxy is
# not free, and these run inside students' loops.
_js_place_meeting = _js.place_meeting
_js_place_free = _js.place_free
_js_instance_place = _js.instance_place
_js_collision_point = _js.collision_point
_js_instance_nearest = _js.instance_nearest
_js_move_and_collide = _js.move_and_collide
_js_motion = _js.motion
