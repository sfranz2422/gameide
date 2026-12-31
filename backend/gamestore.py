"""
GameIDE's own tables, in the database it shares with PyIDE, WebIDE and
FlaskIDE.

They are declared on `accounts.Base`, so `accounts.create_all()` makes them
along with the shared tables — but only in this app, because only this app
imports this module. That is the point: accounts.py, which must stay
byte-identical in all four repos, needed no change for GameIDE's projects,
and the other three apps never see these tables. Every name starts with
`gameide_` so nothing can collide with theirs.

    gameide_projects   one row per project: the JSON, and who owns it
    gameide_assets     its pictures (and, later, sounds), as bytes
    gameide_versions   snapshots of the JSON, for version history

Pictures live in Postgres rather than on a disk for the reason PyIDE's
`images` table does: Render's disk is wiped on every deploy, and a database
row is backed up with everything else.
"""
import hashlib
import json

from sqlalchemy import BigInteger, Column, DateTime, Float, ForeignKey, Integer, LargeBinary, String, Text, UniqueConstraint
from sqlalchemy.orm import deferred

import accounts
from accounts import Base, now

# ---------------------------------------------------------------- limits
# Generous for a class game, small enough that one student can't fill the
# shared database. The error each produces names the limit in words.

MAX_PROJECT_BYTES = 2_000_000          # the JSON: objects, events, rooms
MAX_ASSET_BYTES = 2_000_000            # one picture or font
MAX_SOUND_BYTES = 8_000_000            # one sound: a few minutes of music as MP3
MAX_PROJECT_ASSET_BYTES = 40_000_000   # all of one project's pictures, sounds and fonts
MAX_USER_BYTES = 200_000_000           # everything one person stores
MAX_PROJECTS_PER_USER = 300
AUTO_SNAPSHOT_SECONDS = 10 * 60        # an automatic version at most this often
KEEP_AUTO_SNAPSHOTS = 40               # per project; ones made by hand are kept
KEEP_MANUAL_SNAPSHOTS = 100

# Real image files only, judged by their first bytes — never by the name or
# the type the browser claimed, either of which a student can make up.
IMAGE_MAGIC = [
    (b"\x89PNG\r\n\x1a\n", "image/png"),
    (b"\xff\xd8\xff", "image/jpeg"),
    (b"GIF87a", "image/gif"),
    (b"GIF89a", "image/gif"),
]


def sniff_image(data: bytes):
    """The image type these bytes really are, or None."""
    for magic, kind in IMAGE_MAGIC:
        if data.startswith(magic):
            return kind
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


def sniff_sound(data: bytes):
    """The audio type these bytes really are (MP3, OGG, WAV), or None."""
    if data[:4] == b"RIFF" and data[8:12] == b"WAVE":
        return "audio/wav"
    if data.startswith(b"OggS"):
        return "audio/ogg"
    # MP3: an ID3 tag first, or straight into a frame (11 sync bits set).
    if data.startswith(b"ID3") or (len(data) > 1 and data[0] == 0xFF and data[1] & 0xE0 == 0xE0):
        return "audio/mpeg"
    return None


FONT_MAGIC = [
    (b"\x00\x01\x00\x00", "font/ttf"),
    (b"true", "font/ttf"),
    (b"OTTO", "font/otf"),
    (b"wOFF", "font/woff"),
    (b"wOF2", "font/woff2"),
]


def sniff_font(data: bytes):
    for magic, kind in FONT_MAGIC:
        if data.startswith(magic):
            return kind
    return None


def sniff_asset(data: bytes):
    """What an uploaded asset really is — a picture, a sound or a font — and its size limit; (None, 0) if none of them."""
    kind = sniff_image(data) or sniff_font(data)
    if kind:
        return kind, MAX_ASSET_BYTES
    kind = sniff_sound(data)
    return (kind, MAX_SOUND_BYTES) if kind else (None, 0)


class GameProject(Base):
    """A student's (or teacher's) game.

    `slug` is the project's own id — the one inside its JSON, made by the
    browser — so a project made while offline, or signed out, keeps its id
    when it reaches the server. Ids are random and long, but a slug already
    owned by someone else is refused (the browser then picks a new one):
    knowing a project's id must never be a way to write to it.

    `version` goes up by one on every save. A save says which version it
    started from; if that is not the current one, another tab or computer
    saved in between, and the row being replaced is kept as a snapshot
    before it is overwritten — so two tabs can never quietly destroy each
    other's work, only make history longer.
    """
    __tablename__ = "gameide_projects"

    id = Column(Integer, primary_key=True)
    slug = Column(String(32), unique=True, index=True, nullable=False)
    owner_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    name = Column(String(200), nullable=False, default="")
    data = Column(Text, nullable=False)
    schema_version = Column(Integer, nullable=False, default=1)
    version = Column(Integer, nullable=False, default=1)
    size = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=now)
    updated_at = Column(DateTime, nullable=False, default=now)
    #: Set instead of deleting: a student who deletes the wrong game can be
    #: helped. Every query for "their projects" leaves these out.
    deleted_at = Column(DateTime, nullable=True)


