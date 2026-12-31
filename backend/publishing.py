"""
Publishing: playable links, the class gallery, Explore, likes, remixes,
reports and the approval queue (gamestore.Published and its tables).

Who may see a game, in one place (`_viewable`):
  unlisted   anyone with the link
  class      signed in, and its owner, a member of its class (enrolled by
             email, as PyIDE's rosters are), that class's teacher, or an admin
  public     anyone; listed on Explore only once a teacher (or an admin)
             approves it, or straight away from a teacher or an auto-approve
             class. Until then it plays like unlisted.
  taken down only its owner and its moderators
  showcase   play only (no remix), and it stops for Python questions
             (pycheck.py), signed in or not: a guest's questions are kept in
             their session

A game's moderators are the teachers of any class its owner is enrolled in,
and the admins (ADMIN_EMAILS, an environment variable like TEACHER_EMAILS,
so nobody can make themselves one through the site).

Privacy (the spec's FERPA section): a page shows a game's title and the
author name chosen when publishing — a first name by default — never an
email. Explore lists nothing but approved public games.
"""
import base64
import json
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import os
import re
import secrets
import threading
from collections import OrderedDict

from flask import Blueprint, Response, abort, jsonify, make_response, request, session
from sqlalchemy import case, func, insert, literal, null, or_, select
from sqlalchemy.exc import IntegrityError

import accounts
import gamestore
from accounts import now
from gamestore import BoardScore, ClassSettings, GameAsset, GameProject, GameSave, HighScore, Like, Published, PublishedAsset, Report

bp = Blueprint("publishing", __name__)

#: The classes table is shared by PyIDE, WebIDE, FlaskIDE and GameIDE, each
#: class belonging to one (its `app`). A teacher brings the classes that use
#: GameIDE into GameIDE; only those count here — never a student's PyIDE
#: class, or a teacher's web design class.
APP_NAME = "gameide"


def _courses(db):
    return db.query(accounts.Course).filter(accounts.Course.app == APP_NAME)

# Set by init(): the app's database session factory and its signed-in user.
_db = None
_current_user = None


def init(app, session_factory, current_user):
    global _db, _current_user
    _db, _current_user = session_factory, current_user
    app.register_blueprint(bp)


def err(message, status):
    return jsonify(error=message), status


def fail(message, status):
    abort(make_response(jsonify(error=message), status))


def admin_emails():
    return [e.strip().lower() for e in os.environ.get("ADMIN_EMAILS", "").split(",") if e.strip()]


def is_admin(user) -> bool:
    return bool(user) and user.email.lower() in admin_emails()


def is_teacher(user) -> bool:
    return bool(user) and accounts.is_teacher(user.email)


def _need_user(db):
    user = _current_user(db)
    if user is None:
        fail("Sign in first.", 401)
    return user


# ---------------------------------------------------------------- classes and moderators

def classes_of(db, user):
    """GameIDE's classes a user is in (enrolled by email) or teaches."""
    if user is None:
        return []
    enrolled = (_courses(db).join(accounts.Enrollment, accounts.Enrollment.class_id == accounts.Course.id)
                .filter(func.lower(accounts.Enrollment.email) == user.email.lower()).all())
    taught = _courses(db).filter_by(teacher_id=user.id).all()
    return list({c.id: c for c in enrolled + taught}.values())


def _member(db, user, class_id) -> bool:
    return any(c.id == class_id for c in classes_of(db, user))


def _teachers_of(db, owner_id):
    """Ids of the teachers of every GameIDE class the owner is enrolled in."""
    owner = db.query(accounts.User).get(owner_id)
    if owner is None:
        return set()
    rows = (db.query(accounts.Course.teacher_id).join(accounts.Enrollment, accounts.Enrollment.class_id == accounts.Course.id)
            .filter(func.lower(accounts.Enrollment.email) == owner.email.lower(), accounts.Course.app == APP_NAME).all())
    return {r.teacher_id for r in rows}


def moderates(db, user, pub) -> bool:
    return bool(user) and (is_admin(user) or user.id in _teachers_of(db, pub.owner_id))


def _viewable(db, pub, user):
    """None if this person may play the game; otherwise (message, status) saying why not."""
    owner = user is not None and user.id == pub.owner_id
    if pub.taken_down and not (owner or moderates(db, user, pub)):
        return ("This game was taken down by a teacher.", 404)
    # A showcase game stops for Python questions. Guests play it too (the teacher's
    # choice, 2026-11-07): their place in the questions is kept in their session
    # (pycheck.GuestState).
    if pub.visibility == "class" and not owner:
        if user is None:
            return ("This game is for a class. Sign in to play it.", 401)
        if not (_member(db, user, pub.class_id) or moderates(db, user, pub)):
            return ("This game is only for its class.", 403)
    return None


def _pub_or_404(db, slug):
    pub = db.query(Published).filter_by(slug=slug).first()
    if pub is None:
        fail("There's no game here. It may have been unpublished.", 404)
    return pub


def _first_name(user) -> str:
    return (user.first_name or (user.name or "").split(" ")[0] or "A student")[:30]


# ---------------------------------------------------------------- publishing a project

def _clean_author(text, user):
    text = re.sub(r"\s+", " ", str(text or "")).strip()[:30]
    # A display name, not an address or a link.
    if not text or "@" in text or "/" in text:
        return _first_name(user)
    return text


def _settings(pub):
    return {
        "id": pub.slug,
        "url": f"/play/{pub.slug}",
        "title": pub.title,
        "description": pub.description,
        "author": pub.author,
        "tags": [t for t in pub.tags.split(",") if t],
        "allowRemix": bool(pub.allow_remix),
        "showcase": bool(pub.showcase),
        "visibility": pub.visibility,
        "classId": pub.class_id,
        "status": pub.status,
        "takenDown": bool(pub.taken_down),
        "takedownNote": pub.takedown_note,
        "updated": pub.updated_at.isoformat() + "Z",
    }


@bp.get("/api/projects/<slug>/publish")
def publish_settings(slug):
    db = _db()
    try:
        user = _need_user(db)
        p = _own(db, user, slug)
        pub = db.query(Published).filter_by(project_id=p.id).first()
        return jsonify(
            published=_settings(pub) if pub else None,
            classes=[{"id": c.id, "name": c.name} for c in classes_of(db, user)],
            author=_first_name(user),
            tags=gamestore.TAGS,
            teacher=is_teacher(user) or is_admin(user),
            # Their other published games, any of which this one can be published in
            # place of (publish's `replace`), keeping its link, scores and saves.
            others=[{"id": o.slug, "title": o.title} for o in db.query(Published)
                    .filter(Published.owner_id == user.id, Published.id != (pub.id if pub else -1))
                    .order_by(Published.updated_at.desc()).all()],
        )
    finally:
        db.close()


def _merge(db, src, dst):
    """Everything players have in `src` goes to `dst`, then `src` goes: a new version of a
    game, published by itself, put in place of the old one. Each player keeps their best
    score and their newer save; likes and plays are added together."""
    lowest, _ = _score_rules(dst)
    for h in db.query(HighScore).filter_by(published_id=src.id).all():
        d = db.query(HighScore).filter_by(published_id=dst.id, user_id=h.user_id).first()
        if d is None:
            h.published_id = dst.id
            continue
        if (h.score < d.score) if lowest else (h.score > d.score):
            d.score, d.updated_at = h.score, h.updated_at
        db.delete(h)
    for h in db.query(BoardScore).filter_by(published_id=src.id).all():
        lowest_b, _ = _score_rules(dst, h.board)
        d = db.query(BoardScore).filter_by(published_id=dst.id, user_id=h.user_id, board=h.board).first()
        if d is None:
            h.published_id = dst.id
            continue
        if (h.score < d.score) if lowest_b else (h.score > d.score):
            d.score, d.updated_at = h.score, h.updated_at
        db.delete(h)
    import raids
    raids.merge(db, src, dst)
    import alliances
    alliances.merge(db, src, dst)
    for g in db.query(GameSave).filter_by(published_id=src.id).all():
        d = db.query(GameSave).filter_by(published_id=dst.id, user_id=g.user_id).first()
        if d is None:
            g.published_id = dst.id
            continue
        if g.at > d.at:
            d.data, d.size, d.at, d.updated_at = g.data, g.size, g.at, g.updated_at
        db.delete(g)
    for like in db.query(Like).filter_by(published_id=src.id).all():
        if db.query(Like).filter_by(published_id=dst.id, user_id=like.user_id).first() is None:
            like.published_id = dst.id
        else:
            db.delete(like)
    dst.plays = (dst.plays or 0) + (src.plays or 0)
    db.flush()
    _delete(db, src)
    db.flush()


def _own(db, user, slug):
    p = db.query(GameProject).filter_by(slug=slug).first()
    if p is None or p.deleted_at is not None:
        fail("There is no project here.", 404)
    if p.owner_id != user.id:
        fail("That project belongs to someone else.", 403)
    return p


def _thumbnail(data_url):
    if not data_url:
        return None
    m = re.match(r"^data:image/png;base64,([A-Za-z0-9+/=]+)$", str(data_url))
    if not m:
        fail("The game's picture must be a PNG.", 400)
    raw = base64.b64decode(m.group(1))
    if len(raw) > gamestore.MAX_THUMBNAIL_BYTES or gamestore.sniff_image(raw) != "image/png":
        fail("The game's picture is too big, or not a PNG.", 400)
    return raw