class GameAsset(Base):
    """One picture belonging to a project. Assets never change once
    uploaded (a new picture gets a new id), so they are served with a
    year's cache and an asset id can't be overwritten.

    EACH DISTINCT FILE IS STORED ONCE (2026-12-31). A row has its bytes in
    `data`, or `data` is NULL and `same_as` is the id of the gameide_assets
    row that holds the same bytes — never both, never neither, and `same_as`
    always points straight at a holder, never at another pointer. Copying a
    game for each student of a class copied every picture with it, and
    publishing copied them again: the database reached 90% of its plan with
    310 MB of assets that were 145 MB of distinct files. `asset_bytes` is the
    one way to read one; `stored_fields` the one way to make one.
    A holder must never be deleted while anything points at it: the foreign
    key refuses it, which is the point (a missed pointer would otherwise be
    a picture that quietly stops loading)."""
    __tablename__ = "gameide_assets"
    __table_args__ = (UniqueConstraint("project_id", "asset_id", name="uq_gameide_asset"),)

    id = Column(Integer, primary_key=True)
    project_id = Column(Integer, ForeignKey("gameide_projects.id"), index=True, nullable=False)
    asset_id = Column(String(32), nullable=False)
    content_type = Column(String(40), nullable=False)
    data = Column(LargeBinary, nullable=True)
    size = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=now)
    #: sha256 of the bytes, hex. NULL only on a row from before 2026-12-31
    #: that tools/pack_assets.py hasn't reached.
    hash = Column(String(64), index=True, nullable=True)
    same_as = Column(Integer, ForeignKey("gameide_assets.id"), index=True, nullable=True)


class GameVersion(Base):
    """A snapshot of a project's JSON.

    kind: "manual" (Save a version), "auto" (every AUTO_SNAPSHOT_SECONDS of
    saving), "replaced" (another tab's save overwrote it), "restore" (made
    just before going back to an older version). Only "auto" ones are pruned.
    """
    __tablename__ = "gameide_versions"

    id = Column(Integer, primary_key=True)
    project_id = Column(Integer, ForeignKey("gameide_projects.id"), index=True, nullable=False)
    version = Column(Integer, nullable=False)
    kind = Column(String(16), nullable=False, default="auto")
    label = Column(String(200), nullable=False, default="")
    data = Column(Text, nullable=False)
    size = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=now)


# ---------------------------------------------------------------- publishing

TAGS = ["platformer", "puzzle", "shooter", "adventure", "racing", "arcade", "story", "sport", "music", "other"]
MAX_PUBLISHED_PER_USER = 50
# A teacher publishes far more (2026-11-19: the teacher hit 50 with the showcase games and
# their versions; a game deleted from My Games stays published, so it still counts).
MAX_PUBLISHED_TEACHER = 500
MAX_THUMBNAIL_BYTES = 300_000


class Published(Base):
    """A game published for others to play, at /play/<slug>.

    A snapshot: the project's JSON and copies of its files as they were when
    published, so a student can keep working without the version people are
    playing changing under them (Publish again updates it). One per project.

    visibility: "unlisted" (anyone with the link), "class" (members of
    class_id, its teacher, admins) or "public" (on Explore, once `status` is
    "approved"; until then it plays like unlisted). `taken_down` is a teacher
    or admin removing it: then only its owner and moderators can open it.
    """
    __tablename__ = "gameide_published"

    id = Column(Integer, primary_key=True)
    slug = Column(String(16), unique=True, index=True, nullable=False)
    project_id = Column(Integer, ForeignKey("gameide_projects.id"), unique=True, nullable=True)
    owner_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    title = Column(String(80), nullable=False)
    description = Column(Text, nullable=False, default="")
    #: What the page shows as the author: a first name or a name they chose — never an email.
    author = Column(String(30), nullable=False)
    tags = Column(String(200), nullable=False, default="")
    allow_remix = Column(Integer, nullable=False, default=1)
    #: A showcase game: play only (no remix), for signed-in people, and it stops
    #: for a Python question every few minutes (pycheck.py). Only a teacher can set it.
    showcase = Column(Integer, nullable=False, default=0)
    visibility = Column(String(12), nullable=False, default="unlisted")
    class_id = Column(Integer, nullable=True, index=True)
    #: For public games: "pending", "approved" or "rejected". "" otherwise.
    status = Column(String(12), nullable=False, default="")
    featured = Column(Integer, nullable=False, default=0)
    taken_down = Column(Integer, nullable=False, default=0)
    takedown_note = Column(String(300), nullable=False, default="")
    plays = Column(Integer, nullable=False, default=0)
    likes = Column(Integer, nullable=False, default=0)
    # Deferred: read only when used. Every one of a game's pictures looks its Published
    # row up (who may play it), and loading the whole project and thumbnail with each
    # one was ~190 KB a picture for Cloverbrook, 170 pictures a player, a class at once.
    data = deferred(Column(Text, nullable=False))
    thumbnail = deferred(Column(LargeBinary, nullable=True))
    #: The published game this was remixed from (its slug, title and author, kept even if it goes).
    remix_of = Column(Text, nullable=False, default="")
    created_at = Column(DateTime, nullable=False, default=now)
    updated_at = Column(DateTime, nullable=False, default=now)