@bp.post("/api/projects/<slug>/publish")
def publish(slug):
    """Publish (or publish again) the project as saved on the server: the
    editor saves first, so what is published is what the student sees."""
    db = _db()
    try:
        user = _need_user(db)
        p = _own(db, user, slug)
        body = request.get_json(silent=True) or {}
        title = re.sub(r"\s+", " ", str(body.get("title") or "")).strip()[:80]
        if not title:
            return err("Give your game a title.", 400)
        visibility = body.get("visibility")
        if visibility not in ("unlisted", "class", "public"):
            return err("Choose who can play it.", 400)
        class_id = body.get("classId") if visibility == "class" else None
        if visibility == "class" and not (isinstance(class_id, int) and _member(db, user, class_id)):
            return err("Choose one of your classes.", 400)
        tags = [t for t in body.get("tags") or [] if t in gamestore.TAGS][:3]
        # The approval queue. A student's public game waits for a teacher —
        # again after every publish, so an approved game can't be swapped for
        # something else — unless one of their classes approves by itself.
        status = ""
        if visibility == "public":
            classes = classes_of(db, user)
            auto = db.query(ClassSettings).filter(ClassSettings.class_id.in_([c.id for c in classes] or [-1]),
                                                  ClassSettings.auto_approve == 1).first()
            status = "approved" if (is_teacher(user) or is_admin(user) or auto) else "pending"

        # Every picture, sound and font the game uses must be here before anything
        # changes. Publishing copied whichever had arrived and quietly left out the
        # rest, and a game published while its pictures were still uploading was
        # missing them on its play page, with nothing said.
        wanted = gamestore.project_asset_ids(json.loads(p.data))
        have = {a for (a,) in db.query(GameAsset.asset_id).filter(GameAsset.project_id == p.id, GameAsset.asset_id.in_(wanted or [""])).all()}
        missing = [a for a in wanted if a not in have]
        if missing:
            return err(f"{len(missing)} of this game's {len(wanted)} pictures, sounds and fonts haven't reached the server yet, "
                       "so it wasn't published. Wait until it says Saved, then publish again.", 409)

        # In place of another of their published games (a new version imported as a
        # game of its own): this project takes over its link, scores and saves, and
        # anything this one had of its own is added in (_merge).
        replace = str(body.get("replace") or "")
        if replace:
            old = db.query(Published).filter_by(slug=replace[:16]).first()
            if old is None or old.owner_id != user.id:
                return err("That isn't one of your published games.", 404)
            mine = db.query(Published).filter_by(project_id=p.id).first()
            if mine is not None and mine.id != old.id:
                _merge(db, mine, old)
            old.project_id = p.id
            db.flush()

        pub = db.query(Published).filter_by(project_id=p.id).first()
        if pub is None:
            count = db.query(func.count(Published.id)).filter_by(owner_id=user.id).scalar()
            most = gamestore.MAX_PUBLISHED_TEACHER if (is_teacher(user) or is_admin(user)) else gamestore.MAX_PUBLISHED_PER_USER
            if count >= most:
                return err(f"You have {count} published games, the most one account can have. Unpublish one first.", 413)
            pub = Published(slug=secrets.token_urlsafe(8).replace("-", "a").replace("_", "b")[:10],
                            project_id=p.id, owner_id=user.id, data="")
            db.add(pub)

        data = json.loads(p.data)
        pub.title = title
        pub.description = str(body.get("description") or "")[:2000]
        pub.author = _clean_author(body.get("author"), user)
        pub.tags = ",".join(tags)
        pub.allow_remix = 1 if body.get("allowRemix", True) else 0
        # Only a teacher can make a showcase game: it's what puts a question bank in front of students.
        pub.showcase = 1 if body.get("showcase") and (is_teacher(user) or is_admin(user)) else 0
        if pub.showcase:
            pub.allow_remix = 0
        pub.visibility = visibility
        pub.class_id = class_id
        pub.status = status
        pub.data = p.data
        thumb = _thumbnail(body.get("thumbnail"))
        if thumb is not None:
            pub.thumbnail = thumb
        if isinstance(data.get("remixOf"), dict):
            pub.remix_of = json.dumps(data["remixOf"])[:500]
        pub.updated_at = now()
        db.flush()

        # Copies of the files, as they are now (all of them: checked above).
        db.query(PublishedAsset).filter_by(published_id=pub.id).delete()
        _copy_files(db, PublishedAsset, PublishedAsset.published_id, pub.id,
                    select(GameAsset).where(GameAsset.project_id == p.id, GameAsset.asset_id.in_(wanted or [""])).subquery())
        db.commit()
        return jsonify(published=_settings(pub))
    finally:
        db.close()


def _copy_files(db, table, owner_column, owner_id, source):
    """Copy a game's files (pictures, sounds, fonts) to a new owner inside the database, by
    INSERT ... SELECT, so the bytes never pass through this process. Gloomwick's publish
    (2026-12-01: 170 files, 14 MB) read them all out and sent them back as one statement,
    and Render's Postgres dropped the connection mid-way ("SSL SYSCALL error: EOF
    detected"): a 500 every time.

    And no bytes are copied at all now (GameAsset: each file stored once). From
    a game's own files, every copy points at the row holding them. From a
    published game's (a remix), a row that points keeps pointing, and one that
    holds its own bytes (published before 2026-12-31 and never packed) gives
    them to the new game's row, which becomes their holder — a published row
    is never one."""
    if "project_id" in source.c.keys():     # from a game's own files
        data = null()
        same_as = func.coalesce(source.c.same_as, source.c.id)
    else:
        data = case((source.c.same_as.is_(None), source.c.data), else_=null())
        same_as = source.c.same_as
    db.execute(insert(table).from_select(
        [owner_column.key, "asset_id", "content_type", "data", "size", "hash", "same_as"],
        select(literal(owner_id), source.c.asset_id, source.c.content_type, data, source.c.size,
               source.c.hash, same_as)))


@bp.delete("/api/projects/<slug>/publish")
def unpublish(slug):
    db = _db()
    try:
        user = _need_user(db)
        p = _own(db, user, slug)
        pub = db.query(Published).filter_by(project_id=p.id).first()
        if pub:
            _delete(db, pub)
            db.commit()
        return jsonify(ok=True)
    finally:
        db.close()


def _delete(db, pub):
    import multiplayer
    import raids
    multiplayer.delete_rooms(db, pub.id)
    raids.delete_for(db, pub.id)
    import alliances
    alliances.delete_for(db, pub.id)
    for table in (PublishedAsset, Like, Report, HighScore, BoardScore, GameSave):
        db.query(table).filter_by(published_id=pub.id).delete()
    db.delete(pub)


# ---------------------------------------------------------------- playing

def _info(db, pub, user):
    liked = user is not None and db.query(Like).filter_by(published_id=pub.id, user_id=user.id).first() is not None
    return {
        "id": pub.slug,
        "title": pub.title,
        "description": pub.description,
        "author": pub.author,
        "plays": pub.plays,
        "likes": pub.likes,
        "liked": liked,
        "allowRemix": bool(pub.allow_remix),
        "showcase": bool(pub.showcase),
        "tags": [t for t in pub.tags.split(",") if t],
        "visibility": pub.visibility,
        "status": pub.status,
        "signedIn": user is not None,
        "canModerate": moderates(db, user, pub),
        "remixOf": json.loads(pub.remix_of) if pub.remix_of else None,
    }


@bp.get("/api/play/<slug>")
def play_info(slug):
    db = _db()
    try:
        user = _current_user(db)
        pub = _pub_or_404(db, slug)
        why = _viewable(db, pub, user)
        if why:
            return err(*why)
        # Out for wrong answers, or no questions to ask: reloading the page doesn't get round it.
        import pycheck
        why = pycheck.play_refusal(db, pub, user)
        if why:
            return err(*why)
        # The project as it's stored (it's JSON already): decoding it and encoding it again
        # for every player was a big game's worth of work each, a class at once.
        body = '{"info":' + json.dumps(_info(db, pub, user)) + ',"project":' + pub.data + "}"
        return Response(body, mimetype="application/json")
    finally:
        db.close()


class _SharedFiles:
    """Published games' files, kept in memory once and shared by every player (2026-11-18:
    a class opening a game at once had each request read its own copy from the database,
    thirty copies of the same pictures at the busiest moment). At most `budget` bytes;
    the least recently used go first. Keyed by the publication and when it was published,
    so publishing again never serves an old file. Who may see a file is still checked on
    every request, before this is asked."""

    def __init__(self, budget):
        self.budget = budget
        self.used = 0
        self.files = OrderedDict()
        self.lock = threading.Lock()

    def get(self, key):
        with self.lock:
            hit = self.files.get(key)
            if hit is not None:
                self.files.move_to_end(key)
            return hit

    def put(self, key, content_type, data):
        if len(data) > self.budget // 8:
            return              # one huge file doesn't push everything else out
        with self.lock:
            if key in self.files:
                return
            self.files[key] = (content_type, data)
            self.used += len(data)
            while self.used > self.budget:
                _, (_, old) = self.files.popitem(last=False)
                self.used -= len(old)


SHARED_FILES = _SharedFiles(64 * 1024 * 1024)


@bp.get("/api/play/<slug>/assets/<asset_id>")
def play_asset(slug, asset_id):
    db = _db()
    try:
        user = _current_user(db)
        pub = _pub_or_404(db, slug)
        why = _viewable(db, pub, user)
        if why:
            return err(*why)
        key = (pub.id, pub.updated_at, asset_id)
        hit = SHARED_FILES.get(key)
        if hit is None:
            a = db.query(PublishedAsset).filter_by(published_id=pub.id, asset_id=asset_id).first()
            if a is None:
                return err("That file isn't part of this game.", 404)
            hit = (a.content_type, gamestore.asset_bytes(db, a))
            SHARED_FILES.put(key, *hit)
        r = Response(hit[1], mimetype=hit[0])
        # Publishing again replaces the copies, but never under an id with
        # different bytes (asset ids never change meaning), so a long cache
        # is safe; private, since a class game is not for everyone.
        r.headers["Cache-Control"] = "private, max-age=31536000, immutable"
        return r
    finally:
        db.close()


@bp.get("/api/play/<slug>/thumbnail")
def play_thumbnail(slug):
    db = _db()
    try:
        pub = _pub_or_404(db, slug)
        user = _current_user(db)
        if _viewable(db, pub, user) or not pub.thumbnail:
            return err("No picture.", 404)
        r = Response(pub.thumbnail, mimetype="image/png")
        r.headers["Cache-Control"] = "private, max-age=300"
        return r
    finally:
        db.close()


@bp.post("/api/play/<slug>/played")
def played(slug):
    """Counts a play: once per browser session per game, so reloading doesn't count."""
    db = _db()
    try:
        pub = _pub_or_404(db, slug)
        if _viewable(db, pub, _current_user(db)):
            return err("Not yours to play.", 403)
        seen = session.get("played", [])
        if pub.slug not in seen:
            pub.plays += 1
            session["played"] = (seen + [pub.slug])[-200:]
            db.commit()
        return jsonify(plays=pub.plays)
    finally:
        db.close()


@bp.post("/api/play/<slug>/like")
def like(slug):
    db = _db()
    try:
        user = _need_user(db)
        pub = _pub_or_404(db, slug)
        if _viewable(db, pub, user):
            return err("Not yours to play.", 403)
        row = db.query(Like).filter_by(published_id=pub.id, user_id=user.id).first()
        if row:
            db.delete(row)
        else:
            db.add(Like(published_id=pub.id, user_id=user.id))
        db.flush()
        pub.likes = db.query(func.count(Like.id)).filter_by(published_id=pub.id).scalar()
        db.commit()
        return jsonify(liked=row is None, likes=pub.likes)
    finally:
        db.close()


# ---------------------------------------------------------------- high scores
# A game calls high_score(n); the play page sends it here. Its boards show the
# best of each student who shares the viewer's school, by email domain: a first
# name and a score, never an email. A personal address (gmail.com and the like)
# is no school, or everyone on Gmail would be a classmate of everyone else.