class CheckBank(Base):
    """A teacher's week of Python check questions: the markdown they uploaded,
    answers and all, so never sent to a student as it is (pycheck.py). The
    newest row is the bank in use. Older ones stay: answers point at them."""
    __tablename__ = "gameide_check_banks"

    id = Column(Integer, primary_key=True)
    teacher_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    name = Column(String(120), nullable=False, default="")
    #: What the teacher wrote, to edit again; `markdown` is that with each
    #: ```python predict block turned into a question by their page.
    source = Column(Text, nullable=False, default="")
    markdown = Column(Text, nullable=False, default="")
    #: The questions as read at upload, keys included.
    questions = Column(Text, nullable=False, default="[]")
    created_at = Column(DateTime, nullable=False)
    #: Which of the teacher's question sets this is a version of (the teacher's ask,
    #: 2026-11-17: a set for each class, switched with a dropdown). Saving a set adds
    #: a row with the same key; its newest row is the set. "" is the set every bank
    #: made before sets belongs to.
    set_key = Column(String(16), nullable=False, default="")
    #: A set the teacher removed: its rows stay, as answers point at them.
    removed = Column(Integer, nullable=False, default=0)


class CheckSettings(Base):
    """A teacher's timing and penalty for the Python check. Their students follow them."""
    __tablename__ = "gameide_check_settings"

    teacher_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    every_seconds = Column(Integer, nullable=False)
    strikes_out = Column(Integer, nullable=False)
    lock_seconds = Column(Integer, nullable=False)
    #: The question set their students get (CheckBank.set_key).
    active_set = Column(String(16), nullable=False, default="")
    #: 1: no questions for their students, or for anyone playing their games (the teacher's
    #: ask, 2026-12-04: a switch to turn the check off).
    questions_off = Column(Integer, nullable=False, default=0)


class CheckState(Base):
    """Where one person is with the Python check, across every showcase game:
    otherwise reloading, or going to another game, would start the clock again."""
    __tablename__ = "gameide_check_state"

    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    due_at = Column(DateTime, nullable=True)     # unused since 2026-11-08: the clock is play_left now
    #: Seconds of PLAYING left before the next question (only playing counts: the
    #: teacher's choice, 2026-11-08), and when the page last reported playing.
    play_left = Column(Float, nullable=True)
    ticked_at = Column(DateTime, nullable=True)
    #: The question they were asked and haven't answered: asked again until they do.
    pending = Column(String(12), nullable=False, default="")
    strikes = Column(Integer, nullable=False, default=0)
    locked_until = Column(DateTime, nullable=True)
    #: Questions asked lately, so the same one doesn't come straight back.
    recent = Column(Text, nullable=False, default="[]")


class CheckAnswer(Base):
    """One answer to a Python check question: what the teacher's report counts."""
    __tablename__ = "gameide_check_answers"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    bank_id = Column(Integer, ForeignKey("gameide_check_banks.id"), index=True, nullable=False)
    slug = Column(String(16), nullable=False, default="")
    qid = Column(String(12), nullable=False, default="")
    correct = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False)


class PublishedAsset(Base):
    """One of a published game's files (see Published). Like GameAsset's:
    its own bytes, or `same_as` a gameide_assets row holding them. A
    published row is never a holder for anything: these are deleted on every
    publish and unpublish, so a pointer to one would break."""
    __tablename__ = "gameide_published_assets"
    __table_args__ = (UniqueConstraint("published_id", "asset_id", name="uq_gameide_published_asset"),)

    id = Column(Integer, primary_key=True)
    published_id = Column(Integer, ForeignKey("gameide_published.id"), index=True, nullable=False)
    asset_id = Column(String(32), nullable=False)
    content_type = Column(String(40), nullable=False)
    data = Column(LargeBinary, nullable=True)
    size = Column(Integer, nullable=False, default=0)
    hash = Column(String(64), nullable=True)
    same_as = Column(Integer, ForeignKey("gameide_assets.id"), index=True, nullable=True)


class Like(Base):
    __tablename__ = "gameide_likes"
    __table_args__ = (UniqueConstraint("published_id", "user_id", name="uq_gameide_like"),)

    id = Column(Integer, primary_key=True)
    published_id = Column(Integer, ForeignKey("gameide_published.id"), index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)