SCORES_SHOWN = 20
MAX_SCORE = 10 ** 12
PERSONAL_DOMAINS = {
    "gmail.com", "googlemail.com", "outlook.com", "hotmail.com", "live.com", "msn.com", "yahoo.com",
    "icloud.com", "me.com", "mac.com", "aol.com", "proton.me", "protonmail.com", "gmx.com", "mail.com",
}


def school_domain(user):
    """The part of their email a school shares, or None: not signed in, or a personal address."""
    if user is None or "@" not in user.email:
        return None
    domain = user.email.rsplit("@", 1)[1].strip().lower()
    return None if domain in PERSONAL_DOMAINS else domain


def _score_rules(pub, board=""):
    """
    How a game's scores rank, from the published game itself and never from what
    a page sends: if it came from the page, one student could turn a whole
    board upside down. unit "time" keeps hundredths of a second. A named board
    (`board`) has its own rules where it says, else the game's.
    """
    rules = (json.loads(pub.data).get("settings") or {}).get("scoreboard") or {}
    if board:
        own = next((b for b in rules.get("boards") or [] if isinstance(b, dict) and str(b.get("name") or "").strip() == board), {})
        rules = {**rules, **{k: v for k, v in own.items() if k in ("lowest", "unit")}}
    return bool(rules.get("lowest")), str(rules.get("unit") or "")[:20]


# A daily board (settings.scoreboard "daily", or a named board's): only scores made since the
# school's midnight count, and a student's first score of a day replaces yesterday's, however
# good (the kids' ask, 2026-12-15, for Thin Air, whose questions are the day's). Rows aren't
# deleted: a day's start is a filter, so nothing has to run at midnight.
SCHOOL_TZ = ZoneInfo(os.environ.get("GAMEIDE_TZ", "America/New_York"))


def _daily(pub, board=""):
    rules = (json.loads(pub.data).get("settings") or {}).get("scoreboard") or {}
    if board:
        own = next((b for b in rules.get("boards") or [] if isinstance(b, dict) and str(b.get("name") or "").strip() == board), {})
        return bool(own.get("daily"))
    return bool(rules.get("daily"))


def day_start(at=None):
    """The school's last midnight, as the database keeps times: UTC with no timezone."""
    local = (at or datetime.now(timezone.utc)).astimezone(SCHOOL_TZ)
    midnight = local.replace(hour=0, minute=0, second=0, microsecond=0)
    return midnight.astimezone(timezone.utc).replace(tzinfo=None)


def _boards(pub):
    """The game's boards: its own ("", called by its settings' name, or High scores) and the
    other boards its settings name. Only these take scores."""
    rules = (json.loads(pub.data).get("settings") or {}).get("scoreboard") or {}
    out = [{"name": "", "label": str(rules.get("name") or "High scores")[:24]}]
    for b in rules.get("boards") or []:
        name = str(b.get("name") or "").strip()[:24] if isinstance(b, dict) else ""
        if name and all(o["name"] != name for o in out):
            out.append({"name": name, "label": name})
    return out


def _score_rows(db, pub, board, today_only=True):
    """The query for one board's rows: the game's own board, or a named one. A daily board's
    shows only today's, unless `today_only` is False (finding the row to replace)."""
    if board:
        q, T = db.query(BoardScore).filter(BoardScore.published_id == pub.id, BoardScore.board == board), BoardScore
    else:
        q, T = db.query(HighScore).filter(HighScore.published_id == pub.id), HighScore
    if today_only and _daily(pub, board):
        q = q.filter(T.updated_at >= day_start())
    return q, T


def _board_name(user) -> str:
    """
    A student's first name; a teacher's or admin's last name (the teacher's
    wish), or their only name if that's all we have. Never both, and a name
    that's really an address shows as "A student".
    """
    name = _first_name(user)
    if is_teacher(user) or is_admin(user):
        parts = (user.name or "").split()
        name = ((user.last_name or "").strip() or (parts[-1] if len(parts) > 1 else "") or name)[:30]
    return "A student" if "@" in name else name


# ---- XP for high scores (the kids' ask, 2026-11-20; the teacher chose these): in showcase
# games only (a student's own game could hand out any score), students only, as all XP.
# A place on the school's board pays once per game per place; a new best pays a little, at
# most BEST_XP_DAY a day across every game. Each source is unique, so nothing pays twice.
PLACE_XP = [(1, 40, "1st"), (3, 20, "the top 3"), (10, 10, "the top 10")]
BEST_XP = 3
BEST_XP_DAY = 15


def school_rank(db, pub, user, lowest, board=""):
    """This player's place on their school's board for a game, or None (no school, no score)."""
    domain = school_domain(user)
    if domain is None:
        return None
    q, T = _score_rows(db, pub, board)
    rows = (q.with_entities(T.user_id).join(accounts.User, T.user_id == accounts.User.id)
            .filter(func.lower(accounts.User.email).endswith("@" + domain, autoescape=True))
            .order_by(T.score.asc() if lowest else T.score.desc(), T.updated_at.asc()).all())
    for rank, (uid,) in enumerate(rows, 1):
        if uid == user.id:
            return rank
    return None


def score_xp(db, pub, user, lowest, board=""):
    """XP for a new best just kept: the best's own (while today's allowance lasts) and any
    place on the school's board reached for the first time. The XP given. A named board's
    places pay on their own (`place:<pub>:<board>:<n>`)."""
    import rewards
    import xp
    if not pub.showcase or not rewards.earns_xp(user):
        return 0
    got = 0
    day = now().strftime("%Y-%m-%d")
    paid_today = (db.query(func.count(accounts.XpAward.id))
                  .filter(accounts.XpAward.user_id == user.id, accounts.XpAward.source.like(f"best:{day}:%")).scalar() or 0)
    if paid_today * BEST_XP < BEST_XP_DAY:
        got += xp.award(db, user.id, f"best:{day}:{paid_today}", BEST_XP, f"A new best in {pub.title}", rewards.APP_NAME)
    rank = school_rank(db, pub, user, lowest, board)
    where = f"{pub.id}:{board}" if board else f"{pub.id}"
    for place, amount, words in PLACE_XP:
        if rank is not None and rank <= place:
            got += xp.award(db, user.id, f"place:{where}:{place}", amount, f"Made {words} at your school in {pub.title}", rewards.APP_NAME)
    return got


@bp.get("/api/play/<slug>/scores")
def high_scores(slug):
    """One board's scores (`?board=`, the game's own if none), and the game's boards."""
    db = _db()
    try:
        user = _current_user(db)
        pub = _pub_or_404(db, slug)
        why = _viewable(db, pub, user)
        if why:
            return err(*why)
        boards = _boards(pub)
        board = (request.args.get("board") or "").strip()
        if all(b["name"] != board for b in boards):
            return err("This game has no board called that.", 404)
        domain = school_domain(user)
        lowest, unit = _score_rules(pub, board)
        out = {"signedIn": user is not None, "school": domain is not None, "scores": [], "mine": None, "lowest": lowest, "unit": unit,
               "board": board, "boards": boards}
        if domain is None:
            return jsonify(out)
        q, T = _score_rows(db, pub, board)
        rows = (q.with_entities(T, accounts.User).join(accounts.User, T.user_id == accounts.User.id)
                .filter(func.lower(accounts.User.email).endswith("@" + domain, autoescape=True))
                .order_by(T.score.asc() if lowest else T.score.desc(), T.updated_at.asc()).all())
        for rank, (h, u) in enumerate(rows, 1):
            if u.id == user.id:
                out["mine"] = {"score": h.score, "rank": rank}
            if rank <= SCORES_SHOWN:
                out["scores"].append({"name": _board_name(u), "score": h.score, "me": u.id == user.id})
        return jsonify(out)
    finally:
        db.close()


@bp.post("/api/play/<slug>/score")
def post_score(slug):
    """
    Keeps a student's best, on the game's own board or one its settings name (`board`). The
    game runs in their browser, so as with XP a student with browser tools could send any
    number: this board is for fun, and nothing here touches a grade.
    """
    db = _db()
    try:
        user = _need_user(db)
        pub = _pub_or_404(db, slug)
        why = _viewable(db, pub, user)
        if why:
            return err(*why)
        body = request.get_json(silent=True) or {}
        score = body.get("score")
        # bool is an int to Python, and NaN and infinity fail the range check.
        if isinstance(score, bool) or not isinstance(score, (int, float)) or not 0 < score <= MAX_SCORE:
            return err("A score is a number above zero.", 400)
        board = body.get("board") or ""
        if not isinstance(board, str) or all(b["name"] != board for b in _boards(pub)):
            return err("This game has no board called that. Name it in Game settings, then publish again.", 400)
        lowest, unit = _score_rules(pub, board)
        score = round(score * 100) if unit == "time" else round(score)
        q, T = _score_rows(db, pub, board, today_only=False)
        row = q.filter(T.user_id == user.id).first()
        stale = row is not None and _daily(pub, board) and row.updated_at < day_start()
        if row is None:
            db.add(BoardScore(published_id=pub.id, user_id=user.id, board=board, score=score) if board
                   else HighScore(published_id=pub.id, user_id=user.id, score=score))
        elif stale or (score < row.score if lowest else score > row.score):
            row.score, row.updated_at = score, now()
        else:
            return jsonify(kept=False)
        try:
            db.commit()
        except IntegrityError:   # two tabs sending a first score at once: one row is enough
            db.rollback()
            return jsonify(kept=False)
        return jsonify(kept=True, xp=score_xp(db, pub, user, lowest, board))
    finally:
        db.close()


@bp.get("/api/play/<slug>/save")
def get_save(slug):
    """This player's own save for this game (gamestore.GameSave), or none: never anyone else's."""
    db = _db()
    try:
        user = _need_user(db)
        pub = _pub_or_404(db, slug)
        why = _viewable(db, pub, user)
        if why:
            return err(*why)
        row = db.query(GameSave).filter_by(published_id=pub.id, user_id=user.id).first()
        if row is None:
            return jsonify(data=None, at=0)
        return jsonify(data=json.loads(row.data), at=row.at)
    finally:
        db.close()