class HighScore(Base):
    """A student's best score in one published game: what the play page's boards show (publishing.py)."""
    __tablename__ = "gameide_high_scores"
    __table_args__ = (UniqueConstraint("published_id", "user_id", name="uq_gameide_high_score"),)

    id = Column(Integer, primary_key=True)
    published_id = Column(Integer, ForeignKey("gameide_published.id"), index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    score = Column(BigInteger, nullable=False, default=0)
    updated_at = Column(DateTime, nullable=False, default=now)


class BoardScore(Base):
    """A student's best on one of a game's OTHER boards (high_score(n, "Unlimited"): the kids'
    ask, 2026-12-04, Thin Air's unlimited mode beside its daily one). Each must be named in
    the published game's settings.scoreboard.boards. The game's own board stays HighScore."""
    __tablename__ = "gameide_board_scores"
    __table_args__ = (UniqueConstraint("published_id", "user_id", "board", name="uq_gameide_board_score"),)

    id = Column(Integer, primary_key=True)
    published_id = Column(Integer, ForeignKey("gameide_published.id"), index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    board = Column(String(24), nullable=False)
    score = Column(BigInteger, nullable=False, default=0)
    updated_at = Column(DateTime, nullable=False, default=now)


class RaidBase(Base):
    """A player's kingdom in a raid game (raid_share in a published game: raids.py), as
    the server last had it: its buildings (cleaned: kinds, places, levels and nothing
    else), the gold and food in it, and the server's own count of their trophies and
    their shield. Others are matched against it while its owner is away."""
    __tablename__ = "gameide_raid_bases"
    __table_args__ = (UniqueConstraint("published_id", "user_id", name="uq_gameide_raid_base"),)

    id = Column(Integer, primary_key=True)
    published_id = Column(Integer, ForeignKey("gameide_published.id"), index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    buildings = Column(Text, nullable=False, default="[]")
    gold = Column(BigInteger, nullable=False, default=0)
    food = Column(BigInteger, nullable=False, default=0)
    power = Column(Integer, nullable=False, default=1)          # the game's own measure (Highmoor: keep level)
    trophies = Column(Integer, nullable=False, default=0)
    shield_until = Column(DateTime, nullable=True)
    updated_at = Column(DateTime, nullable=False, default=now)


class Raid(Base):
    """One raid: found (a defender picked, their kingdom as it was, the loot on offer and
    the trophies at stake, all decided here) and then finished (the result the attacker's
    game sent, checked against the offer). The defender's game is told of it, takes the
    loss off its own save, and can watch it (the replay: when each troop went down)."""
    __tablename__ = "gameide_raids"

    id = Column(Integer, primary_key=True)
    published_id = Column(Integer, ForeignKey("gameide_published.id"), index=True, nullable=False)
    attacker_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    defender_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    buildings = Column(Text, nullable=False, default="[]")
    offer_gold = Column(BigInteger, nullable=False, default=0)
    offer_food = Column(BigInteger, nullable=False, default=0)
    win = Column(Integer, nullable=False, default=0)            # trophies for three stars
    lose = Column(Integer, nullable=False, default=0)           # trophies lost with none
    stars = Column(Integer, nullable=True)                      # None until finished
    percent = Column(Integer, nullable=False, default=0)
    gold = Column(BigInteger, nullable=False, default=0)
    food = Column(BigInteger, nullable=False, default=0)
    trophies = Column(Integer, nullable=False, default=0)       # the attacker's change (the defender's is minus it)
    replay = Column(Text, nullable=False, default="[]")
    seen = Column(Integer, nullable=False, default=0)           # the defender's game has taken the loss
    created_at = Column(DateTime, nullable=False, default=now)
    finished_at = Column(DateTime, nullable=True)


class Alliance(Base):
    """Players of a raid game at one school, banded together (alliances.py). Its name is two
    word numbers and its banner a number: the game turns them into words and colours, so no
    typed name reaches anyone."""
    __tablename__ = "gameide_alliances"

    id = Column(Integer, primary_key=True)
    published_id = Column(Integer, ForeignKey("gameide_published.id"), index=True, nullable=False)
    word1 = Column(Integer, nullable=False, default=0)
    word2 = Column(Integer, nullable=False, default=0)
    banner = Column(Integer, nullable=False, default=0)
    founder_id = Column(Integer, ForeignKey("users.id"), nullable=False)    # the school it belongs to is theirs
    leader_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, nullable=False, default=now)


class AllianceMember(Base):
    """One player in one alliance (one alliance a game per player)."""
    __tablename__ = "gameide_alliance_members"
    __table_args__ = (UniqueConstraint("published_id", "user_id", name="uq_gameide_alliance_member"),)

    id = Column(Integer, primary_key=True)
    alliance_id = Column(Integer, ForeignKey("gameide_alliances.id"), index=True, nullable=False)
    published_id = Column(Integer, ForeignKey("gameide_published.id"), index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    joined_at = Column(DateTime, nullable=False, default=now)


class AllianceRequest(Base):
    """A member asking their alliance for troops: so much room."""
    __tablename__ = "gameide_alliance_requests"

    id = Column(Integer, primary_key=True)
    alliance_id = Column(Integer, ForeignKey("gameide_alliances.id"), index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    room = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=now)


class AllianceGift(Base):
    """Troops given to a request; `taken` once the asker's game has put them in its army."""
    __tablename__ = "gameide_alliance_gifts"

    id = Column(Integer, primary_key=True)
    request_id = Column(Integer, ForeignKey("gameide_alliance_requests.id"), index=True, nullable=False)
    from_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    to_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    kind = Column(String(24), nullable=False)
    count = Column(Integer, nullable=False, default=1)
    space = Column(Integer, nullable=False, default=1)
    taken = Column(Integer, nullable=False, default=0)


class AllianceMessage(Base):
    """A message in an alliance: one of the game's phrases, by number (never typed words)."""
    __tablename__ = "gameide_alliance_messages"

    id = Column(Integer, primary_key=True)
    alliance_id = Column(Integer, ForeignKey("gameide_alliances.id"), index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    phrase = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=now)


class GameSave(Base):
    """What a signed-in player's game saved (save_set) in one published game, so it
    follows them to another computer, and outlives the browser (the teacher's ask,
    2026-11-16: "they can play at home, or if we update the game they don't lose
    their progress"). The browser keeps its own copy too; `at` is when the game
    wrote this one (the player's clock, in ms), and the newer of the two is played.
    Publishing again keeps the game's id, so an update keeps everyone's saves."""
    __tablename__ = "gameide_game_saves"
    __table_args__ = (UniqueConstraint("published_id", "user_id", name="uq_gameide_game_save"),)

    id = Column(Integer, primary_key=True)
    published_id = Column(Integer, ForeignKey("gameide_published.id"), index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    data = Column(Text, nullable=False, default="{}")
    size = Column(Integer, nullable=False, default=0)
    at = Column(BigInteger, nullable=False, default=0)
    updated_at = Column(DateTime, nullable=False, default=now)


MAX_SAVE_BYTES = 512_000        # one game's save for one player: a whole farm town fits many times over

# ---------------------------------------------------------------- multiplayer rooms (multiplayer.py)
# A room lives as long as someone is in it, and a while after (multiplayer.py
# deletes the idle ones), so these tables stay small. Times are epoch seconds
# (time.time()): a sync compares them several times a second, and floats need
# no timezone.

class NetRoom(Base):
    """A room in one published game, for one GameIDE class: joined by its code."""
    __tablename__ = "gameide_net_rooms"
    __table_args__ = (UniqueConstraint("published_id", "code", name="uq_gameide_net_room"),)

    id = Column(Integer, primary_key=True)
    published_id = Column(Integer, ForeignKey("gameide_published.id"), index=True, nullable=False)
    class_id = Column(Integer, nullable=False)
    code = Column(String(8), nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    active_at = Column(Float, nullable=False, default=0)
    # Made by "Find me a match" and still waiting for its second player (multiplayer.match).
    matching = Column(Integer, nullable=False, default=0)


class NetPlayer(Base):
    """One person in a room. `token` is what their page syncs with; `state` is the
    last thing their game sent (JSON), kept so coming back picks up where they were."""
    __tablename__ = "gameide_net_players"
    __table_args__ = (UniqueConstraint("room_id", "user_id", name="uq_gameide_net_player"),)

    id = Column(Integer, primary_key=True)
    room_id = Column(Integer, ForeignKey("gameide_net_rooms.id"), index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    token = Column(String(48), unique=True, index=True, nullable=False)
    number = Column(Integer, nullable=False)
    name = Column(String(30), nullable=False)
    state = Column(Text, nullable=False, default="{}")
    away = Column(Integer, nullable=False, default=0)
    seen_at = Column(Float, nullable=False, default=0)


class NetMessage(Base):
    """A one-off message to everyone else in a room (net_shout), or to one player (net_tell): kept a few seconds."""
    __tablename__ = "gameide_net_messages"

    id = Column(Integer, primary_key=True)
    room_id = Column(Integer, ForeignKey("gameide_net_rooms.id"), index=True, nullable=False)
    sender = Column(Integer, nullable=False)   # the player's number
    to_number = Column(Integer, nullable=True)  # net_tell: only this player gets it; None is everyone
    data = Column(Text, nullable=False)
    sent_at = Column(Float, nullable=False, default=0)

class Report(Base):
    """Someone's "Report" on a game. Its owner's teachers and the admins see it until handled."""
    __tablename__ = "gameide_reports"

    id = Column(Integer, primary_key=True)
    published_id = Column(Integer, ForeignKey("gameide_published.id"), index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    reason = Column(String(500), nullable=False)
    handled = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=now)


class ClassSettings(Base):
    """GameIDE's own settings for a class (the classes table is shared with
    PyIDE and the other editors, so nothing GameIDE-only goes on it)."""
    __tablename__ = "gameide_class_settings"

    id = Column(Integer, primary_key=True)
    class_id = Column(Integer, unique=True, nullable=False)
    #: Students' public games go up without waiting for approval.
    auto_approve = Column(Integer, nullable=False, default=0)


# ---------------------------------------------------------------- classes (Phase 10)
# Classes, rosters, assignments and turning in are the shared tables PyIDE
# made (accounts.Course, Enrollment, ClassItem, Assignment, Submission,
# ClassroomLink, ClassroomPost), every row GameIDE writes carrying
# app="gameide". What those can't hold — a game isn't a map of text files —
# is here: which project an assignment starts from, whose copy of it each
# student is working in, and the comments on them.


class AssignmentGame(Base):
    """The game side of one assignment (accounts.Assignment, app "gameide").

    `starter_id` is a project the TEACHER owns, copied from the game they
    chose when they made the assignment — a copy, as PyIDE's starter code is,
    so they can carry on changing their own game without changing what the
    class was given. They edit the starter like any game ("Edit starter");
    students who haven't opened the assignment yet get it as it is then.
    It is kept off the teacher's My Games, where it would look like a stray
    duplicate (app.py, list_projects).

    `due_at` is UTC, or NULL for none. The shared Assignment has no due date
    (PyIDE sends one to Classroom only when posting); a game assignment
    shows it on the class page, so it is kept.
    """
    __tablename__ = "gameide_assignment_games"

    id = Column(Integer, primary_key=True)
    assignment_id = Column(Integer, ForeignKey("assignments.id"), unique=True, nullable=False)
    starter_id = Column(Integer, ForeignKey("gameide_projects.id"), nullable=False)
    due_at = Column(DateTime, nullable=True)


class AssignmentWork(Base):
    """A student's own copy of an assignment's game: an ordinary project of
    theirs (on their My Games too), found again by (assignment, student) —
    so opening the assignment's link a second time goes back to the same
    game instead of making another, which was the whole problem PyIDE's
    Draft solved. Their teacher may read it (classes.can_read); only they
    can change it."""
    __tablename__ = "gameide_assignment_work"
    __table_args__ = (UniqueConstraint("assignment_id", "owner_id", name="uq_gameide_work"),)

    id = Column(Integer, primary_key=True)
    assignment_id = Column(Integer, ForeignKey("assignments.id"), index=True, nullable=False)
    owner_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    project_id = Column(Integer, ForeignKey("gameide_projects.id"), unique=True, nullable=False)
    created_at = Column(DateTime, nullable=False, default=now)


class Comment(Base):
    """A comment on a student's game: the teacher's, or the student's reply.

    `seen` is whether the OTHER side has read it — the student, for the
    teacher's comments; the teacher, for replies — which is what the
    "new comments" counts on the class and assignment pages are.
    """
    __tablename__ = "gameide_comments"

    id = Column(Integer, primary_key=True)
    project_id = Column(Integer, ForeignKey("gameide_projects.id"), index=True, nullable=False)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    text = Column(Text, nullable=False)
    seen = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=now)


# ---------------------------------------------------------------- tutorials (Phase 11b)

class Tutorial(Base):
    """A tutorial a teacher wrote: markdown with a header and one step per
    `---` slide (frontend/src/tutorials/tutorial.ts has the format). The
    built-in ones aren't rows — they're files the editor ships with
    (frontend/public/tutorials) — so a teacher can't change or lose them.

    visibility: "private" (its author only), "classes" (the students of its
    author's GameIDE classes), or "site" (everyone; only an admin can set it).
    """
    __tablename__ = "gameide_tutorials"

    id = Column(Integer, primary_key=True)
    slug = Column(String(16), unique=True, index=True, nullable=False)
    owner_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    title = Column(String(200), nullable=False, default="")
    level = Column(String(60), nullable=False, default="")
    markdown = Column(Text, nullable=False, default="")
    visibility = Column(String(12), nullable=False, default="private")
    created_at = Column(DateTime, nullable=False, default=now)
    updated_at = Column(DateTime, nullable=False, default=now)


def tutorial_of(text: str):
    """The tutorial a game is following and how far it has got, from the
    game's own JSON ({key, step, steps, title}), or None."""
    try:
        t = json.loads(text).get("tutorial")
    except ValueError:
        return None
    return t if isinstance(t, dict) and isinstance(t.get("key"), str) else None


def icon_asset(text: str):
    """A game's picture on "My games": the first frame of its sprite named
    "icon" (microStudio's convention), or None. The same rule as projectIcon
    in store/project.ts, for games kept only in the browser."""
    try:
        sprites = json.loads(text).get("sprites") or []
    except ValueError:
        return None
    for s in sprites:
        if str(s.get("name", "")).lower() == "icon" and s.get("frames"):
            return s["frames"][0]
    return None


def project_asset_ids(data: dict) -> list:
    """Every file a project uses — the same list as project.ts assetIds."""
    ids = []
    for s in data.get("sprites") or []:
        ids += [f for f in s.get("frames") or [] if isinstance(f, str)]
    for key, field in (("tilesets", "image"), ("sounds", "asset"), ("fonts", "asset")):
        ids += [r[field] for r in data.get(key) or [] if isinstance(r.get(field), str)]
    return list(dict.fromkeys(ids))



class HiddenBuiltin(Base):
    """A built-in tutorial an admin took off the public Learn page. The
    built-ins are files the editor ships with, the same for every site, so
    whether one is shown is kept here: a row is "hidden", no row is "on the
    Learn page". It still opens by its key (builtin:<name>), so a student's
    game started from it, and an assignment made from it, carry on."""
    __tablename__ = "gameide_hidden_builtins"

    key = Column(String(40), primary_key=True)
    hidden_at = Column(DateTime, nullable=False, default=now)

def create_all(engine):
    """accounts.create_all, which now also makes the tables above; then the
    columns added since, which it never adds to a table that already exists."""
    accounts.create_all(engine)
    from sqlalchemy import inspect, text
    if "showcase" not in {c["name"] for c in inspect(engine).get_columns("gameide_published")}:
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE gameide_published ADD COLUMN showcase INTEGER NOT NULL DEFAULT 0"))
    have = {c["name"] for c in inspect(engine).get_columns("gameide_check_state")}
    with engine.begin() as conn:
        if "play_left" not in have:
            conn.execute(text("ALTER TABLE gameide_check_state ADD COLUMN play_left FLOAT"))
        if "ticked_at" not in have:
            conn.execute(text("ALTER TABLE gameide_check_state ADD COLUMN ticked_at TIMESTAMP"))
    have = {c["name"] for c in inspect(engine).get_columns("gameide_check_banks")}
    with engine.begin() as conn:
        if "set_key" not in have:
            conn.execute(text("ALTER TABLE gameide_check_banks ADD COLUMN set_key VARCHAR(16) NOT NULL DEFAULT ''"))
        if "removed" not in have:
            conn.execute(text("ALTER TABLE gameide_check_banks ADD COLUMN removed INTEGER NOT NULL DEFAULT 0"))
    have = {c["name"] for c in inspect(engine).get_columns("gameide_check_settings")}
    with engine.begin() as conn:
        if "active_set" not in have:
            conn.execute(text("ALTER TABLE gameide_check_settings ADD COLUMN active_set VARCHAR(16) NOT NULL DEFAULT ''"))
        if "questions_off" not in have:
            conn.execute(text("ALTER TABLE gameide_check_settings ADD COLUMN questions_off INTEGER NOT NULL DEFAULT 0"))
    if "to_number" not in {c["name"] for c in inspect(engine).get_columns("gameide_net_messages")}:
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE gameide_net_messages ADD COLUMN to_number INTEGER"))
    if "matching" not in {c["name"] for c in inspect(engine).get_columns("gameide_net_rooms")}:
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE gameide_net_rooms ADD COLUMN matching INTEGER NOT NULL DEFAULT 0"))
    # Each file stored once (GameAsset). Adding nullable columns and dropping
    # NOT NULL are both instant in Postgres: no row is rewritten here. The
    # bytes are moved by tools/pack_assets.py, run by hand, never at start-up:
    # two workers would both try, and it reads hundreds of MB.
    for table in ("gameide_assets", "gameide_published_assets"):
        have = {c["name"] for c in inspect(engine).get_columns(table)}
        # IF NOT EXISTS where Postgres has it: two processes starting at once
        # would otherwise both add the column, and the second would fail to boot.
        maybe = "IF NOT EXISTS " if engine.dialect.name == "postgresql" else ""
        with engine.begin() as conn:
            if "hash" not in have:
                conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {maybe}hash VARCHAR(64)"))
            if "same_as" not in have:
                conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {maybe}same_as INTEGER REFERENCES gameide_assets(id)"))
            if engine.dialect.name == "postgresql":
                conn.execute(text(f"ALTER TABLE {table} ALTER COLUMN data DROP NOT NULL"))
                conn.execute(text(f"CREATE INDEX IF NOT EXISTS ix_{table}_same_as ON {table} (same_as)"))
        if table == "gameide_assets" and engine.dialect.name == "postgresql":
            with engine.begin() as conn:
                conn.execute(text("CREATE INDEX IF NOT EXISTS ix_gameide_assets_hash ON gameide_assets (hash)"))
    if engine.dialect.name == "sqlite":
        _sqlite_data_nullable(engine)


def _sqlite_data_nullable(engine):
    """SQLite can't drop NOT NULL, so a local database from before 2026-12-31
    has its two asset tables rebuilt once, rows and ids kept. Without it the
    first pointer row (a file uploaded twice) fails there, and only there:
    Render's Postgres drops the constraint in place above."""
    from sqlalchemy import text
    for model in (GameAsset, PublishedAsset):
        t = model.__tablename__
        with engine.connect() as conn:
            if not any(r[1] == "data" and r[3] for r in conn.execute(text(f"PRAGMA table_info({t})"))):
                continue
        cols = ", ".join(c.name for c in model.__table__.columns)
        with engine.begin() as conn:
            # Keep other tables' references pointing at the name, not at the old
            # copy being renamed away (SQLite rewrites them otherwise).
            conn.execute(text("PRAGMA legacy_alter_table = ON"))
            for (name,) in conn.execute(text("SELECT name FROM sqlite_master WHERE type = 'index' AND tbl_name = :t "
                                             "AND sql IS NOT NULL"), {"t": t}).all():
                conn.execute(text(f'DROP INDEX "{name}"'))
            conn.execute(text(f"ALTER TABLE {t} RENAME TO {t}_before_once"))
            model.__table__.create(conn)
            conn.execute(text(f"INSERT INTO {t} ({cols}) SELECT {cols} FROM {t}_before_once"))
            conn.execute(text(f"DROP TABLE {t}_before_once"))
            conn.execute(text("PRAGMA legacy_alter_table = OFF"))


def file_hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def stored_fields(db, data: bytes) -> dict:
    """The columns for a new asset row holding `data`: a pointer to the row
    that already holds these bytes, or the bytes themselves if none does."""
    h = file_hash(data)
    holder = (db.query(GameAsset.id).filter(GameAsset.hash == h, GameAsset.data.isnot(None))
              .order_by(GameAsset.id).limit(1).scalar())
    if holder is not None:
        return {"hash": h, "data": None, "same_as": holder}
    return {"hash": h, "data": data, "same_as": None}


def asset_bytes(db, row) -> bytes:
    """A GameAsset's or PublishedAsset's bytes, wherever they are kept."""
    if row.same_as is None:
        return bytes(row.data)
    return bytes(db.query(GameAsset.data).filter(GameAsset.id == row.same_as).scalar())


# ---------------------------------------------------------------- storing each file once
# Moving the rows from before 2026-12-31 onto one copy of each file, and
# clearing out the files of long-deleted games. Both run by hand from
# tools/pack_assets.py against the real database; the tests run them on SQLite.
#
# IN SMALL BATCHES, EACH SAVED ON ITS OWN, deciding everything by reading
# first. The first version did it in three statements in one transaction:
# Postgres had to log every changed row and keep every old one until the
# end, and on 2026-12-31 that filled Render's disk mid-way ("could not write
# to file pg_wal/...: No space left on device") and took the database down
# until its storage was raised. A batch is a few hundred rows; between
# batches `between()` is called (the tool vacuums, so the space a batch
# freed is reused by the next, checks the size against the disk, and
# pauses), and the work can be stopped at any batch and run again.

BATCH = 500


def _fingerprints(conn, table, pg):
    """(id, stored hash, real hash) of every row of `table` holding bytes.
    Only reads: Postgres works the hash out where the bytes are."""
    from sqlalchemy import text
    if pg:
        return conn.execute(text(f"SELECT id, hash, encode(sha256(data), 'hex') FROM {table} "
                                 "WHERE data IS NOT NULL ORDER BY id")).all()
    rows = conn.execute(text(f"SELECT id, hash, data FROM {table} WHERE data IS NOT NULL ORDER BY id")).all()
    return [(i, h, file_hash(bytes(d))) for i, h, d in rows]


def _in_batches(engine, statement, params, between, size=BATCH):
    from sqlalchemy import text
    done = 0
    for k in range(0, len(params), size):
        chunk = params[k:k + size]
        with engine.begin() as conn:
            conn.execute(text(statement), chunk)
        done += len(chunk)
        if between:
            between(statement.split()[1], done, len(params))
    return done


def pack_assets(engine, between=None, size=BATCH) -> dict:
    """Every row whose bytes another gameide_assets row already holds gives
    them up and points there instead. The lowest id holding each file keeps
    it. Safe to stop at any batch and to run again (the second time it finds
    nothing to do), and while the site is up: every row is holder or pointer
    at every moment, and copies are pointed at a holder before the row they
    pointed at stops holding."""
    from sqlalchemy import text
    pg = engine.dialect.name == "postgresql"
    with engine.connect() as conn:
        assets = _fingerprints(conn, "gameide_assets", pg)
        published = _fingerprints(conn, "gameide_published_assets", pg)
        pointing = {t: conn.execute(text(f"SELECT id, same_as FROM {t} WHERE same_as IS NOT NULL")).all()
                    for t in ("gameide_assets", "gameide_published_assets")}
    holder = {}
    for i, _, h in assets:
        holder.setdefault(h, i)
    gives_up = {i: holder[h] for i, _, h in assets if holder[h] != i}
    # 1. Copies that point at a row about to give its bytes up are pointed on
    #    first, straight at the holder, while both still read the same.
    for t, rows in pointing.items():
        moves = [{"i": i, "s": gives_up[s]} for i, s in rows if s in gives_up]
        _in_batches(engine, f"UPDATE {t} SET same_as = :s WHERE id = :i", moves, between, size)
    # 2. Holders get their fingerprint (the lookup new uploads use).
    _in_batches(engine, "UPDATE gameide_assets SET hash = :h WHERE id = :i",
                [{"i": i, "h": h} for i, old, h in assets if holder[h] == i and old != h], between, size)
    # 3. Every other copy gives its bytes up and points at its holder.
    out = {"assets": _in_batches(engine, "UPDATE gameide_assets SET hash = :h, same_as = :s, data = NULL WHERE id = :i",
                                 [{"i": i, "h": h, "s": holder[h]} for i, _, h in assets if holder[h] != i], between, size)}
    _in_batches(engine, "UPDATE gameide_published_assets SET hash = :h WHERE id = :i",
                [{"i": i, "h": h} for i, old, h in published if h not in holder and old != h], between, size)
    out["published"] = _in_batches(
        engine, "UPDATE gameide_published_assets SET hash = :h, same_as = :s, data = NULL WHERE id = :i",
        [{"i": i, "h": h, "s": holder[h]} for i, _, h in published if h in holder], between, size)
    return out


def deleted_game_files(engine, days=30, delete=False, before_delete=None, between=None, size=BATCH) -> dict:
    """The files of games deleted from My Games more than `days` ago that
    nothing needs: not an assignment's starter, not a student's assignment
    work, no turned-in or graded version (a turn-in must always open with its
    pictures), and not holding the bytes for any row that stays. The project
    rows stay (a game can still be brought back, without those files). Worked
    out by reading only; with delete=True those rows then go, in batches,
    copies before the holders they point at. Returns rows and bytes held."""
    from datetime import timedelta
    from sqlalchemy import text
    cutoff = now() - timedelta(days=days)
    with engine.connect() as conn:
        rows = conn.execute(text(
            "SELECT a.id, a.same_as, CASE WHEN a.data IS NULL THEN 0 ELSE a.size END FROM gameide_assets a "
            "JOIN gameide_projects p ON p.id = a.project_id "
            "WHERE p.deleted_at IS NOT NULL AND p.deleted_at < :cutoff "
            "AND p.id NOT IN (SELECT starter_id FROM gameide_assignment_games) "
            "AND p.id NOT IN (SELECT project_id FROM gameide_assignment_work) "
            "AND p.id NOT IN (SELECT project_id FROM gameide_versions WHERE kind IN ('turned-in', 'graded'))"),
            {"cutoff": cutoff}).all()
        refs = [(t, i, s) for t in ("gameide_assets", "gameide_published_assets")
                for i, s in conn.execute(text(f"SELECT id, same_as FROM {t} WHERE same_as IS NOT NULL")).all()]
    go = {i for i, _, _ in rows}
    while True:   # a holder stays if anything that stays points at it
        needed = {s for t, i, s in refs if s in go and (t != "gameide_assets" or i not in go)}
        if not needed:
            break
        go -= needed
    held = sum(b for i, _, b in rows if i in go)
    order = [i for i, s, _ in rows if i in go and s is not None] + [i for i, s, _ in rows if i in go and s is None]
    if delete:
        for k in range(0, len(order), size):
            chunk = order[k:k + size]
            with engine.begin() as conn:
                if before_delete:
                    before_delete(conn, chunk)     # tools/pack_assets.py keeps a copy first
                conn.execute(text("DELETE FROM gameide_assets WHERE id IN (%s)" % ",".join(str(int(i)) for i in chunk)))
            if between:
                between("gameide_assets", min(k + size, len(order)), len(order))
    return {"rows": len(go), "bytes": held}