@bp.put("/api/play/<slug>/save")
def put_save(slug):
    """{data: what the game saved, at: when (ms)}. An older copy than the one kept
    (another computer's, sent late) is left out, so the newest always wins."""
    db = _db()
    try:
        user = _need_user(db)
        pub = _pub_or_404(db, slug)
        why = _viewable(db, pub, user)
        if why:
            return err(*why)
        body = request.get_json(silent=True) or {}
        data, at = body.get("data"), body.get("at")
        if not isinstance(data, dict):
            return err("A save is what the game saved: a set of names and values.", 400)
        if isinstance(at, bool) or not isinstance(at, (int, float)) or not 0 < at < 1e14:
            return err("When was it saved?", 400)
        text = json.dumps(data, separators=(",", ":"))
        if len(text.encode("utf-8")) > gamestore.MAX_SAVE_BYTES:
            return err(f"This game's save is too big to keep in your account ({gamestore.MAX_SAVE_BYTES // 1000} KB at most). "
                       "It's still kept in this browser.", 413)
        row = db.query(GameSave).filter_by(published_id=pub.id, user_id=user.id).first()
        if row is None:
            row = GameSave(published_id=pub.id, user_id=user.id)
            db.add(row)
        elif int(at) < row.at:
            return jsonify(kept=False, at=row.at)
        row.data, row.size, row.at, row.updated_at = text, len(text), int(at), now()
        try:
            db.commit()
        except IntegrityError:   # two tabs saving a first time at once: one row is enough
            db.rollback()
            return jsonify(kept=False)
        return jsonify(kept=True, at=row.at)
    finally:
        db.close()


@bp.post("/api/play/<slug>/remix")
def remix(slug):
    """Copies a published game into the viewer's own games, crediting where it came from."""
    db = _db()
    try:
        user = _need_user(db)
        pub = _pub_or_404(db, slug)
        why = _viewable(db, pub, user)
        if why:
            return err(*why)
        if pub.showcase and pub.owner_id != user.id:
            return err("This game is play only.", 403)
        if not pub.allow_remix and pub.owner_id != user.id:
            return err("Its author didn't allow remixing this game.", 403)
        count = db.query(func.count(GameProject.id)).filter_by(owner_id=user.id).filter(GameProject.deleted_at.is_(None)).scalar()
        if count >= gamestore.MAX_PROJECTS_PER_USER:
            return err("You have as many games as one account can keep. Delete some first.", 413)
        data = json.loads(pub.data)
        new_slug = secrets.token_hex(10)
        data["id"] = new_slug
        data["name"] = f"{pub.title} (remix)"[:200]
        data["remixOf"] = {"id": pub.slug, "title": pub.title, "author": pub.author}
        text = json.dumps(data, separators=(",", ":"))
        p = GameProject(slug=new_slug, owner_id=user.id, name=data["name"], data=text, size=len(text.encode()),
                        version=1, schema_version=int(data.get("schemaVersion") or 1))
        db.add(p)
        db.flush()
        _copy_files(db, GameAsset, GameAsset.project_id, p.id,
                    select(PublishedAsset).where(PublishedAsset.published_id == pub.id).subquery())
        db.commit()
        return jsonify(slug=new_slug)
    finally:
        db.close()


@bp.post("/api/play/<slug>/report")
def report(slug):
    db = _db()
    try:
        user = _need_user(db)
        pub = _pub_or_404(db, slug)
        if _viewable(db, pub, user):
            return err("Not yours to play.", 403)
        reason = str((request.get_json(silent=True) or {}).get("reason") or "").strip()[:500]
        if not reason:
            return err("Say what's wrong with it.", 400)
        recent = db.query(func.count(Report.id)).filter_by(user_id=user.id).filter(
            Report.created_at > now() - timedelta(hours=1)).scalar()
        if recent >= 10:
            return err("That's a lot of reports in an hour. Try again later, or tell your teacher.", 429)
        db.add(Report(published_id=pub.id, user_id=user.id, reason=reason))
        db.commit()
        return jsonify(ok=True)
    finally:
        db.close()


# ---------------------------------------------------------------- Explore and class galleries

def _card(pub):
    return {"id": pub.slug, "title": pub.title, "author": pub.author, "plays": pub.plays, "likes": pub.likes,
            "tags": [t for t in pub.tags.split(",") if t], "thumbnail": bool(pub.thumbnail), "featured": bool(pub.featured)}


PAGE = 24


@bp.get("/api/explore")
def explore():
    """Approved public games: featured, newest or most played; search and a tag."""
    db = _db()
    try:
        q = db.query(Published).filter(Published.visibility == "public", Published.status == "approved", Published.taken_down == 0)
        text = str(request.args.get("q") or "").strip()[:80]
        if text:
            like_text = f"%{text.lower()}%"
            q = q.filter(or_(func.lower(Published.title).like(like_text), func.lower(Published.description).like(like_text)))
        tag = request.args.get("tag")
        if tag in gamestore.TAGS:
            q = q.filter(Published.tags.like(f"%{tag}%"))
        sort = request.args.get("sort", "new")
        if sort == "featured":
            q = q.filter(Published.featured == 1).order_by(Published.updated_at.desc())
        elif sort == "popular":
            q = q.order_by(Published.plays.desc(), Published.likes.desc())
        else:
            q = q.order_by(Published.created_at.desc(), Published.id.desc())
        page = max(0, int(request.args.get("page", 0) or 0))
        rows = q.offset(page * PAGE).limit(PAGE + 1).all()
        return jsonify(games=[_card(p) for p in rows[:PAGE]], more=len(rows) > PAGE, tags=gamestore.TAGS)
    finally:
        db.close()


@bp.get("/api/my-classes")
def my_classes():
    db = _db()
    try:
        user = _current_user(db)
        return jsonify(classes=[{"id": c.id, "name": c.name, "teaching": c.teacher_id == (user.id if user else None)}
                                for c in classes_of(db, user)])
    finally:
        db.close()


@bp.get("/api/gallery/<int:class_id>")
def gallery(class_id):
    """A class's gallery: games published to it, and its members' approved public games."""
    db = _db()
    try:
        user = _need_user(db)
        course = _courses(db).filter(accounts.Course.id == class_id).first()
        if course is None or not (_member(db, user, class_id) or is_admin(user)):
            return err("That isn't one of your classes.", 403)
        emails = [e.email.lower() for e in db.query(accounts.Enrollment).filter_by(class_id=class_id).all()]
        members = [u.id for u in db.query(accounts.User).filter(func.lower(accounts.User.email).in_(emails or [""])).all()]
        rows = (db.query(Published).filter(Published.taken_down == 0).filter(or_(
            Published.class_id == class_id,
            (Published.visibility == "public") & (Published.status == "approved") & Published.owner_id.in_(members or [-1]),
        )).order_by(Published.updated_at.desc()).limit(200).all())
        return jsonify(name=course.name, games=[_card(p) for p in rows])
    finally:
        db.close()


# ---------------------------------------------------------------- moderation

def _scope(db, user):
    """The published games this person moderates: their students' (admins: every one)."""
    q = db.query(Published)
    if is_admin(user):
        return q
    taught = [c.id for c in _courses(db).filter_by(teacher_id=user.id).all()]
    emails = [e.email.lower() for e in db.query(accounts.Enrollment).filter(accounts.Enrollment.class_id.in_(taught or [-1])).all()]
    ids = [u.id for u in db.query(accounts.User).filter(func.lower(accounts.User.email).in_(emails or [""])).all()]
    return q.filter(Published.owner_id.in_(ids or [-1]))


def _need_moderator(db):
    user = _need_user(db)
    if not (is_teacher(user) or is_admin(user)):
        fail("Only teachers can see this.", 403)
    return user


@bp.get("/api/moderation")
def moderation():
    db = _db()
    try:
        user = _need_moderator(db)
        games = _scope(db, user).order_by(Published.updated_at.desc()).limit(500).all()
        ids = [g.id for g in games]
        reports = (db.query(Report).filter(Report.published_id.in_(ids or [-1]), Report.handled == 0)
                   .order_by(Report.created_at.desc()).all())
        by_game = {}
        for r in reports:
            by_game.setdefault(r.published_id, []).append(r.reason)
        owners = {u.id: u for u in db.query(accounts.User).filter(accounts.User.id.in_([g.owner_id for g in games] or [-1])).all()}

        def row(g):
            o = owners.get(g.owner_id)
            return {**_card(g), "visibility": g.visibility, "status": g.status, "takenDown": bool(g.taken_down),
                    "owner": o.display_name() if o else "", "reports": by_game.get(g.id, []), "updated": g.updated_at.isoformat() + "Z"}

        taught = _courses(db).filter_by(teacher_id=user.id).all()
        auto = {s.class_id for s in db.query(ClassSettings).filter(ClassSettings.class_id.in_([c.id for c in taught] or [-1]),
                                                                    ClassSettings.auto_approve == 1).all()}
        return jsonify(
            pending=[row(g) for g in games if g.visibility == "public" and g.status == "pending" and not g.taken_down],
            reported=[row(g) for g in games if g.id in by_game],
            games=[row(g) for g in games],
            classes=[{"id": c.id, "name": c.name, "autoApprove": c.id in auto} for c in taught],
            admin=is_admin(user),
        )
    finally:
        db.close()


@bp.post("/api/moderation/<slug>")
def moderate(slug):
    """approve, reject, takedown, restore, dismiss (the reports), feature, unfeature (admins)."""
    db = _db()
    try:
        user = _need_moderator(db)
        pub = _pub_or_404(db, slug)
        if not moderates(db, user, pub):
            return err("That game isn't one of your students'.", 403)
        body = request.get_json(silent=True) or {}
        action = body.get("action")
        if action == "approve":
            pub.status = "approved"
        elif action == "reject":
            pub.status = "rejected"
        elif action == "takedown":
            pub.taken_down = 1
            pub.takedown_note = str(body.get("note") or "")[:300]
            db.query(Report).filter_by(published_id=pub.id).update({"handled": 1})
        elif action == "restore":
            pub.taken_down = 0
            pub.takedown_note = ""
        elif action == "dismiss":
            db.query(Report).filter_by(published_id=pub.id).update({"handled": 1})
        elif action in ("feature", "unfeature") and is_admin(user):
            pub.featured = 1 if action == "feature" else 0
        else:
            return err("That isn't something a game can be.", 400)
        db.commit()
        return jsonify(ok=True)
    finally:
        db.close()


@bp.post("/api/moderation/classes/<int:class_id>")
def class_setting(class_id):
    db = _db()
    try:
        user = _need_moderator(db)
        course = _courses(db).filter(accounts.Course.id == class_id).first()
        if course is None or course.teacher_id != user.id:
            return err("That isn't one of your classes.", 403)
        s = db.query(ClassSettings).filter_by(class_id=class_id).first()
        if s is None:
            s = ClassSettings(class_id=class_id)
            db.add(s)
        s.auto_approve = 1 if (request.get_json(silent=True) or {}).get("autoApprove") else 0
        db.commit()
        return jsonify(autoApprove=bool(s.auto_approve))
    finally:
        db.close()
