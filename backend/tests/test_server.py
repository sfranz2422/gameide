"""
The server's checks: signing in, projects, pictures, history, the idle
sign-out and the headers. A plain script, as in PyIDE — prints ok/FAIL per
check and exits non-zero on any failure:

    backend/.venv/bin/python backend/tests/test_server.py

Runs against a throwaway SQLite database and Flask's test client; nothing
here touches the real one.
"""
import base64
import json
import re
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
BACKEND = HERE.parent
DB = Path(tempfile.mkdtemp()) / "test.db"
os.environ["GAMEIDE_TEST_DATABASE_URL"] = f"sqlite:///{DB}"
os.environ["GAMEIDE_DEV_LOGIN"] = "1"
os.environ["TEACHER_EMAILS"] = "teacher@example.com"
os.environ.pop("DATABASE_URL", None)
os.environ.pop("GOOGLE_CLIENT_ID", None)
sys.path.insert(0, str(BACKEND))

import app as server  # noqa: E402
import gamestore  # noqa: E402
import accounts  # noqa: E402

failures = []


def check(name, cond, detail=""):
    print(("ok   " if cond else "FAIL ") + name + ("" if cond else f"  — {detail}"))
    if not cond:
        failures.append(name)


PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")


def project(slug, name="Game", **extra):
    d = {"format": "gameide-project", "schemaVersion": 1, "id": slug, "name": name, "objects": [], "sprites": [],
         "rooms": [], "scripts": [], "settings": {"stepsPerSecond": 60}}
    d.update(extra)
    return d


def client(email=None):
    c = server.app.test_client()
    if email:
        c.get("/dev/login?email=" + email)
    return c


def set_notes(c, slug, text):
    """An assignment's notes, written where they are written now: its
    tutorial in the library (library.py), saved — and linked first, if it
    has none."""
    items = c.get("/api/library").get_json()["items"]
    mine = next((i for i in items if any(u["url"].endswith("/" + slug) for u in i["uses"])), None)
    if mine is None:
        return c.post("/api/library", json={"body": text, "linkTo": slug})
    return c.post("/api/library/" + mine["slug"], json={"body": text})


def put(c, slug, data, base, packed=False):
    body = {"data": data, "base": base}
    if packed:
        body = {"_packed": base64.b64encode(json.dumps(body).encode()).decode()}
    return c.put(f"/api/projects/{slug}", json=body)


# ---------------------------------------------------------------- signing in
anon = client()
me = anon.get("/api/me").get_json()
check("signed out: /api/me says so", me["user"] is None and me["login_enabled"] is True)
r = anon.get("/api/projects")
check("signed out: projects need signing in, in words", r.status_code == 401 and "Sign in" in r.get_json()["error"])

alice = client("alice@example.com")
me = alice.get("/api/me").get_json()
check("dev sign-in makes a users row and a session", me["user"] and me["user"]["email"] == "alice@example.com")
check("a student is not a teacher, and is signed out when idle", me["user"]["teacher"] is False and me["idle_seconds"] > 0)
teacher = client("teacher@example.com")
tme = teacher.get("/api/me").get_json()
check("TEACHER_EMAILS makes a teacher, never idle-signed-out", tme["user"]["teacher"] is True and tme["idle_seconds"] == 0)

r = client().get("/dev/login?email=x@example.com&next=//evil.example/")
check("sign-in never redirects off the site", r.status_code == 302 and r.headers["Location"] == "/", r.headers.get("Location"))

# The dev sign-in must not exist on the real server, even if the flag leaks there.
out = subprocess.run([sys.executable, "-c", "import app; print(app.DEV_LOGIN)"], cwd=BACKEND, capture_output=True,
                     text=True, env={**os.environ, "DATABASE_URL": f"sqlite:///{DB}", "GAMEIDE_DEV_LOGIN": "1"})
check("dev sign-in is off whenever DATABASE_URL is set", out.stdout.strip().endswith("False"), out.stdout + out.stderr)

# ---------------------------------------------------------------- saving
r = put(alice, "aaa1", project("aaa1", "First"), 0)
check("a new project is saved at version 1", r.status_code == 200 and r.get_json() == {"version": 1, "replaced": False}, r.data)
r = alice.get("/api/projects/aaa1")
check("and comes back as it was sent", r.get_json()["data"]["name"] == "First" and r.get_json()["version"] == 1)
lst = alice.get("/api/projects").get_json()
check("it is in the list, with its name", [p["name"] for p in lst["projects"]] == ["First"] and lst["used"] > 0)

r = put(alice, "aaa1", project("aaa1", "First", objects=[{"id": "o"}]), 1)
check("saving from the current version moves it on", r.get_json() == {"version": 2, "replaced": False}, r.data)
r = put(alice, "aaa1", project("aaa1", "First", objects=[{"id": "o"}]), 2)
check("saving the same thing again changes nothing", r.get_json()["version"] == 2)

r = put(alice, "aaa1", project("aaa1", "From the other tab"), 1)
check("a save from an older version is accepted…", r.get_json() == {"version": 3, "replaced": True}, r.data)
versions = alice.get("/api/projects/aaa1/versions").get_json()["versions"]
replaced = [v for v in versions if v["kind"] == "replaced"]
check("…and what it replaced is kept in history", len(replaced) == 1 and replaced[0]["version"] == 2, versions)
old = alice.get(f"/api/projects/aaa1/versions/{replaced[0]['id']}").get_json()
check("…and can be read back", old["data"]["objects"] == [{"id": "o"}])

r = put(alice, "aaa2", project("aaa2", "Packed <script>alert(1)</script> def on_step(self):"), 0, packed=True)
check("a packed body (what the firewall sees) is read", r.status_code == 200 and
      alice.get("/api/projects/aaa2").get_json()["data"]["name"].startswith("Packed"))

r = put(alice, "zzz9", project("other-id"), 0)
check("the id in the URL must be the project's own", r.status_code == 400)
r = put(alice, "aaa3", {"format": "something-else", "id": "aaa3"}, 0)
check("only GameIDE projects are accepted", r.status_code == 400)
big = project("aaa4", rooms=[{"x": "y" * 2_100_000}])
r = put(alice, "aaa4", big, 0)
check("a project over the limit is refused, with the sizes in words",
      r.status_code == 413 and "MB" in r.get_json()["error"], r.data[:200])

# ---------------------------------------------------------------- other people's projects
bob = client("bob@example.com")
check("someone else's project can't be read", bob.get("/api/projects/aaa1").status_code == 403)
r = put(bob, "aaa1", project("aaa1", "Mine now"), 3)
check("…or written: its id is taken", r.status_code == 409)
check("…and it is untouched", alice.get("/api/projects/aaa1").get_json()["data"]["name"] == "From the other tab")
check("…nor its history", bob.get("/api/projects/aaa1/versions").status_code == 403)
check("…nor its pictures", bob.put("/api/projects/aaa1/assets/p1", data=PNG).status_code == 403)
check("bob's list is his own", bob.get("/api/projects").get_json()["projects"] == [])

# ---------------------------------------------------------------- pictures
r = alice.put("/api/projects/aaa1/assets/pic1", data=PNG, content_type="image/png")
check("a PNG uploads", r.status_code == 201, r.data)
r = alice.get("/api/projects/aaa1/assets/pic1")
check("and comes back byte for byte, as a PNG, cached for good",
      r.data == PNG and r.mimetype == "image/png" and "immutable" in r.headers["Cache-Control"])
check("sending it again (a retry) is fine", alice.put("/api/projects/aaa1/assets/pic1", data=PNG).status_code == 200)
check("different bytes can't take an existing id",
      alice.put("/api/projects/aaa1/assets/pic1", data=PNG + b"x").status_code == 409)
r = alice.put("/api/projects/aaa1/assets/pic2", data=b"<?php echo 1; ?>", content_type="image/png")
check("a file that isn't a picture is refused, whatever it claims", r.status_code == 415, r.data)
r = alice.put("/api/projects/aaa1/assets/pic3", data=b"\x89PNG\r\n\x1a\n" + b"0" * (gamestore.MAX_ASSET_BYTES + 1))
check("a picture over the limit is refused", r.status_code == 413)
# Sounds and fonts, judged by their bytes like pictures; sounds may be bigger.
WAV = b"RIFF\x24\x00\x00\x00WAVEfmt " + b"\x00" * 28
check("a WAV sound is accepted", alice.put("/api/projects/aaa1/assets/snd1", data=WAV).status_code == 201)
r = alice.get("/api/projects/aaa1/assets/snd1")
check("…and comes back as audio", r.status_code == 200 and r.mimetype == "audio/wav", r.mimetype)
check("an MP3 (ID3 tag) is accepted", alice.put("/api/projects/aaa1/assets/snd2", data=b"ID3\x04\x00" + b"\x00" * 50).status_code == 201)
check("an OGG is accepted", alice.put("/api/projects/aaa1/assets/snd3", data=b"OggS" + b"\x00" * 50).status_code == 201)
check("a font (OTF) is accepted", alice.put("/api/projects/aaa1/assets/fnt1", data=b"OTTO" + b"\x00" * 50).status_code == 201)
r = alice.put("/api/projects/aaa1/assets/snd4", data=b"ID3" + b"\x00" * 3_000_000)
check("a 3 MB sound is fine (music)", r.status_code == 201, r.status_code)
r = alice.put("/api/projects/aaa1/assets/pic9", data=PNG + b"\x00" * 3_000_000)
check("…but a 3 MB picture is too big", r.status_code == 413 and "picture" in r.get_json()["error"], r.status_code)
r = alice.put("/api/projects/aaa1/assets/snd5", data=b"ID3" + b"\x00" * (gamestore.MAX_SOUND_BYTES + 1))
check("a sound over its limit is refused, by name", r.status_code == 413 and "sound" in r.get_json()["error"], r.status_code)
r = alice.put("/api/projects/aaa1/assets/txt1", data=b"just some text pretending to be a song")
check("anything else is refused, saying what is allowed", r.status_code == 415 and "MP3" in r.get_json()["error"])
check("a bad asset id is refused", alice.put("/api/projects/aaa1/assets/../x", data=PNG).status_code in (400, 404))

# ---------------------------------------------------------------- history
check("Save a version keeps a snapshot", alice.post("/api/projects/aaa1/versions", json={"label": "Before bosses"}).status_code == 201)
manual = [v for v in alice.get("/api/projects/aaa1/versions").get_json()["versions"] if v["kind"] == "manual"]
check("…with its label", manual and manual[0]["label"] == "Before bosses", manual)
put(alice, "aaa1", project("aaa1", "Broken"), 3)
r = alice.post(f"/api/projects/aaa1/versions/{manual[0]['id']}/restore")
check("restoring brings the old version back as the current one",
      r.status_code == 200 and r.get_json()["data"]["name"] == "From the other tab" and
      alice.get("/api/projects/aaa1").get_json()["data"]["name"] == "From the other tab")
kinds = [v["kind"] for v in alice.get("/api/projects/aaa1/versions").get_json()["versions"]]
check("…and keeps what was there before the restore", kinds[0] == "restore", kinds)
got = alice.get("/api/projects/aaa1/versions").get_json()["versions"]
before = alice.get(f"/api/projects/aaa1/versions/{got[0]['id']}").get_json()
check("…which is the version restored over", before["data"]["name"] == "Broken")

# Automatic snapshots: at most one per interval, and only the newest kept.
gamestore.AUTO_SNAPSHOT_SECONDS = -1  # every changed save makes one
gamestore.KEEP_AUTO_SNAPSHOTS = 3
v = alice.get("/api/projects/aaa1").get_json()["version"]
for i in range(6):
    v = put(alice, "aaa1", project("aaa1", f"Edit {i}"), v).get_json()["version"]
autos = [x for x in alice.get("/api/projects/aaa1/versions").get_json()["versions"] if x["kind"] == "auto"]
check("automatic snapshots are made as you save, and pruned to the newest", len(autos) == 3, len(autos))
check("hand-made snapshots are never pruned with them",
      any(x["kind"] == "manual" for x in alice.get("/api/projects/aaa1/versions").get_json()["versions"]))
gamestore.AUTO_SNAPSHOT_SECONDS = 10 * 60
gamestore.KEEP_AUTO_SNAPSHOTS = 40  # or pruning would hide an extra snapshot below
before = len(alice.get("/api/projects/aaa1/versions").get_json()["versions"])
v = put(alice, "aaa1", project("aaa1", "Quick edit"), v).get_json()["version"]
after = len(alice.get("/api/projects/aaa1/versions").get_json()["versions"])
check("within the interval, saving makes no snapshot", before == after, (before, after))

# ---------------------------------------------------------------- deleting
check("deleting works", alice.delete("/api/projects/aaa2").status_code == 200)
check("a deleted project leaves the list", "aaa2" not in [p["id"] for p in alice.get("/api/projects").get_json()["projects"]])
check("…and can't be opened", alice.get("/api/projects/aaa2").status_code == 404)
r = put(alice, "aaa2", project("aaa2", "Saved from an open tab"), 1)
check("…but a tab still open on it saves it back rather than losing the work",
      r.status_code == 200 and "aaa2" in [p["id"] for p in alice.get("/api/projects").get_json()["projects"]])

# ---------------------------------------------------------------- the idle sign-out
s = client("idle@example.com")
with s.session_transaction() as sess:
    sess["act"] = int(time.time()) - server.STUDENT_IDLE_SECONDS - 5
check("a student idle too long is signed out", s.get("/api/me").get_json()["user"] is None)
s = client("busy@example.com")
with s.session_transaction() as sess:
    sess["act"] = int(time.time()) - 600
s.get("/api/projects")
with s.session_transaction() as sess:
    polled = sess["act"]
s.post("/api/alive")
with s.session_transaction() as sess:
    beat = sess["act"]
check("polling (a GET to /api/) is not activity", int(time.time()) - polled >= 599)
check("the page's beat (a POST) is", int(time.time()) - beat < 5)
t = client("teacher@example.com")
with t.session_transaction() as sess:
    sess["act"] = int(time.time()) - server.STUDENT_IDLE_SECONDS - 5
check("a teacher is never signed out for being idle", t.get("/api/me").get_json()["user"] is not None)

# ---------------------------------------------------------------- headers
for path in ("/api/me", "/", "/healthz"):
    r = anon.get(path)
    check(f"{path} is sent cross-origin isolated",
          r.headers.get("Cross-Origin-Opener-Policy") == "same-origin"
          and r.headers.get("Cross-Origin-Embedder-Policy") == "credentialless")

# ---------------------------------------------------------------- publishing
os.environ["ADMIN_EMAILS"] = "admin@example.com"
admin = client("admin@example.com")
carol = client("carol@example.com")
other_teacher = client("teacher2@example.com")
os.environ["TEACHER_EMAILS"] = "teacher@example.com,teacher2@example.com"
db = server.SessionLocal()
tid = tme["user"]["id"]
period4 = accounts.Course(teacher_id=tid, name="Period 4", app="gameide")
db.add(period4)
db.flush()
for email in ("alice@example.com", "carol@example.com"):
    db.add(accounts.Enrollment(class_id=period4.id, email=email, name=email.split("@")[0]))
db.add(accounts.Course(teacher_id=tid, name="Period 7", app="gameide"))  # a class of the teacher's alice isn't in
# Alice's programming class is PyIDE's: it must never show up in GameIDE.
pyclass = accounts.Course(teacher_id=tid, name="Programming 1", app="pyide")
db.add(pyclass)
db.flush()
db.add(accounts.Enrollment(class_id=pyclass.id, email="alice@example.com", name="alice"))
db.commit()
PYCLASS = pyclass.id
P4 = period4.id
db.close()

GAME = project("pub1", "Coin Run", sprites=[{"frames": ["pic1"]}])
check("a game to publish is saved", put(alice, "pub1", GAME, 0).status_code == 200)
listing = {x["id"]: x for x in alice.get("/api/projects").get_json()["projects"]}
check("My games lists a game's size, not yet published", listing["pub1"]["size"] > 0 and listing["pub1"]["published"] is None)
put(alice, "ico1", project("ico1", "With an icon", sprites=[{"name": "hero", "frames": ["h1"]}, {"name": "Icon", "frames": ["i1", "i2"]}]), 0)
check("…and its picture: the first frame of the sprite named icon",
      {x["id"]: x for x in alice.get("/api/projects").get_json()["projects"]}["ico1"]["icon"] == "i1")
alice.put("/api/projects/pub1/assets/pic1", data=PNG)
settings = alice.get("/api/projects/pub1/publish").get_json()
check("publishing offers the student's own classes", [c["name"] for c in settings["classes"]] == ["Period 4"], settings["classes"])
check("…and their first name as the author, never their email", settings["author"] and "@" not in settings["author"])
check("another editor's classes are never offered (PyIDE's Programming 1)", "Programming 1" not in [c["name"] for c in alice.get("/api/my-classes").get_json()["classes"]])
check("…nor can a game be published to one", alice.post("/api/projects/pub1/publish", json={"title": "x", "visibility": "class", "classId": PYCLASS}).status_code == 400)
check("…nor its gallery be opened through GameIDE", alice.get(f"/api/gallery/{PYCLASS}").status_code == 403)

r = alice.post("/api/projects/pub1/publish", json={"title": "Coin Run", "visibility": "unlisted", "author": "alice@example.com"})
pub = r.get_json()["published"]
SLUG = pub["id"]
check("publishing gives a play link", r.status_code == 200 and pub["url"] == f"/play/{SLUG}", r.get_json())
check("an email as the author name is replaced by a first name", "@" not in pub["author"])
# How many one account may publish: a student 50, a teacher far more (the teacher hit 50).
_was = gamestore.MAX_PUBLISHED_PER_USER
gamestore.MAX_PUBLISHED_PER_USER = 1
put(alice, "lim1", project("lim1", "Second game"), 0)
_r = alice.post("/api/projects/lim1/publish", json={"title": "Second", "visibility": "unlisted"})
check("a student can't publish past the most an account may have", _r.status_code == 413 and "Unpublish one first" in _r.get_json()["error"], _r.get_json())
_tch = client("teacher@example.com")
for _n in ("tlim1", "tlim2"):
    put(_tch, _n, project(_n, "Teacher's game"), 0)
_codes = [_tch.post(f"/api/projects/{_n}/publish", json={"title": "Teacher's", "visibility": "unlisted"}).status_code for _n in ("tlim1", "tlim2")]
check("…but a teacher can publish far more", _codes == [200, 200], _codes)
gamestore.MAX_PUBLISHED_PER_USER = _was
r = anon.get(f"/api/play/{SLUG}")
check("an unlisted game plays for anyone with the link, signed out too", r.status_code == 200 and r.get_json()["project"]["name"] == "Coin Run")
check("…and its page holds no email address", "@example.com" not in r.get_data(as_text=True))
check("its files come with it", anon.get(f"/api/play/{SLUG}/assets/pic1").data == PNG)
check("…and only its own", anon.get(f"/api/play/{SLUG}/assets/nope").status_code == 404)
# Files are kept in memory once for every player (a class opening a game at once): the same
# bytes the second time, and still only for those who may play it.
import publishing as _pubmod
check("a game's file the second time is the same, from memory", anon.get(f"/api/play/{SLUG}/assets/pic1").data == PNG
      and any(k[0] for k in _pubmod.SHARED_FILES.files))
check("the game comes as its project, as published", anon.get(f"/api/play/{SLUG}").get_json().get("info", {}).get("id") == SLUG)
# A cached picture tied to the cookie was downloaded again each time a student's cookie
# changed (every game opened, every minute of activity): the school ran out of bandwidth.
r = alice.get(f"/api/play/{SLUG}/assets/pic1")
check("a game's pictures don't vary by cookie, so the browser reuses them",
      "cookie" not in r.headers.get("Vary", "").lower() and "immutable" in r.headers["Cache-Control"], r.headers.get("Vary"))
check("…nor do a student's own", "cookie" not in alice.get("/api/projects/aaa1/assets/pic1").headers.get("Vary", "").lower())
check("…but the game itself still does (it's checked each time)",
      "cookie" in alice.get(f"/api/play/{SLUG}").headers.get("Vary", "").lower())
check("someone else can't publish your project", bob.post("/api/projects/pub1/publish", json={"title": "x", "visibility": "unlisted"}).status_code == 403)

# A snapshot: the student keeps working; players see the published version until it's published again.
put(alice, "pub1", project("pub1", "Coin Run 2", sprites=[{"frames": ["pic1"]}]), 1)
check("players see the published version, not the one being edited", anon.get(f"/api/play/{SLUG}").get_json()["project"]["name"] == "Coin Run")
alice.post("/api/projects/pub1/publish", json={"title": "Coin Run", "visibility": "unlisted"})
check("…until it is published again", anon.get(f"/api/play/{SLUG}").get_json()["project"]["name"] == "Coin Run 2")
# A file taken out of the game and published again: gone for players, even once it was in memory.
alice.put("/api/projects/pub1/assets/pic9", data=PNG)
put(alice, "pub1", project("pub1", "Coin Run 3", sprites=[{"frames": ["pic1", "pic9"]}]), 2)
alice.post("/api/projects/pub1/publish", json={"title": "Coin Run", "visibility": "unlisted"})
had = anon.get(f"/api/play/{SLUG}/assets/pic9").data == PNG
put(alice, "pub1", project("pub1", "Coin Run 2", sprites=[{"frames": ["pic1"]}]), 3)
alice.post("/api/projects/pub1/publish", json={"title": "Coin Run", "visibility": "unlisted"})
check("a file taken out of a game, published again, is gone for players (memory too)",
      had and anon.get(f"/api/play/{SLUG}/assets/pic9").status_code == 404)

# Saves in the player's account: theirs alone, the newest kept, and kept through an update.
check("a save needs signing in", anon.get(f"/api/play/{SLUG}/save").status_code == 401)
check("a player with no save has none", bob.get(f"/api/play/{SLUG}/save").get_json() == {"data": None, "at": 0})
check("a save is kept in the player's account", bob.put(f"/api/play/{SLUG}/save", json={"data": {"level": 3}, "at": 2000}).get_json()["kept"])
check("…and comes back to them", bob.get(f"/api/play/{SLUG}/save").get_json() == {"data": {"level": 3}, "at": 2000})
check("…and never to anyone else", carol.get(f"/api/play/{SLUG}/save").get_json()["data"] is None
      and "level" not in alice.get(f"/api/play/{SLUG}/save").get_data(as_text=True))
check("an older save sent late is left out", not bob.put(f"/api/play/{SLUG}/save", json={"data": {"level": 1}, "at": 1000}).get_json()["kept"]
      and bob.get(f"/api/play/{SLUG}/save").get_json()["data"] == {"level": 3})
check("a save must be names and values", bob.put(f"/api/play/{SLUG}/save", json={"data": [1, 2], "at": 3000}).status_code == 400)
check("…and say when it was made", bob.put(f"/api/play/{SLUG}/save", json={"data": {}, "at": "now"}).status_code == 400)
check("…and not be huge", bob.put(f"/api/play/{SLUG}/save", json={"data": {"x": "a" * 600_000}, "at": 4000}).status_code == 413)
alice.post("/api/projects/pub1/publish", json={"title": "Coin Run", "visibility": "unlisted"})
check("publishing again (an update) keeps everyone's saves", bob.get(f"/api/play/{SLUG}/save").get_json()["data"] == {"level": 3})

# Class games: members, its teacher and admins only.
r = alice.post("/api/projects/pub1/publish", json={"title": "Coin Run", "visibility": "class", "classId": P4 + 1})
check("a game can't go to a class its author isn't in", r.status_code == 400)
alice.post("/api/projects/pub1/publish", json={"title": "Coin Run", "visibility": "class", "classId": P4})
check("a class game needs signing in", anon.get(f"/api/play/{SLUG}").status_code == 401)
check("…is closed to someone outside the class", bob.get(f"/api/play/{SLUG}").status_code == 403)
check("…open to a classmate", carol.get(f"/api/play/{SLUG}").status_code == 200)
check("…to its teacher", teacher.get(f"/api/play/{SLUG}").status_code == 200)
check("…and to an admin", admin.get(f"/api/play/{SLUG}").status_code == 200)
check("…and its files are closed the same way, in memory or not",
      carol.get(f"/api/play/{SLUG}/assets/pic1").data == PNG and bob.get(f"/api/play/{SLUG}/assets/pic1").status_code == 403)
check("…and so are saves", bob.get(f"/api/play/{SLUG}/save").status_code == 403
      and bob.put(f"/api/play/{SLUG}/save", json={"data": {"level": 9}, "at": 9000}).status_code == 403)
g = carol.get(f"/api/gallery/{P4}").get_json()
check("it is in the class's gallery", [x["id"] for x in g["games"]] == [SLUG], g)
check("the gallery is only for its class", bob.get(f"/api/gallery/{P4}").status_code == 403)

# Public: waits for a teacher, then is on Explore.
r = alice.post("/api/projects/pub1/publish", json={"title": "Coin Run", "visibility": "public", "tags": ["arcade", "nonsense"]})
check("a student's public game waits for approval", r.get_json()["published"]["status"] == "pending")
check("…with only real tags kept", r.get_json()["published"]["tags"] == ["arcade"])
check("…and isn't on Explore yet", SLUG not in [x["id"] for x in anon.get("/api/explore").get_json()["games"]])
check("…though its link plays", anon.get(f"/api/play/{SLUG}").status_code == 200)
mod = teacher.get("/api/moderation").get_json()
check("its teacher sees it waiting", [x["id"] for x in mod["pending"]] == [SLUG], mod["pending"])
check("students can't open the approval queue", alice.get("/api/moderation").status_code == 403)
check("another class's teacher can't approve it", other_teacher.post(f"/api/moderation/{SLUG}", json={"action": "approve"}).status_code == 403)
check("its teacher approves it", teacher.post(f"/api/moderation/{SLUG}", json={"action": "approve"}).status_code == 200)
listed = anon.get("/api/explore?sort=new").get_json()["games"]
check("…and then it is on Explore, for anyone", [x["id"] for x in listed] == [SLUG] and listed[0]["author"] != "alice@example.com", listed)
check("Explore searches titles", [x["id"] for x in anon.get("/api/explore?q=coin").get_json()["games"]] == [SLUG])
check("…and filters by tag", anon.get("/api/explore?tag=puzzle").get_json()["games"] == [])
r = alice.post("/api/projects/pub1/publish", json={"title": "Coin Run", "visibility": "public"})
check("publishing again puts it back in the queue (an approved game can't be swapped)", r.get_json()["published"]["status"] == "pending")
teacher.post(f"/api/moderation/classes/{P4}", json={"autoApprove": True})
r = alice.post("/api/projects/pub1/publish", json={"title": "Coin Run", "visibility": "public", "allowRemix": True})
check("a class set to approve by itself lets it straight onto Explore", r.get_json()["published"]["status"] == "approved")
check("only a class's own teacher can change that", other_teacher.post(f"/api/moderation/classes/{P4}", json={"autoApprove": False}).status_code == 403)
put(teacher, "tch1", project("tch1", "Demo"), 0)
r = teacher.post("/api/projects/tch1/publish", json={"title": "Demo", "visibility": "public"})
check("a teacher's public game needs no approval", r.get_json()["published"]["status"] == "approved")
check("My games shows that a game is published, and how", {x["id"]: x for x in alice.get("/api/projects").get_json()["projects"]}["pub1"]["published"] == "public")

# Playing: plays, likes, remixes, reports.
p1 = anon.post(f"/api/play/{SLUG}/played").get_json()["plays"]
p2 = anon.post(f"/api/play/{SLUG}/played").get_json()["plays"]
check("a play is counted once per visit", p2 == p1 == 1, (p1, p2))
check("liking needs signing in", anon.post(f"/api/play/{SLUG}/like").status_code == 401)
check("a like counts", bob.post(f"/api/play/{SLUG}/like").get_json() == {"liked": True, "likes": 1})
check("…and a second press takes it back", bob.post(f"/api/play/{SLUG}/like").get_json() == {"liked": False, "likes": 0})
r = bob.post(f"/api/play/{SLUG}/remix")
new = r.get_json().get("slug")
check("a remix copies the game into the remixer's games", r.status_code == 200 and new in [x["id"] for x in bob.get("/api/projects").get_json()["projects"]], r.get_json())
data = bob.get(f"/api/projects/{new}").get_json()["data"]
check("…crediting where it came from", data.get("remixOf") == {"id": SLUG, "title": "Coin Run", "author": pub["author"]} and data["id"] == new)
check("…with its files", bob.get(f"/api/projects/{new}/assets/pic1").data == PNG)
alice.post("/api/projects/pub1/publish", json={"title": "Coin Run", "visibility": "public", "allowRemix": False})
check("a game its author won't let be remixed can't be", bob.post(f"/api/play/{SLUG}/remix").status_code == 403)
check("reporting needs a reason", bob.post(f"/api/play/{SLUG}/report", json={"reason": " "}).status_code == 400)
check("a report is taken", bob.post(f"/api/play/{SLUG}/report", json={"reason": "bad words in it"}).status_code == 200)
mod = teacher.get("/api/moderation").get_json()
check("its teacher sees the report", [x["reports"] for x in mod["reported"]] == [["bad words in it"]], mod["reported"])
check("…and so does an admin", [x["id"] for x in admin.get("/api/moderation").get_json()["reported"]] == [SLUG])
teacher.post(f"/api/moderation/{SLUG}", json={"action": "takedown", "note": "language"})
check("a game taken down is gone for players", anon.get(f"/api/play/{SLUG}").status_code == 404)
check("…and from Explore", SLUG not in [x["id"] for x in anon.get("/api/explore").get_json()["games"]])
check("…but its author can still open it", alice.get(f"/api/play/{SLUG}").status_code == 200)
check("…and its reports are handled", teacher.get("/api/moderation").get_json()["reported"] == [])
teacher.post(f"/api/moderation/{SLUG}", json={"action": "restore"})
check("restoring brings it back", anon.get(f"/api/play/{SLUG}").status_code == 200)
check("only admins feature games", teacher.post(f"/api/moderation/{SLUG}", json={"action": "feature"}).status_code == 400)
admin.post(f"/api/moderation/{SLUG}", json={"action": "feature"})
check("…and featured games are on Explore's Featured", [x["id"] for x in anon.get("/api/explore?sort=featured").get_json()["games"]] == [SLUG])
check("unpublishing takes the link down", alice.delete("/api/projects/pub1/publish").status_code == 200 and anon.get(f"/api/play/{SLUG}").status_code == 404)

# A game whose pictures haven't all reached the server isn't published, rather
# than published without them (its play page was missing them, with nothing said).
put(alice, "halfup", project("halfup", "Half up", sprites=[{"name": "hero", "frames": ["hu1", "hu2"]}]), 0)
alice.put("/api/projects/halfup/assets/hu1", data=PNG)
r = alice.post("/api/projects/halfup/publish", json={"title": "Half up", "visibility": "unlisted"})
check("publishing waits for every picture: one missing, and it's refused, saying so", r.status_code == 409 and "1 of this game's 2" in r.get_json()["error"], r.get_json())
_hdb = server.SessionLocal()
check("…and nothing was published", _hdb.query(gamestore.Published).filter_by(title="Half up").count() == 0)
_hdb.close()
alice.put("/api/projects/halfup/assets/hu2", data=PNG)
r = alice.post("/api/projects/halfup/publish", json={"title": "Half up", "visibility": "unlisted"})
_hid = (r.get_json().get("published") or {}).get("id")
_hu = client().get(f"/api/play/{_hid}/assets/hu2")
check("…and once it's there, it's published with both, byte for byte", r.status_code == 200 and _hu.status_code == 200
      and _hu.data == PNG and _hu.content_type.startswith("image/png"), (_hu.status_code, _hu.content_type))

# ---------------------------------------------------------------- classes (classes.py)
import classes  # noqa: E402

# A class made on the page, with students added by email (no Classroom).
r = teacher.post("/api/classes", json={"name": "Game Design P2"})
GD = r.get_json()["id"]
check("a teacher makes a class", r.status_code == 201)
check("a student can't make one", alice.post("/api/classes", json={"name": "Mine"}).status_code == 403)
r = teacher.post(f"/api/classes/{GD}/students", json={"emails": "Dana@Example.com, erin@example.com\nnot-an-email"})
check("students are added by email, and a typo is named", r.status_code == 400 and "not-an-email" in r.get_json()["error"])
teacher.post(f"/api/classes/{GD}/students", json={"emails": "Dana@Example.com, erin@example.com dana@example.com"})
dana, erin = client("dana@example.com"), client("erin@example.com")
check("…once each, by lower-case email", sorted(s["email"] for s in teacher.get(f"/api/classes/{GD}").get_json()["students"]) == ["dana@example.com", "erin@example.com"])
check("a student finds the class they're on the roster of", "Game Design P2" in [c["name"] for c in dana.get("/api/classes").get_json()["classes"]])
check("…and not one they aren't", "Game Design P2" not in [c["name"] for c in alice.get("/api/classes").get_json()["classes"]])
check("…nor another editor's classes", "Programming 1" not in [c["name"] for c in teacher.get("/api/classes").get_json()["classes"]]
      and "Programming 1" not in [c["name"] for c in alice.get("/api/classes").get_json()["classes"]])
check("a class's page is closed to students not in it", alice.get(f"/api/classes/{GD}").status_code == 403)
check("…to another teacher", other_teacher.get(f"/api/classes/{GD}").status_code == 403)
check("…and another editor's class isn't here at all", teacher.get(f"/api/classes/{PYCLASS}").status_code == 404)
check("only its teacher changes its roster", dana.post(f"/api/classes/{GD}/students", json={"emails": "x@example.com"}).status_code == 403)

# An assignment from one of the teacher's games.
put(teacher, "lvl1", project("lvl1", "Platformer", sprites=[{"name": "hero", "frames": ["hero1"]}]), 0)
teacher.put("/api/projects/lvl1/assets/hero1", data=PNG)
r = teacher.post(f"/api/classes/{GD}/assignments", json={"title": "Make a level", "project": "lvl1", "outOf": 10, "dueAt": "2030-05-01T03:59"})
A = r.get_json().get("slug")
STARTER = r.get_json().get("starter")
check("a teacher makes an assignment from one of their games", r.status_code == 201 and A and STARTER != "lvl1", r.get_json())
check("…not from someone else's", teacher.post(f"/api/classes/{GD}/assignments", json={"title": "x", "project": "pub1"}).status_code == 400)
check("…and not in another teacher's class", other_teacher.post(f"/api/classes/{GD}/assignments", json={"title": "x", "project": "lvl1"}).status_code == 403)
check("the starter is kept off the teacher's My Games", STARTER not in [x["id"] for x in teacher.get("/api/projects").get_json()["projects"]])
put(teacher, "lvl1", project("lvl1", "Platformer, changed later"), 1)
check("…and is a copy: changing the game afterwards doesn't change it",
      teacher.get(f"/api/projects/{STARTER}").get_json()["data"]["name"] == "Make a level (starter)")
page = dana.get(f"/api/classes/{GD}").get_json()
item = [i for i in page["items"] if i["kind"] == "assignment"][0]
check("the class's page lists it for students, with its due date", item["slug"] == A and item["dueAt"] == "2030-05-01T03:59:00Z" and item["project"] is None, item)
check("a student can't see the class's roster", "students" not in page)

# Starting it: a copy of the starter, the same one every time.
r = dana.post(f"/api/assignments/{A}/start")
DP = r.get_json()["project"]
check("opening it gives a student their own copy", r.status_code == 201 and DP not in (STARTER, "lvl1"))
check("…the same game the second time", (dana.post(f"/api/assignments/{A}/start").get_json() or {}).get("project") == DP)
dgame = dana.get(f"/api/projects/{DP}").get_json()
check("…named for the assignment, with its id its own", dgame["data"]["name"] == "Make a level" and dgame["data"]["id"] == DP and dgame["readOnly"] is False)
check("…and its own copies of the files", dana.get(f"/api/projects/{DP}/assets/hero1").data == PNG)
check("…on their My Games", DP in [x["id"] for x in dana.get("/api/projects").get_json()["projects"]])
check("the teacher opening it gets the starter, to change", teacher.post(f"/api/assignments/{A}/start").get_json() == {"project": STARTER, "starter": True})

# Who can read the student's game.
check("its teacher can open it — read only", teacher.get(f"/api/projects/{DP}").get_json().get("readOnly") is True)
check("…and its files", teacher.get(f"/api/projects/{DP}/assets/hero1").data == PNG)
check("…but never save over it", put(teacher, DP, dict(dgame["data"], name="hacked"), 1).status_code == 409)
check("…nor add files to it", teacher.put(f"/api/projects/{DP}/assets/zz", data=PNG).status_code == 403)
check("another student can't open it", erin.get(f"/api/projects/{DP}").status_code == 403)
check("…nor another teacher", other_teacher.get(f"/api/projects/{DP}").status_code == 403)
check("…nor its files", other_teacher.get(f"/api/projects/{DP}/assets/hero1").status_code == 403)
check("a teacher can't open a student's games that aren't assignment work", teacher.get("/api/projects/ico1").status_code == 403)
check("the editor learns the game is an assignment", dana.get(f"/api/projects/{DP}/assignment").get_json()["assignment"]["slug"] == A)
check("…and an ordinary game isn't", alice.get("/api/projects/ico1/assignment").get_json()["assignment"] is None)

# Turning in.
check("nobody else can turn a student's game in", erin.post(f"/api/projects/{DP}/turn-in").status_code == 404)
check("an ordinary game has nothing to be turned in to", alice.post("/api/projects/ico1/turn-in").status_code == 400)
r = dana.post(f"/api/projects/{DP}/turn-in")
check("a student turns it in", r.status_code == 200 and r.get_json()["times"] == 1, r.get_json())
put(dana, DP, dict(dgame["data"], name="Made a level, more"), dgame["version"])
res = teacher.get(f"/api/assignments/{A}").get_json()
row = {x["email"]: x for x in res["rows"]}
check("the teacher sees every student on the roster", sorted(row) == ["dana@example.com", "erin@example.com"], sorted(row))
check("…the game, when it was last changed, and when it was turned in",
      row["dana@example.com"]["project"] == DP and row["dana@example.com"]["updated"] and row["dana@example.com"]["turnedIn"])
check("…and who hasn't started", row["erin@example.com"]["project"] is None and row["erin@example.com"]["turnedIn"] is None)
VID = row["dana@example.com"]["version"]
frozen = teacher.get(f"/api/projects/{DP}/versions/{VID}").get_json()
check("what was turned in stays as it was, while the student carries on", frozen["data"]["name"] == "Make a level" and frozen["kind"] == "turned-in", frozen.get("kind"))
check("…and in the student's own History, as turned in", any(v["kind"] == "turned-in" for v in dana.get(f"/api/projects/{DP}/versions").get_json()["versions"]))
check("the assignment's results are its teacher's only", other_teacher.get(f"/api/assignments/{A}").status_code == 403
      and dana.get(f"/api/assignments/{A}").status_code == 403)
check("the editor says it changed since it was turned in", dana.get(f"/api/projects/{DP}/assignment").get_json()["assignment"]["changedSince"] is True)

# Comments.
check("a teacher comments on a student's game", teacher.post(f"/api/projects/{DP}/comments", json={"text": "Nice jump!"}).status_code == 201)
check("another student can't", erin.post(f"/api/projects/{DP}/comments", json={"text": "lol"}).status_code == 404)
check("…nor read them", erin.get(f"/api/projects/{DP}/comments").status_code == 404)
item = [i for i in dana.get(f"/api/classes/{GD}").get_json()["items"] if i["kind"] == "assignment"][0]
check("the student's class page says there's a new comment", item["unread"] == 1 and item["project"] == DP and item["turnedIn"], item)
cs = dana.get(f"/api/projects/{DP}/comments").get_json()["comments"]
check("…which they read, marked as their teacher's", [c["text"] for c in cs] == ["Nice jump!"] and cs[0]["teacher"] and not cs[0]["mine"])
check("…and then it isn't new", [i for i in dana.get(f"/api/classes/{GD}").get_json()["items"] if i["kind"] == "assignment"][0]["unread"] == 0)
dana.post(f"/api/projects/{DP}/comments", json={"text": "Thanks!"})
check("a reply shows as new on the teacher's results", {x["email"]: x for x in teacher.get(f"/api/assignments/{A}").get_json()["rows"]}["dana@example.com"]["unread"] == 1)
check("comments are only for assignment work", alice.post("/api/projects/ico1/comments", json={"text": "hi"}).status_code == 400)

# Scores.
check("a score is given", teacher.post(f"/api/assignments/{A}/score", json={"student": dana.get("/api/me").get_json()["user"]["id"], "score": 9}).status_code == 200)
check("…and the student sees it", [i for i in dana.get(f"/api/classes/{GD}").get_json()["items"] if i["kind"] == "assignment"][0]["score"] == 9)
check("only by the assignment's teacher", other_teacher.post(f"/api/assignments/{A}/score", json={"student": 1, "score": 1}).status_code == 403)
erin.post(f"/api/assignments/{A}/start")
EID = erin.get("/api/me").get_json()["user"]["id"]
check("work never turned in can be scored too", teacher.post(f"/api/assignments/{A}/score", json={"student": EID, "score": 4}).status_code == 200)
erow = {x["email"]: x for x in teacher.get(f"/api/assignments/{A}").get_json()["rows"]}["erin@example.com"]
check("…freezing what was scored, without calling it turned in", erow["score"] == 4 and erow["turnedIn"] is None and erow["version"])

# Duplicating to demo.
r = teacher.post(f"/api/projects/{DP}/duplicate")
demo = r.get_json().get("project")
check("a teacher copies a student's game into their own, to show the class", r.status_code == 201
      and teacher.get(f"/api/projects/{demo}").get_json()["readOnly"] is False
      and "dana" in teacher.get(f"/api/projects/{demo}").get_json()["data"]["name"].lower())
check("…with its files", teacher.get(f"/api/projects/{demo}/assets/hero1").data == PNG)
check("…or the version turned in", teacher.get("/api/projects/" + teacher.post(f"/api/projects/{DP}/duplicate", json={"version": VID}).get_json()["project"]).get_json()["data"]["name"] == "Make a level (from Dana)")
check("a student can't copy someone's game that way", erin.post(f"/api/projects/{DP}/duplicate").status_code == 403)

# Hiding, archiving, deleting, copying.
iid = item["id"]
teacher.post(f"/api/classes/{GD}/items/{iid}", json={"hidden": True})
check("a hidden assignment is off the students' page", [i for i in dana.get(f"/api/classes/{GD}").get_json()["items"] if i["kind"] == "assignment"] == [])
check("…but still on the teacher's, marked", [i["hidden"] for i in teacher.get(f"/api/classes/{GD}").get_json()["items"]] == [True])
newbie = client("fay@example.com")
check("…and can't be started", newbie.post(f"/api/assignments/{A}/start").status_code == 403)
check("…though a game already started still opens", dana.post(f"/api/assignments/{A}/start").get_json()["project"] == DP)
teacher.post(f"/api/classes/{GD}/items/{iid}", json={"hidden": False})
check("an assignment students turned in can't be deleted", teacher.delete(f"/api/assignments/{A}").status_code == 409)
r = teacher.post(f"/api/assignments/{A}/copy", json={"class": P4})
B = r.get_json().get("slug")
check("an assignment is copied to another class, with a link of its own", r.status_code == 201 and B != A)
check("…with none of the students' work", teacher.get(f"/api/assignments/{B}").get_json()["rows"][0]["project"] is None)
check("…only to the teacher's own classes", teacher.post(f"/api/assignments/{A}/copy", json={"class": PYCLASS}).status_code == 400)
set_notes(teacher, B, "```quiz\nOne?\nanswer: one\n```\n```tests\nuses for\n```")
check("an assignment nobody turned in is deleted, notes and all", teacher.delete(f"/api/assignments/{B}").status_code == 200
      and teacher.get(f"/api/assignments/{B}").status_code == 404)
teacher.post(f"/api/assignments/{A}", json={"archived": True})
check("an archived assignment is off the students' page", [i for i in dana.get(f"/api/classes/{GD}").get_json()["items"] if i["kind"] == "assignment"] == [])
check("…and their game is still theirs", dana.get(f"/api/projects/{DP}").status_code == 200)
check("…and can't be turned in", dana.post(f"/api/projects/{DP}/turn-in").status_code == 403)
teacher.post(f"/api/assignments/{A}", json={"archived": False})
g = teacher.post(f"/api/classes/{GD}/groups", json={"title": "Week 1"}).get_json()["id"]
ids = [i["id"] for i in teacher.get(f"/api/classes/{GD}").get_json()["items"]]
check("a new group goes on top", ids[0] == g)
teacher.post(f"/api/classes/{GD}/order", json={"items": list(reversed(ids))})
check("the page is put in the teacher's order", [i["id"] for i in teacher.get(f"/api/classes/{GD}").get_json()["items"]] == list(reversed(ids)))
check("…and the students see it the same", [i["id"] for i in dana.get(f"/api/classes/{GD}").get_json()["items"]] == list(reversed(ids)))

# The week's calendar (save_calendar): the shared classes.calendar, as typed.
def calendar_of(cid):
    db = server.SessionLocal()
    try:
        return db.get(accounts.Course, cid).calendar
    finally:
        db.close()


check("a class starts with no calendar", teacher.get(f"/api/classes/{GD}").get_json()["calendar"] == ""
      and dana.get(f"/api/classes/{GD}").get_json()["calendar"] == "")
r = teacher.post(f"/api/classes/{GD}/calendar", json={"calendar": "\nMonday:\nLevel 1\nTuesday: playtest\n\n"})
check("the teacher saves the week, stored as typed with its ends trimmed",
      r.status_code == 200 and calendar_of(GD) == "Monday:\nLevel 1\nTuesday: playtest")
check("…and the class's students are sent it", dana.get(f"/api/classes/{GD}").get_json()["calendar"] == calendar_of(GD))
check("…on that class only", calendar_of(P4) == "")
r = teacher.post(f"/api/classes/{GD}/calendar", json={"calendar": "Monday:\nA", "also": [P4]})
check("Also post to puts the same week on the teacher's other class",
      r.status_code == 200 and calendar_of(GD) == calendar_of(P4) == "Monday:\nA" and r.get_json()["posted"] == 2)
OTHERS = other_teacher.post("/api/classes", json={"name": "Their class"}).get_json()["id"]
r = teacher.post(f"/api/classes/{GD}/calendar", json={"calendar": "Monday:\nB", "also": [P4, OTHERS]})
check("another teacher's class in the list refuses the whole save",
      r.status_code == 404 and calendar_of(GD) == calendar_of(P4) == "Monday:\nA" and calendar_of(OTHERS) == "")
r = teacher.post(f"/api/classes/{GD}/calendar", json={"calendar": "Monday:\nB", "also": [PYCLASS]})
check("…so does the teacher's own class in another editor", r.status_code == 404 and calendar_of(PYCLASS) == "")
check("also that isn't a list of classes is refused",
      teacher.post(f"/api/classes/{GD}/calendar", json={"calendar": "x", "also": str(P4)}).status_code == 400)
check("another teacher can't set it", other_teacher.post(f"/api/classes/{GD}/calendar", json={"calendar": "x"}).status_code == 403
      and calendar_of(GD) == "Monday:\nA")
check("a student can't", dana.post(f"/api/classes/{GD}/calendar", json={"calendar": "x"}).status_code == 403)
check("something that isn't text is refused", teacher.post(f"/api/classes/{GD}/calendar", json={"calendar": 5}).status_code == 400)
check("one too long is refused",
      teacher.post(f"/api/classes/{GD}/calendar", json={"calendar": "x" * (classes.MAX_CALENDAR + 1)}).status_code == 413)
check("Clear takes it off", teacher.post(f"/api/classes/{GD}/calendar", json={"calendar": ""}).status_code == 200
      and dana.get(f"/api/classes/{GD}").get_json()["calendar"] == "")
teacher.post(f"/api/classes/{P4}/calendar", json={"calendar": ""})
other_teacher.delete(f"/api/classes/{OTHERS}")
check("a deleted game of a student's comes back when the assignment is opened",
      dana.delete(f"/api/projects/{DP}").status_code == 200 and dana.post(f"/api/assignments/{A}/start").get_json()["project"] == DP
      and dana.get(f"/api/projects/{DP}").status_code == 200)
r = teacher.get("/a/" + A)
check("the assignment's link goes to the editor's own page", r.status_code == 302 and r.headers["Location"].endswith("/#/a/" + A))

# Google Classroom, with Google replaced: nothing here reaches the network.
os.environ["GOOGLE_CLIENT_ID"], os.environ["GOOGLE_CLIENT_SECRET"] = "cid", "csecret"
calls = []
STUDENTS = {"students": [{"userId": "g1", "profile": {"emailAddress": "Dana@example.com", "name": {"fullName": "Dana D"}}},
                         {"userId": "g2", "profile": {"emailAddress": "gus@example.com", "name": {"fullName": "Gus G"}}}]}


def fake_post(url, data):
    calls.append(("POST", url))
    if data.get("grant_type") == "refresh_token":
        return 200, {"access_token": "tok"}
    if data.get("grant_type") == "authorization_code":
        return 200, {"access_token": "tok", "refresh_token": "refresh", "scope": " ".join(classes.CLASSROOM_SCOPES)}
    return 200, {}


def fake_get(url, token, params=None):
    calls.append(("GET", url))
    if url.endswith("/userinfo"):
        return 200, {"email": "teacher@example.com"}
    if url.endswith("/courses"):
        return 200, {"courses": [{"id": "555", "name": "Game Design", "section": "P3"}]}
    if url.endswith("/courses/555"):
        return 200, {"id": "555", "name": "Game Design", "section": "P3"}
    if url.endswith("/students"):
        return 200, STUDENTS
    if url.endswith("/courseWork/w1"):
        return 200, {"id": "w1", "state": "PUBLISHED"}
    if url.endswith("/studentSubmissions"):
        return 200, {"studentSubmissions": [{"userId": "g1", "id": "s1"}]}
    return 404, {}


def fake_api(method, url, token, body=None, params=None):
    calls.append((method, url, body))
    if method == "POST" and url.endswith("/courseWork"):
        return 200, {"id": "w1", "alternateLink": "https://classroom.example/w1"}
    return 200, {}


classes._google_post, classes._google_get, classes._google_api = fake_post, fake_get, fake_api
check("Classroom isn't connected at first", teacher.get("/api/classes").get_json()["classroom"]["connected"] is False)
r = teacher.get("/classroom/connect")
state = __import__("urllib.parse").parse.parse_qs(__import__("urllib.parse").parse.urlparse(r.headers["Location"]).query)["state"][0]
check("a callback that didn't start here is refused", teacher.get("/classroom/callback?state=forged&code=x").status_code == 400)
teacher.get("/classroom/connect")
with teacher.session_transaction() as sess:
    state = sess["classroom_state"]
r = teacher.get(f"/classroom/callback?state={state}&code=x")
check("connecting Classroom keeps the teacher's token, encrypted", r.status_code == 302 and teacher.get("/api/classes").get_json()["classroom"]["connected"])
db = server.SessionLocal()
check("…never stored as it came", db.query(accounts.ClassroomLink).filter_by(app="gameide").first().refresh_token != "refresh")
db.close()
check("a student can't start a Classroom connection", alice.get("/classroom/connect").status_code == 404)
courses = teacher.get("/api/classroom/courses").get_json()["courses"]
check("the teacher's Classroom classes are listed to bring in", courses[0]["id"] == "555")
r = teacher.post("/api/classes", json={"name": "Game Design P3", "course": "555"})
CR = r.get_json()["id"]
check("a class brought in from Classroom gets its roster at once", r.get_json()["students"] == 2, r.get_json())
cpage = teacher.get(f"/api/classes/{CR}").get_json()
check("…by lower-case email, with names", {s["email"]: s["name"] for s in cpage["students"]} == {"dana@example.com": "Dana D", "gus@example.com": "Gus G"})
check("a Classroom class's roster can't be typed into", teacher.post(f"/api/classes/{CR}/students", json={"emails": "z@example.com"}).status_code == 409)
STUDENTS["students"] = STUDENTS["students"][:1]
teacher.post(f"/api/classes/{CR}/roster")
check("Sync roster drops a student who left", [s["email"] for s in teacher.get(f"/api/classes/{CR}").get_json()["students"]] == ["dana@example.com"])
put(teacher, "lvl2", project("lvl2", "Maze"), 0)
C = teacher.post(f"/api/classes/{CR}/assignments", json={"title": "Maze", "project": "lvl2"}).get_json()["slug"]
check("posting needs points first", teacher.post(f"/api/assignments/{C}/classroom/post").status_code == 400)
# Due in the past on purpose: last week's work is posted to send its grades,
# and refusing a past date locked the teacher out.
teacher.post(f"/api/assignments/{C}", json={"outOf": 20, "dueAt": "2020-01-01T04:59"})
r = teacher.post(f"/api/assignments/{C}/classroom/post", json={"draft": False})
made = [c for c in calls if c[0] == "POST" and c[1].endswith("/courseWork")]
check("posting makes Classroom coursework with the assignment's link, points and due date", r.status_code == 200
      and made[-1][2]["materials"][0]["link"]["url"].endswith("/a/" + C) and made[-1][2]["maxPoints"] == 20
      and made[-1][2].get("dueDate") == {"year": 2020, "month": 1, "day": 1}, r.get_json())
check("…in the class's own course", made[-1][1].endswith("/courses/555/courseWork"))
dana.post(f"/api/assignments/{C}/start")
teacher.post(f"/api/assignments/{C}/score", json={"student": dana.get("/api/me").get_json()["user"]["id"], "score": 18})
r = teacher.post(f"/api/assignments/{C}/classroom/sync").get_json()
patch = [c for c in calls if c[0] == "PATCH"]
check("Sync sends each score as a draft grade to that student's submission", r["sent"] == 1 and patch[-1][1].endswith("/studentSubmissions/s1")
      and patch[-1][2] == {"draftGrade": 18.0}, r)
check("…and the results say it's in Classroom", {x["email"]: x for x in teacher.get(f"/api/assignments/{C}").get_json()["rows"]}["dana@example.com"]["synced"])
check("another teacher can't sync it", other_teacher.post(f"/api/assignments/{C}/classroom/sync").status_code == 403)
teacher.post("/classroom/disconnect")
check("disconnecting forgets the token", teacher.get("/api/classes").get_json()["classroom"]["connected"] is False)
os.environ.pop("GOOGLE_CLIENT_ID")
os.environ.pop("GOOGLE_CLIENT_SECRET")
check("deleting a class archives its assignments and keeps the students' games",
      teacher.delete(f"/api/classes/{CR}").status_code == 200 and teacher.get(f"/api/assignments/{C}").get_json()["archived"]
      and dana.post(f"/api/assignments/{C}/start").status_code == 200)

# ---------------------------------------------------------------- XP (rewards.py)
import xp  # noqa: E402

XC = teacher.post("/api/classes", json={"name": "XP class"}).get_json()["id"]
teacher.post(f"/api/classes/{XC}/students", json={"emails": "xa@example.com xb@example.com xc@example.com"})
xa, xb, xc = client("xa@example.com"), client("xb@example.com"), client("xc@example.com")
ids = {}
for name, c in (("xa", xa), ("xb", xb), ("xc", xc)):
    ids[name] = c.get("/api/me").get_json()["user"]["id"]
card = xa.get("/api/me/xp").get_json()
check("a student's XP card starts at level 1 with nothing", card.get("xp") == 0 and card.get("level") == 1 and card.get("earns") is True, card)
check("…with the avatars to pick from", len(card.get("avatars", [])) == len(xp.AVATARS))
check("a teacher doesn't earn XP", teacher.get("/api/me/xp").get_json().get("earns") is False)

# A game that ran: paid only after working long enough, and only for changed code.
news0 = xa.get("/api/me/xp/news").get_json()
r = xa.post("/api/xp/run", json={"code": "abc123"}).get_json()
check("a run pays nothing before enough working time", r.get("awarded") == 0 and r.get("minutes", 0) > 0, r)
with xa.session_transaction() as sess:
    sess["busy"] = xp.RUN_EVERY_SECONDS
r = xa.post("/api/xp/run", json={"code": "abc123"}).get_json()
check("…and RUN_XP once the student has worked long enough", r.get("awarded") == xp.RUN_XP, r)
# The paid run's source is moved to another minute, so it is the time check
# that refuses the next claim, not the two colliding on the same minute.
db = server.SessionLocal()
db.query(accounts.XpAward).filter(accounts.XpAward.user_id == ids["xa"]).update({"source": "run:1"}, synchronize_session=False)
db.commit()
db.close()
with xa.session_transaction() as sess:
    sess["busy"] = xp.RUN_EVERY_SECONDS
check("…not twice inside the time, however long the session says", xa.post("/api/xp/run", json={"code": "zzz999"}).get_json().get("awarded") == 0)
db = server.SessionLocal()
db.query(accounts.XpAward).filter(accounts.XpAward.user_id == ids["xa"]).update(
    {"created_at": accounts.now() - __import__("datetime").timedelta(hours=1)}, synchronize_session=False)
db.commit()
db.close()
with xa.session_transaction() as sess:
    sess["busy"] = xp.RUN_EVERY_SECONDS
check("…nor for the same code again", xa.post("/api/xp/run", json={"code": "abc123"}).get_json().get("same") is True)
with teacher.session_transaction() as sess:
    sess["busy"] = xp.RUN_EVERY_SECONDS
check("a teacher's run pays nothing", teacher.post("/api/xp/run", json={"code": "t1"}).get_json().get("awarded") == 0)
with xa.session_transaction() as sess:
    sess["busy"] = 0
    sess["act"] = int(time.time()) - 200
xa.post("/api/alive")
with xa.session_transaction() as sess:
    busy = sess.get("busy", 0)
check("working time is counted as the student works", 190 <= busy <= 400, busy)

# The teacher's XP, with a reason.
r = teacher.post(f"/api/classes/{XC}/xp", json={"students": [ids["xa"], ids["xb"]], "xp": 30, "reason": "Helped debug"})
check("a teacher gives XP to students in their class", r.status_code == 200 and xa.get("/api/me/xp").get_json()["xp"] == 30 + xp.RUN_XP)
news = xa.get(f"/api/me/xp/news?after={news0['latest']}").get_json()
check("…which pops up for the student, with the reason (and runs don't)", [a["reason"] for a in news["awards"]] == ["Helped debug"], news)
check("another teacher can't give XP in this class", other_teacher.post(f"/api/classes/{XC}/xp", json={"student": ids["xa"], "xp": 5}).status_code == 403)
check("…nor can it go to someone not in the class", teacher.post(f"/api/classes/{XC}/xp", json={"student": ids["xa"] + 1000, "xp": 5}).status_code == 404)
check("a student can't give XP", xa.post(f"/api/classes/{XC}/xp", json={"student": ids["xa"], "xp": 500}).status_code == 403)
r = teacher.post(f"/api/classes/{XC}/xp", json={"students": [ids["xb"], ids["xc"]], "xp": -50, "reason": "Late"}).get_json()
check("a penalty never takes XP below 0, and names who it skipped", xb.get("/api/me/xp").get_json()["xp"] == 0 and len(r.get("skipped", [])) == 1, r)

# XP from another editor counts: one total per person.
db = server.SessionLocal()
db.add(accounts.XpAward(user_id=ids["xc"], app="pyide", source="quiz:1:x", xp=70, reason="Question in PyIDE"))
db.commit()
db.close()
b = xa.get(f"/api/classes/{XC}/board").get_json()
check("the class's board ranks everyone by their whole XP, PyIDE's included",
      [(r["name"], r["xp"]) for r in b["board"]] == [("Xc", 70), ("Xa", 30 + xp.RUN_XP), ("Xb", 0)], b.get("board"))
check("…by first name and initial, never an email", "@" not in json.dumps(b))
check("…closed to anyone outside the class", alice.get(f"/api/classes/{XC}/board").status_code == 403)
xc.post("/api/me/board", json={"hidden": True})
check("a student who hides is off the board", "Xc" not in [r["name"] for r in xa.get(f"/api/classes/{XC}/board").get_json()["board"]])
check("…and still earns", xc.get("/api/me/xp").get_json()["xp"] == 70)
check("a teacher with several classes has an all-classes board", isinstance(xa.get(f"/api/classes/{XC}/board").get_json()["all"], list))

# Quests: full marks on an assignment with a reward.
put(teacher, "q1", project("q1", "Quest game"), 0)
Q = teacher.post(f"/api/classes/{XC}/assignments", json={"title": "Boss level", "project": "q1", "outOf": 10}).get_json()["slug"]
check("only its teacher sets a quest reward", other_teacher.post(f"/api/assignments/{Q}/xp-bonus", json={"xp": 50}).status_code == 403)
teacher.post(f"/api/assignments/{Q}/xp-bonus", json={"xp": 50})
xa.post(f"/api/assignments/{Q}/start")
before = xa.get("/api/me/xp").get_json()["xp"]
teacher.post(f"/api/assignments/{Q}/score", json={"student": ids["xa"], "score": 9})
check("a score short of full marks pays no quest", xa.get("/api/me/xp").get_json()["xp"] == before)
teacher.post(f"/api/assignments/{Q}/score", json={"student": ids["xa"], "score": 10})
check("full marks pays the quest reward", xa.get("/api/me/xp").get_json()["xp"] == before + 50)
teacher.post(f"/api/assignments/{Q}/score", json={"student": ids["xa"], "score": 10})
check("…once", xa.get("/api/me/xp").get_json()["xp"] == before + 50)
qi = [i for i in xa.get(f"/api/classes/{XC}").get_json()["items"] if i.get("slug") == Q][0]
check("the class page marks the quest done", qi.get("xpBonus") == 50 and qi.get("questDone") is True, qi)
xb.post(f"/api/assignments/{Q}/start")
teacher.post(f"/api/assignments/{Q}/xp-bonus", json={"xp": 0})
teacher.post(f"/api/assignments/{Q}/score", json={"student": ids["xb"], "score": 10})
r = teacher.post(f"/api/assignments/{Q}/xp-bonus", json={"xp": 40}).get_json()
check("setting a reward pays those who already have full marks", r.get("paid") == 1 and xb.get("/api/me/xp").get_json()["xp"] == 40, r)
check("an open quest is listed for a student who hasn't done it", [q["title"] for q in xc.get("/api/me/xp").get_json()["quests"]] == ["Boss level"])

# Avatars.
check("an avatar above the student's level is refused", xb.post("/api/me/avatar", json={"avatar": "wizard"}).status_code == 400)
check("…and one that doesn't exist", xb.post("/api/me/avatar", json={"avatar": "nope"}).status_code == 400)
check("one unlocked is saved", xb.post("/api/me/avatar", json={"avatar": "robot"}).get_json().get("avatar") == "robot"
      and [r["avatar"] for r in xa.get(f"/api/classes/{XC}/board").get_json()["board"] if r["name"] == "Xb"] == ["robot"])
pending = xb.post("/api/me/photo", data=PNG, content_type="image/png").get_json().get("pending", "")
check("a student's photo waits for approval", pending.startswith("photo:"))
pslug = pending.split(":", 1)[-1]
check("…seen by nobody else", xa.get(f"/photo/{pslug}").status_code == 404 and anon.get(f"/photo/{pslug}").status_code == 404)
check("…but their teacher", teacher.get(f"/photo/{pslug}").status_code == 200)
check("…and isn't their avatar yet", xb.post("/api/me/avatar", json={"avatar": "photo"}).status_code == 400)
check("a picture that isn't one is refused", xb.post("/api/me/photo", data=b"<svg/>", content_type="image/svg+xml").status_code == 400)
photos = teacher.get(f"/api/classes/{XC}/xp").get_json()["photos"]
check("another teacher can't approve it", other_teacher.post(f"/api/classes/{XC}/photo/{photos[0]['id']}/approve").status_code == 403)
teacher.post(f"/api/classes/{XC}/photo/{photos[0]['id']}/approve")
check("approved, it's their avatar, and anyone can see it", xb.get("/api/me/xp").get_json()["avatar"] == pending
      and anon.get(f"/photo/{pslug}").status_code == 200)

# The token shop.
shopc = xa.get("/api/me/xp").get_json()["shops"]
check("a student sees their teacher's shop, stocked from the starter list", shopc and len(shopc[0]["items"]) == len(xp.SHOP_STARTER), shopc)
cheap = [i for i in shopc[0]["items"] if i["cost"] == 1][0]
check("asking without a token is refused", xa.post("/api/shop/request", json={"item": cheap["id"]}).status_code == 409)
teacher.post(f"/api/classes/{XC}/xp", json={"student": ids["xa"], "xp": 1000, "reason": "Token time"})
r = xa.post("/api/shop/request", json={"item": cheap["id"]})
RQ = (r.get_json() or {}).get("request", {}).get("id")
check("with one, the request is taken and its token held", r.status_code == 200 and r.get_json()["free"] == 0)
check("…so a second can't be asked for", xa.post("/api/shop/request", json={"item": cheap["id"]}).status_code == 409)
check("another teacher can't approve it", other_teacher.post(f"/api/shop/request/{RQ}/approve").status_code == 404)
check("…nor can the student", xa.post(f"/api/shop/request/{RQ}/approve").status_code == 403)
check("its teacher sees it on the class's XP page", [q["id"] for q in teacher.get(f"/api/classes/{XC}/xp").get_json()["requests"]] == [RQ])
teacher.post(f"/api/shop/request/{RQ}/approve")
card = xa.get("/api/me/xp").get_json()
check("approving spends the token", card["tokens"] == 0 and card["free"] == 0, card.get("tokens"))
check("using a token needs one", teacher.post(f"/api/classes/{XC}/tokens", json={"student": ids["xa"]}).status_code == 409)
item = teacher.post("/api/shop/item", json={"name": "Choose the music", "cost": 2})
check("a teacher stocks their shop", item.status_code == 201 and "Choose the music" in [i["name"] for i in teacher.get("/api/shop").get_json()["items"]])
check("…a student can't", xa.post("/api/shop/item", json={"name": "Free A", "cost": 1}).status_code == 403)
teacher.post(f"/api/shop/item/{item.get_json()['id']}", json={"active": False})
check("an item taken off the shelf isn't offered", "Choose the music" not in [i["name"] for i in xa.get("/api/me/xp").get_json()["shops"][0]["items"]])

# Random events.
marks = {c: c.get("/api/me/xp/news").get_json() for c in (xa, xb, xc)}
r = teacher.post(f"/api/classes/{XC}/event").get_json()
ev = r.get("event", {})
check("a random event is drawn and applied", ev.get("title") in [e["title"] for e in xp.EVENTS] and isinstance(ev.get("hits"), list), r)
db = server.SessionLocal()
moved = db.query(accounts.XpAward).filter(accounts.XpAward.source.like("event:%d:%%" % ev.get("id", -1))).count()
db.close()
check("…its XP is rows the event names", moved == len(ev.get("hits", [])))
check("the class's page shows it", (xa.get(f"/api/classes/{XC}/board").get_json().get("event") or {}).get("id") == ev.get("id"))
banner = xa.get(f"/api/classes/{XC}/board").get_json().get("event") or {}
check("…naming who it hit by first name only",
      all(h["name"] == "A classmate" or (" " not in h["name"] and "." not in h["name"]) for h in banner.get("hits", [])),
      banner.get("hits"))
# Every student in the class gets the event's popup, hit or not — only the
# ones it gave XP to used to see anything.
seen = {c: c.get(f"/api/me/xp/news?after={m['latest']}&events_after={m['events_latest']}").get_json() for c, m in marks.items()}
check("every student in the class gets the event in their news",
      all([e["id"] for e in n["events"]] == [ev.get("id")] for n in seen.values()), seen)
check("…with first names, and their own share as `mine`",
      all(h["name"] == "A classmate" or " " not in h["name"] for n in seen.values() for h in n["events"][0]["hits"])
      and sum(1 for n in seen.values() if n["events"][0]["mine"] is not None) == len(ev.get("hits", [])), seen)
check("…and its award isn't said twice", not any(a["kind"] == "event" for n in seen.values() for a in n["awards"]))
# Named by first name only — users with a real surname, and an everyone event.
db = server.SessionLocal()
for who, first in (("xa", "Xena"), ("xb", "Xavi"), ("xc", "Xiu")):
    u = db.get(accounts.User, ids[who])
    u.first_name, u.last_name = first, "Quill"
db.commit()
db.close()
real_pick = xp.pick_event
xp.pick_event = lambda rng: next(e for e in xp.EVENTS if e["who"] == "all" and e["xp"] > 0)
try:
    ev2 = teacher.post(f"/api/classes/{XC}/event").get_json()["event"]
finally:
    xp.pick_event = real_pick
names = [h["name"] for h in xb.get(f"/api/me/xp/news?after=0&events_after={ev.get('id')}").get_json()["events"][0]["hits"]]
check("…by first name only — Xena, never Xena Q.", "Xena" in names and not any("Q." in n for n in names), names)
board_names = [h["name"] for h in (xb.get(f"/api/classes/{XC}/board").get_json().get("event") or {}).get("hits", [])]
check("…on the class page too", "Xena" in board_names and not any("Q." in n for n in board_names), board_names)
teacher.post(f"/api/classes/{XC}/event/{ev2['id']}/undo")
check("a page not asking for events gets none, as before",
      xa.get(f"/api/me/xp/news?after={marks[xa]['latest']}").get_json()["events"] == [])
check("only the class's teacher draws one", other_teacher.post(f"/api/classes/{XC}/event").status_code == 403)
teacher.post(f"/api/classes/{XC}/event/{ev.get('id')}/undo")
db = server.SessionLocal()
moved = db.query(accounts.XpAward).filter(accounts.XpAward.source.like("event:%d:%%" % ev.get("id", -1))).count()
db.close()
check("Undo takes its XP back, and it leaves the class's page", moved == 0 and xa.get(f"/api/classes/{XC}/board").get_json().get("event") is None)
pics = {f.stem for f in (BACKEND.parent / "frontend" / "public" / "avatars").glob("*.webp")}
check("every avatar has its picture, and every picture is an avatar", pics == set(xp.AVATAR_IDS), pics ^ set(xp.AVATAR_IDS))
log = xa.get("/api/me/xp/all").get_json()["awards"]
check("a student's every award is listed, with why and where", {"Helped debug", "Ran a game", "Token time"} <= {a["reason"] for a in log}
      and {a["app"] for a in log} == {"gameide"})

# ---------------------------------------------------------------- notes, questions, tests (notes.py)
import quiz as quizmod  # noqa: E402
import checks as checksmod  # noqa: E402

cases = json.loads((BACKEND.parent / "frontend" / "src" / "notes" / "parse-cases.json").read_text())
check("questions are read here as the editor reads them (the shared cases)", all(
    {k: quizmod.parse(c["body"])[k2] for k, k2 in (("id", "given_id"), ("kind", "kind"), ("prompt", "prompt"), ("choices", "choices"),
     ("correct", "correct"), ("answers", "answers"), ("options", "options"), ("points", "points"))} == c["expect"] for c in cases["quiz"]))
check("…and tests too", all(checksmod.parse(c["body"]) == c["expect"] for c in cases["tests"]))

NOTES = """# Coins

---

```quiz
Which says a key is held?
- [ ] keyboard_check_pressed
- [x] keyboard_check
points: 2
```

```quiz
What is a picture with frames called?
answer: SECRETSPRITE
```

```quiz
type: blank
Move right with [[xblankkey]] and down with [[yblankkey]].
```

```quiz
type: long
Describe your game.
points: 4
```

```tests
object Player exists
Player has event step (2 points)
uses keyboard_check
```
"""
put(teacher, "nq1", project("nq1", "Notes game"), 0)
N = teacher.post(f"/api/classes/{XC}/assignments", json={"title": "Coins with notes", "project": "nq1"}).get_json()["slug"]
check("notes are written in the library, not on the assignment (the old route is gone)",
      teacher.post(f"/api/assignments/{N}/notes", json={"notes": NOTES}).status_code in (404, 405))
check("…and no one else can link their tutorial to it",
      other_teacher.post("/api/library", json={"body": NOTES, "linkTo": N}).status_code == 201
      and "SECRETSPRITE" not in teacher.get(f"/api/assignments/{N}").get_json()["notes"]
      and xa.post("/api/library", json={"body": NOTES, "linkTo": N}).status_code == 403)
r = set_notes(teacher, N, NOTES)
check("notes are saved, and say what they're worth", r.status_code == 201
      and teacher.get(f"/api/assignments/{N}").get_json().get("possible") == 2 + 1 + 1 + 4 + 1 + 2 + 1, r.status_code)
check("the teacher's page has them whole", "SECRETSPRITE" in teacher.get(f"/api/assignments/{N}").get_json()["notes"])

# The leak checks: every way a student reaches an assignment's notes.
NP = xa.post(f"/api/assignments/{N}/start").get_json()["project"]
seen = xa.get(f"/api/projects/{NP}/assignment").get_json()["assignment"]["notes"]
check("a student's editor gets the notes", "Which says a key is held?" in seen and "object Player exists" in seen)
check("…without the right choice marked", "[x]" not in seen and "- [ ] keyboard_check\n" in seen)
check("…without the short answer", "SECRETSPRITE" not in seen and "answer:" not in seen)
check("…without the blanks' answers", "xblankkey" not in seen and "yblankkey" not in seen and "[[]]" in seen)
check("…with an id on each question, to answer it by", seen.count("id: ") == 4)
for path in (f"/api/classes/{XC}", f"/api/projects/{NP}", f"/api/assignments/{N}/tests/work", f"/api/quiz/{N}/mine", "/api/me/xp"):
    body = xa.get(path).get_data(as_text=True)
    check(f"no answers reach a student through {path.split('/')[2]}…{path.split('/')[-1]}", "SECRETSPRITE" not in body and "xblankkey" not in body)
qs = {q["prompt"].split("\n")[0][:20]: q for q in quizmod.keys(NOTES)}
choice_q = [q for q in quizmod.keys(NOTES) if q["kind"] == "choice"][0]
text_q = [q for q in quizmod.keys(NOTES) if q["kind"] == "text"][0]
blank_q = [q for q in quizmod.keys(NOTES) if q["kind"] == "blank"][0]
long_q = [q for q in quizmod.keys(NOTES) if q["kind"] == "long"][0]

# Answering: one try, marked at once.
before = xa.get("/api/me/xp").get_json()["xp"]
r = xa.post("/api/quiz/answer", json={"assignment": N, "question": choice_q["qid"], "response": "keyboard_check_pressed"}).get_json()
check("a wrong choice is marked wrong, without saying the right one", r.get("correct") is False and r.get("earned") == 0 and "keyboard_check\"" not in json.dumps(r), r)
r = xa.post("/api/quiz/answer", json={"assignment": N, "question": choice_q["qid"], "response": "keyboard_check"}).get_json()
check("…and there's no second try", r.get("correct") is False and r.get("already") is True, r)
r = xa.post("/api/quiz/answer", json={"assignment": N, "question": text_q["qid"], "response": "  secretsprite. "}).get_json()
check("a short answer forgives case, spacing and a full stop", r.get("correct") is True and r.get("earned") == 1, r)
check("…and pays XP for its points", xa.get("/api/me/xp").get_json()["xp"] == before + xp.XP_PER_POINT, xa.get("/api/me/xp").get_json()["xp"] - before)
r = xa.post("/api/quiz/answer", json={"assignment": N, "question": blank_q["qid"], "response": json.dumps(["xblankkey", "nope"])}).get_json()
check("blanks give part marks", r.get("earned") == 0.5 and r.get("correct") is False, r)
r = xa.post("/api/quiz/answer", json={"assignment": N, "question": long_q["qid"], "response": "<p>My game <script>alert(1)</script><b onclick='x'>rocks</b></p>"}).get_json()
check("a long response is kept, its markup cleaned", r.get("kind") == "long" and "<script" not in r.get("response", "") and "onclick" not in r.get("response", "")
      and "<b>rocks</b>" in r.get("response", ""), r)
db = server.SessionLocal()
stored = db.query(accounts.QuizAnswer).filter_by(student_id=ids["xa"], qid=long_q["qid"]).first()
db.close()
check("…cleaned as it's stored, not only as it's shown", stored is not None and "<script" not in stored.response and "onclick" not in stored.response)
xp_now = xa.get("/api/me/xp").get_json()["xp"]
check("answering every question pays its bonus", xp_now >= before + xp.XP_PER_POINT + xp.ALL_ANSWERED_XP, xp_now - before)
mine = xa.get(f"/api/quiz/{N}/mine").get_json()["answers"]
check("a student's answers come back, locked", set(mine) == {choice_q["qid"], text_q["qid"], blank_q["qid"], long_q["qid"]})
r = teacher.post("/api/quiz/answer", json={"assignment": N, "question": choice_q["qid"], "response": "keyboard_check"}).get_json()
check("the teacher trying a question is practice, kept nowhere", r.get("practice") is True and r.get("correct") is True)
res = {x["email"]: x for x in teacher.get(f"/api/assignments/{N}").get_json()["rows"]}["xa@example.com"]
check("the results show the questions' points and the total", res["quiz"] == 1.5 and res["total"] == 1.5, (res["quiz"], res["total"]))
check("…and the long response, cleaned, to mark", res["longs"] and "<script" not in res["longs"][0]["response"])
check("another teacher can't mark it", other_teacher.post("/api/quiz/grade", json={"assignment": N, "student": ids["xa"], "question": long_q["qid"], "score": 4}).status_code == 403)

# A question in a tutorial played on its own: marked from its block, kept nowhere, no sign-in needed.
BLOCK = "Which says a key is held?\n- [ ] keyboard_check_pressed\n- [x] keyboard_check"
db = server.SessionLocal()
answers_before = db.query(accounts.QuizAnswer).count()
db.close()
stranger = server.app.test_client()
r = stranger.post("/api/quiz/practice", json={"block": BLOCK, "response": "keyboard_check"}).get_json()
check("a tutorial's question is marked in practice, signed out too", r.get("correct") is True and r.get("practice") is True and r.get("earned") == 1, r)
r = stranger.post("/api/quiz/practice", json={"block": BLOCK, "response": "keyboard_check_pressed"}).get_json()
check("…wrong is wrong", r.get("correct") is False and r.get("earned") == 0, r)
r = stranger.post("/api/quiz/practice", json={"block": "Fill it in: [[answer|reply]] and [[two]]\ntype: blank", "response": json.dumps(["Reply", "nope"])}).get_json()
check("…blanks give part marks there too", r.get("earned") == 0.5, r)
db = server.SessionLocal()
check("…and nothing is kept", db.query(accounts.QuizAnswer).count() == answers_before)
db.close()
# Every built-in tutorial's question, answered right in practice, is marked
# right — as the tutorial pane sends it: the block's body, without its fence.
# One that shows code (```py inside ````quiz) was once cut off at its code by
# the fence put back round it, and every student got "That question can't be read."
def _quiz_bodies(md):
    out, lines, i = [], md.split("\n"), 0
    while i < len(lines):
        f = re.match(r"^ {0,3}(`{3,})\s*quiz\s*$", lines[i])
        if f:
            body, i = [], i + 1
            while i < len(lines) and not re.match(r"^ {0,3}`{%d,}\s*$" % len(f.group(1)), lines[i]):
                body.append(lines[i])
                i += 1
            out.append("\n".join(body))
        i += 1
    return out
_wrong = []
for _f in sorted((Path(__file__).resolve().parents[2] / "frontend/public/tutorials").glob("*.md")):
    for _body in _quiz_bodies(_f.read_text(encoding="utf-8")):
        _k = quizmod.keys("````quiz\n" + _body + "\n````")
        _k = _k[0] if _k else {"kind": "?", "correct": [], "answers": []}
        # One right choice: the card takes one answer, and any right one is
        # marked right, so "pick all" with several [x] marked one pick right.
        if _k["kind"] == "choice" and len(_k["correct"]) != 1:
            _wrong.append("%s: %s (%d right choices; a card takes one)" % (_f.stem, _body.split("\n")[0][:50], len(_k["correct"])))
            continue
        _right = {"choice": lambda k: k["correct"][0],
                  "text": lambda k: k["answers"][0],
                  "blank": lambda k: json.dumps([a[0] for a in k["answers"]]),
                  "match": lambda k: json.dumps(k["correct"])}.get(_k["kind"], lambda k: "x")(_k)
        _r = stranger.post("/api/quiz/practice", json={"block": _body, "response": _right})
        if _r.status_code != 200 or _r.get_json().get("correct") is not True:
            _wrong.append("%s: %s (%s)" % (_f.stem, _body.split("\n")[0][:50], _r.get_json().get("error") or "marked wrong"))
check("every built-in tutorial's question, answered right in practice, is marked right", not _wrong, _wrong)
check("a block that isn't a question is refused", stranger.post("/api/quiz/practice", json={"block": "", "response": "x"}).status_code == 400
      and stranger.post("/api/quiz/practice", json={"block": "just words", "response": "x"}).status_code == 400)

# Put in order, find the bug, sort into groups (quiz.py): the keys stay home, the answers are marked.
PUZZLES = """```quiz
type: order
Put the lines in order.
- def on_step(self):
-     if keyboard_check("right"):
-         self.x += ORDERKEY
points: 3
```

```quiz
type: bug
Which line is wrong?
~~~python
x = 1
print(x
y = 2
~~~
bug: 2
```

```quiz
type: sort
Sort them.
group: GRPEVENT
- Create
- Step
group: GRPFUNC
- instance_create
- keyboard_check
points: 4
```
"""
put(teacher, "nq3", project("nq3", "Puzzles game"), 0)
N3 = teacher.post(f"/api/classes/{XC}/assignments", json={"title": "Puzzles", "project": "nq3"}).get_json()["slug"]
set_notes(teacher, N3, PUZZLES)
xa.post(f"/api/assignments/{N3}/start")
order_q, bug_q, sort_q = quizmod.keys(PUZZLES)
seen3 = xa.get(f"/api/assignments/{N3}").get_data(as_text=True) + json.dumps(xa.get(f"/api/projects/{xa.post(f'/api/assignments/{N3}/start').get_json()['project']}/assignment").get_json())
check("a student's copy of order, bug and sort questions has no key", "bug: 2" not in seen3 and "GRPEVENT\\n- Create" not in seen3
      and "item: " in seen3 and "line: " in seen3, seen3[:300])
r = xa.post("/api/quiz/answer", json={"assignment": N3, "question": order_q["qid"], "response": json.dumps(order_q["choices"])}).get_json()
check("lines left as shuffled get the part of them in order", r.get("correct") is False and r.get("earned", 0) < 3, r)
r = xa.post("/api/quiz/answer", json={"assignment": N3, "question": bug_q["qid"], "response": "2"}).get_json()
check("the bug's line is right", r.get("correct") is True, r)
st = xa.post("/api/quiz/answer", json={"assignment": N3, "question": sort_q["qid"], "response": json.dumps(["GRPEVENT"] * 3 + [""])}).status_code
check("a sort with an item left out is refused, not marked", st == 400, st)
r = xa.post("/api/quiz/answer", json={"assignment": N3, "question": sort_q["qid"], "response": json.dumps(sort_q["correct"])}).get_json()
check("…and every item in its group is all of it", r.get("correct") is True and r.get("earned") == 4, r)

# Predict the output: marked like a short answer; the real output comes back only with an answer.
PREDICT = "```quiz\ntype: predict\nWhat prints?\n~~~python\nprint(1)\nprint(2)\n~~~\nanswer: 1 PREDICTKEY\npoints: 2\n```\n"
put(teacher, "nq4", project("nq4", "Predict game"), 0)
N4 = teacher.post(f"/api/classes/{XC}/assignments", json={"title": "Predict", "project": "nq4"}).get_json()["slug"]
set_notes(teacher, N4, PREDICT)
P4 = xa.post(f"/api/assignments/{N4}/start").get_json()["project"]
seen4 = json.dumps(xa.get(f"/api/projects/{P4}/assignment").get_json()) + json.dumps(xa.get(f"/api/quiz/{N4}/mine").get_json())
check("a predict question's output doesn't reach a student before they answer", "PREDICTKEY" not in seen4 and "print(2)" in seen4)
pq4 = quizmod.keys(PREDICT)[0]
r = xa.post("/api/quiz/answer", json={"assignment": N4, "question": pq4["qid"], "response": "1\npredictkey\n"}).get_json()
check("a prediction over several lines is marked kindly, and the real output comes back with it",
      r.get("correct") is True and r.get("earned") == 2 and r.get("output") == "1 PREDICTKEY", r)
check("…and with the answer when the page asks again", xa.get(f"/api/quiz/{N4}/mine").get_json()["answers"][pq4["qid"]].get("output") == "1 PREDICTKEY")
r = teacher.post("/api/quiz/grade", json={"assignment": N, "student": ids["xa"], "question": long_q["qid"], "score": 3}).get_json()
check("its teacher marks it, and it counts", r.get("total") == 4.5, r)

# Tests: the student's own check is feedback; the teacher's counts.
fake = [{"label": "object Player exists", "ok": True, "points": 99}, {"label": "Player has event step", "ok": False, "points": 2},
        {"label": "uses keyboard_check", "ok": True}, {"label": "made up (50 points)", "ok": True, "points": 50}]
before = xa.get("/api/me/xp").get_json()["xp"]
r = xa.post("/api/tests/self", json={"assignment": N, "results": fake}).get_json()
check("a student's check keeps only the notes' tests, at the notes' points", r.get("earned") == 2 and r.get("possible") == 4, r)
check("…pays a little XP for each real one passing", r.get("xp") == 2 * xp.SELF_TEST_XP, r)
check("…once each", xa.post("/api/tests/self", json={"assignment": N, "results": fake}).get_json().get("xp") == 0)
check("…and counts toward no grade", {x["email"]: x for x in teacher.get(f"/api/assignments/{N}").get_json()["rows"]}["xa@example.com"]["total"] == 4.5)
check("a student can't send the teacher's check", xa.post(f"/api/assignments/{N}/tests/verify", json={"student": ids["xa"], "results": fake}).status_code == 403)
check("Check all has nothing to check before anything is frozen", teacher.get(f"/api/assignments/{N}/tests/work").get_json()["work"] == [])
xa.post(f"/api/projects/{NP}/turn-in")
work = teacher.get(f"/api/assignments/{N}/tests/work").get_json()
check("Check all gets each turned-in version, and the tests", [w["project"] for w in work["work"]] == [NP] and len(work["tests"]) == 3, work)
r = teacher.post(f"/api/assignments/{N}/tests/verify", json={"student": ids["xa"], "results": fake}).get_json()
check("the teacher's check counts toward the grade", r.get("earned") == 2 and r.get("total") == 6.5, r)
check("…and pays XP for each test's points, once", r.get("xp") == 2 * xp.XP_PER_POINT
      and teacher.post(f"/api/assignments/{N}/tests/verify", json={"student": ids["xa"], "results": fake}).get_json().get("xp") == 0)
check("only for someone who turned something in", teacher.post(f"/api/assignments/{N}/tests/verify", json={"student": ids["xc"], "results": fake}).status_code == 404)
db = server.SessionLocal()
db.query(accounts.TestResult).filter_by(student_id=ids["xa"], kind="verified").update(
    {"checked_at": accounts.now() - __import__("datetime").timedelta(hours=1)}, synchronize_session=False)
db.commit()
db.close()
xa.post(f"/api/projects/{NP}/turn-in")
res = {x["email"]: x for x in teacher.get(f"/api/assignments/{N}").get_json()["rows"]}["xa@example.com"]
check("a check older than the last turn-in is marked stale", res["testsVerified"]["stale"] is True and res["testsSelf"]["earned"] == 2)
check("the student's class page shows the total", [i for i in xa.get(f"/api/classes/{XC}").get_json()["items"] if i.get("slug") == N][0]["score"] == 6.5)

# Full marks from the notes alone (no points set): the quest pays when everything is earned.
put(teacher, "nq2", project("nq2", "Quiz only"), 0)
N2 = teacher.post(f"/api/classes/{XC}/assignments", json={"title": "Just a question", "project": "nq2"}).get_json()["slug"]
set_notes(teacher, N2, "```quiz\nOne?\nanswer: one\n```")
teacher.post(f"/api/assignments/{N2}/xp-bonus", json={"xp": 25})
qid2 = quizmod.keys("```quiz\nOne?\nanswer: one\n```")[0]["qid"]
before = xb.get("/api/me/xp").get_json()["xp"]
xb.post(f"/api/assignments/{N2}/start")
r = xb.post("/api/quiz/answer", json={"assignment": N2, "question": qid2, "response": "one"}).get_json()
check("with no points set, earning everything in the notes is full marks, and pays the quest", r.get("xp", 0) >= 25 + xp.XP_PER_POINT, r)

# ---------------------------------------------------------------- the tutorial library (library.py)
import tutorials as _tm  # noqa: E402

# A built-in tutorial is the teacher's own row the first time they use it
# (origin builtin:<name>): asking again finds the same one.
TD_MD = _tm.builtin("top-down")
b1 = teacher.post("/api/library", json={"origin": "builtin:top-down", "title": "Top-Down Adventure", "body": TD_MD}).get_json()["slug"]
b2 = teacher.post("/api/library", json={"origin": "builtin:top-down", "title": "Top-Down Adventure", "body": TD_MD}).get_json()["slug"]
check("a built-in taken into the library is one row, however often it's asked for", b1 == b2)
mine = [i for i in teacher.get("/api/library").get_json()["items"] if i["slug"] == b1][0]
check("…marked where it came from", mine["origin"] == "builtin:top-down" and mine["title"] == "Top-Down Adventure", mine)
check("a made-up origin is refused", teacher.post("/api/library", json={"origin": "builtin:../x", "body": "x"}).status_code == 400
      and teacher.post("/api/library", json={"origin": "elsewhere:x", "body": "x"}).status_code == 400)

# An assignment made from a built-in before the library: its notes are the
# built-in word for word, so the import links it to the teacher's row for it.
put(teacher, "lb1", project("lb1", "Old built-in"), 0)
OLDB = teacher.post(f"/api/classes/{XC}/assignments", json={"title": "Old visual novel", "project": "lb1"}).get_json()["slug"]
VN_MD = _tm.builtin("visual-novel")
db = server.SessionLocal()
oa = db.query(accounts.Assignment).filter_by(slug=OLDB).one()
oa.files, oa.tutorial_id = json.dumps({"notes.md": VN_MD}), None
db.commit()
db.close()
items = teacher.get("/api/library").get_json()["items"]
vn = [i for i in items if i["origin"] == "builtin:visual-novel"]
check("notes that ARE a built-in are linked to the teacher's row for it", len(vn) == 1 and [u["title"] for u in vn[0]["uses"]] == ["Old visual novel"], vn)
check("…named as the built-in, as a copy: the built-in itself is listed beside it", vn and vn[0]["title"] == "Visual Novel (copy)")
# A row made before that, under the built-in's own title, is renamed once; one the teacher renamed is theirs.
db = server.SessionLocal()
db.add(accounts.LibraryItem(slug="oldcopy001", app="gameide", teacher_id=tid, kind="tutorial", title="Top-Down Adventure",
                            body="x", size=1, origin="builtin:top-down"))
db.add(accounts.LibraryItem(slug="oldcopy002", app="gameide", teacher_id=tid, kind="tutorial", title="My village",
                            body="x", size=1, origin="builtin:top-down"))
db.commit()
db.close()
xa.get("/api/tutorials")
_titles = {i["slug"]: i["title"] for i in teacher.get("/api/library").get_json()["items"]}
check("…a built-in's row from before is renamed a copy", _titles.get("oldcopy001") == "Top-Down Adventure (copy)", _titles.get("oldcopy001"))
check("…but not one the teacher named themselves", _titles.get("oldcopy002") == "My village")
xa.get("/api/tutorials")
check("…and only once", {i["slug"]: i["title"] for i in teacher.get("/api/library").get_json()["items"]}.get("oldcopy001") == "Top-Down Adventure (copy)")
teacher.delete("/api/library/oldcopy001")
teacher.delete("/api/library/oldcopy002")
r = teacher.get(f"/api/assignments/{OLDB}").get_json()
check("the assignment's page says which tutorial it is, from a built-in",
      r["tutorial"] and r["tutorial"]["slug"] == vn[0]["slug"] and r["tutorial"]["origin"] == "builtin:visual-novel", r.get("tutorial"))
teacher.post("/api/library/" + vn[0]["slug"], json={"body": VN_MD + "\nMine now.\n"})
check("editing it changes the teacher's assignment, never the built-in",
      teacher.get(f"/api/assignments/{OLDB}").get_json()["notes"].endswith("Mine now.\n") and _tm.builtin("visual-novel") == VN_MD)

# Tutorials written before the library (gameide_tutorials) move into it, slug and all.
db = server.SessionLocal()
tid = db.query(accounts.User).filter_by(email="teacher@example.com").one().id
OLDT = "---\ntitle: Old tutorial\nlevel: Top-Down\nstarter: empty\n---\n# One\nHi\n---\n## Two\nBye"
db.add(gamestore.Tutorial(slug="oldtutor1", owner_id=tid, title="Old tutorial", level="Top-Down", markdown=OLDT, visibility="classes"))
db.commit()
db.close()
_learn = xa.get("/api/tutorials").get_json()["tutorials"]   # the Learn page moves them (tutorials.migrate)
check("an old tutorial is in the library, with the slug its progress names; shared with classes, it is private now",
      "oldtutor1" not in [t["slug"] for t in _learn] and any(i["slug"] == "oldtutor1" and i["visibility"] == "private" for i in teacher.get("/api/library").get_json()["items"]))
check("…and opens by its old key, for its author", teacher.get("/api/tutorials/oldtutor1").get_json().get("markdown") == OLDT)
check("…moved once", sum(1 for i in teacher.get("/api/library").get_json()["items"] if i["slug"] == "oldtutor1") == 1)
r = teacher.get("/teacher/tutorials")
check("the library's page is GameIDE's own (React)", r.status_code == 302 and r.headers["Location"].endswith("/#/library"))
r = teacher.get("/teacher/tutorials/oldtutor1/edit")
html = r.get_data(as_text=True)
check("its editor is PresMaker, drawing GameIDE's checks and spotlights",
      r.status_code == 200 and "window.PM_SERVER" in html and "Checks — Next waits for these" in html and re.search(r'"testsFence":\s*"check"', html), r.status_code)
# Moved, not copied: deleted from the library, it stays deleted. The old row
# once stayed behind, and the next Learn page put the tutorial back.
check("the old row is gone once moved", server.SessionLocal().query(gamestore.Tutorial).filter_by(slug="oldtutor1").count() == 0)
check("deleting a moved tutorial works", teacher.delete("/api/library/oldtutor1").status_code == 200)
xa.get("/api/tutorials")
check("…and it stays deleted, however often the Learn page loads",
      not any(i["slug"] == "oldtutor1" for i in teacher.get("/api/library").get_json()["items"]))

# ---------------------------------------------------------------- tutorials (tutorials.py)
import tutorials as tutmod  # noqa: E402

TUT = "---\ntitle: Bounce\nlevel: Top-Down\nstarter: empty\n---\n# Start\nHello\n---\n## Make a ball\n```check\nobject Ball exists\n```\n---\n## Done\nYay"
# Written in the tutorial library (library.py): /api/tutorials only reads them now.
check("tutorials aren't written here any more", teacher.post("/api/tutorials", json={"markdown": TUT}).status_code in (404, 405))
r = xa.post("/api/library", json={"body": TUT})
check("only a teacher writes a tutorial", r.status_code == 403)
NOHEAD = teacher.post("/api/library", json={"body": "# no header"}).get_json()["slug"]
check("notes without a tutorial's header aren't a tutorial to follow",
      NOHEAD not in [t["slug"] for t in teacher.get("/api/tutorials").get_json()["tutorials"]] and teacher.get(f"/api/tutorials/{NOHEAD}").status_code == 404)
TS = teacher.post("/api/library", json={"body": TUT}).get_json()["slug"]
check("only an admin publishes one for everyone", teacher.post(f"/api/library/{TS}", json={"visibility": "site"}).status_code == 400)
check("a teacher's own tutorial isn't on the Learn page, even for them (it's in their library)",
      TS not in [t["slug"] for t in teacher.get("/api/tutorials").get_json()["tutorials"]]
      and "Make a ball" in teacher.get(f"/api/tutorials/{TS}").get_json().get("markdown", ""))
check("…nor for their students, who can't open it either", TS not in [t["slug"] for t in xa.get("/api/tutorials").get_json()["tutorials"]]
      and xa.get(f"/api/tutorials/{TS}").status_code == 404)
check("only its author changes it", other_teacher.post(f"/api/library/{TS}", json={"visibility": "private"}).status_code == 404)
check("there's no sharing with classes any more: a class gets it as an assignment",
      teacher.post(f"/api/library/{TS}", json={"visibility": "classes"}).status_code == 400)
# A teacher who is an admin publishes their own for everyone (the library
# edits a teacher's own tutorials only).
os.environ["ADMIN_EMAILS"] = "admin@example.com,teacher@example.com"
TADM = teacher.post("/api/library", json={"body": TUT.replace("Bounce", "Bounce for all")}).get_json()["slug"]
check("an admin can publish it for everyone: on the Learn page, for anyone",
      teacher.post(f"/api/library/{TADM}", json={"visibility": "site"}).status_code == 200
      and TADM in [t["slug"] for t in anon.get("/api/tutorials").get_json()["tutorials"]]
      and TADM in [t["slug"] for t in bob.get("/api/tutorials").get_json()["tutorials"]])
os.environ["ADMIN_EMAILS"] = "admin@example.com"

# The built-in tutorials ask a question about every 3 or 4 steps (the
# teacher's ask), and every one marks itself: a block that doesn't read as
# a question, or has no key, would show a card nobody can get right.
_short = []
# The sources, not the build tutmod._builtin_dir() serves, which may be older.
for _f in sorted((Path(__file__).resolve().parents[2] / "frontend/public/tutorials").glob("*.md")):
    _md = _f.read_text(encoding="utf-8")
    _blocks = len(re.findall(r"^ {0,3}`{3,}\s*quiz\s*$", _md, re.M))
    _keys = quizmod.keys(_md)
    _steps = len(tutmod.steps_of(_md))
    if _blocks < max(1, _steps // 4) or len(_keys) != _blocks or not all(k["has_key"] for k in _keys) \
            or any(k["kind"] == "long" for k in _keys):
        _short.append("%s (%d steps, %d blocks, %d keyed)" % (_f.stem, _steps, _blocks, sum(k["has_key"] for k in _keys)))
check("every built-in tutorial has its questions, each marking itself", not _short, _short)

# A built-in taken off the Learn page: the whole site's, so an admin's call.
check("only an admin hides a built-in", teacher.post("/api/tutorials/builtin/first-game/audience", json={"audience": "hidden"}).status_code == 403)
os.environ["ADMIN_EMAILS"] = "admin@example.com,teacher@example.com"
check("…a built-in that exists", teacher.post("/api/tutorials/builtin/no-such-one/audience", json={"audience": "hidden"}).status_code == 404)
check("…to Everyone or hidden, nothing else", teacher.post("/api/tutorials/builtin/first-game/audience", json={"audience": "classes"}).status_code == 400)
teacher.post("/api/tutorials/builtin/first-game/audience", json={"audience": "hidden"})
check("hidden, it's off the Learn page for everyone", anon.get("/api/tutorials").get_json()["hidden"] == ["first-game"]
      and bob.get("/api/tutorials").get_json()["hidden"] == ["first-game"])
check("…and still opens by its key, for games and assignments made from it",
      xa.post("/api/tutorials/step", json={"key": "builtin:first-game", "step": 0}).status_code == 200)
teacher.post("/api/tutorials/builtin/first-game/audience", json={"audience": "site"})
check("shown again, it's back", anon.get("/api/tutorials").get_json()["hidden"] == [])
os.environ["ADMIN_EMAILS"] = "admin@example.com"

# XP for steps: once each, only steps with checks, and a bonus at the end.
before = xa.get("/api/me/xp").get_json()["xp"]
check("a step with no check pays nothing", xa.post("/api/tutorials/step", json={"key": "builtin:first-game", "step": 0}).get_json().get("xp") == 0)
check("a step with a check pays a little", xa.post("/api/tutorials/step", json={"key": "builtin:first-game", "step": 1}).get_json().get("xp") == xp.SELF_TEST_XP)
check("…once", xa.post("/api/tutorials/step", json={"key": "builtin:first-game", "step": 1}).get_json().get("xp") == 0)
last = len(tutmod.steps_of(tutmod.builtin("first-game"))) - 1
check("finishing pays its bonus", xa.post("/api/tutorials/step", json={"key": "builtin:first-game", "step": last}).get_json().get("xp") == xp.ALL_ANSWERED_XP)
check("a step that isn't there is refused", xa.post("/api/tutorials/step", json={"key": "builtin:first-game", "step": last + 1}).status_code == 400)
check("…and a tutorial that isn't, however its name is spelled", xa.post("/api/tutorials/step", json={"key": "builtin:../tutorials/first-game", "step": 1}).status_code == 404)
teacher.post(f"/api/library/{TS}", json={"visibility": "private"})
check("a private tutorial pays no one else", bob.post("/api/tutorials/step", json={"key": "t:" + TS, "step": 1}).status_code == 404)
check("teachers earn nothing from tutorials", teacher.post("/api/tutorials/step", json={"key": "builtin:first-game", "step": 2}).get_json().get("xp") == 0)

# A tutorial assigned to a class: an assignment whose notes are the tutorial.
put(teacher, "tg1", project("tg1", "Tutorial start"), 0)
r = teacher.post(f"/api/classes/{XC}/assignments", json={"title": "Bounce", "project": "tg1", "tutorial": TS})
TA = r.get_json().get("slug")
check("assigning a tutorial makes an assignment whose notes are the tutorial", r.status_code == 201 and teacher.get(f"/api/assignments/{TA}").get_json()["notes"] == TUT)
check("…linked to it in the library", any(u["url"].endswith("/" + TA) for i in teacher.get("/api/library").get_json()["items"] if i["slug"] == TS for u in i["uses"]))
THEIRS = other_teacher.post("/api/library", json={"body": TUT}).get_json()["slug"]
check("…only from the teacher's own library", teacher.post(f"/api/classes/{XC}/assignments",
      json={"title": "Not mine", "project": "tg1", "tutorial": THEIRS}).status_code == 404)
check("…its checks are what Check all checks", [t["label"] for t in teacher.get(f"/api/assignments/{TA}").get_json()["tests"]] == ["object Ball exists"])
check("…the assignment's tutorial pays only those who have it", xc.post("/api/tutorials/step", json={"key": "a:" + TA, "step": 1}).status_code == 404)
TP = xc.post(f"/api/assignments/{TA}/start").get_json()["project"]
check("…and them", xc.post("/api/tutorials/step", json={"key": "a:" + TA, "step": 1}).get_json().get("xp") == xp.SELF_TEST_XP)
game = xc.get(f"/api/projects/{TP}").get_json()
game["data"]["tutorial"] = {"key": "a:" + TA, "step": 2, "steps": 3, "title": "Bounce"}
put(xc, TP, game["data"], game["version"])
check("My Games knows a game's tutorial and how far it's got", ({g["id"]: g for g in xc.get("/api/projects").get_json()["projects"]}[TP].get("tutorial") or {}).get("step") == 2)
check("…and so do the teacher's results", {x["email"]: x for x in teacher.get(f"/api/assignments/{TA}").get_json()["rows"]}["xc@example.com"]["tutorial"] == {"step": 2, "steps": 3})

# New assignment's "a tutorial": a built-in as it ships, only its points changed.
FG = tutmod.builtin("first-game")
before_count = len(teacher.get(f"/api/classes/{XC}").get_json()["items"])
r = teacher.post(f"/api/classes/{XC}/assignments", json={"title": "First Game", "project": "tg1", "outOf": None,
                                                          "tutorial": {"origin": "builtin:first-game", "body": FG}})
FA = r.get_json().get("slug")
check("a built-in assigned as it ships: its notes are the built-in word for word", r.status_code == 201 and teacher.get(f"/api/assignments/{FA}").get_json()["notes"] == FG)
FG20 = FG.replace("sprite player exists\n", "sprite player exists (5 points)\n", 1)
r = teacher.post(f"/api/classes/{XC}/assignments", json={"title": "First Game, graded", "project": "tg1", "outOf": 20,
                                                          "tutorial": {"origin": "builtin:first-game", "body": FG20}})
FB = r.get_json().get("slug")
got = teacher.get(f"/api/assignments/{FB}").get_json()
check("…or with new points: they're what the assignment counts", r.status_code == 201 and got["notes"] == FG20
      and next(t["points"] for t in got["tests"] if t["label"] == "sprite player exists") == 5 and got["outOf"] == 20)
rows = {i["slug"]: i for i in teacher.get("/api/library").get_json()["items"]}
check("…in a row of its own, named for its points", "(20 points)" in rows[r.get_json()["tutorial"]]["title"])
r2 = teacher.post(f"/api/classes/{XC}/assignments", json={"title": "First Game, class 2", "project": "tg1", "outOf": 20,
                                                           "tutorial": {"origin": "builtin:first-game", "body": FG20}})
check("…the same points again use the same row", r2.status_code == 201 and r2.get_json()["tutorial"] == r.get_json()["tutorial"])
count = len(teacher.get(f"/api/classes/{XC}").get_json()["items"])
r = teacher.post(f"/api/classes/{XC}/assignments", json={"title": "Changed", "project": "tg1",
                                                          "tutorial": {"origin": "builtin:first-game", "body": FG.replace("Player", "Hero", 1)}})
check("…but a tutorial changed in more than its points is refused", r.status_code == 400)
check("…and nothing is made when it is", len(teacher.get(f"/api/classes/{XC}").get_json()["items"]) == count)
check("…nor for a built-in that isn't there", teacher.post(f"/api/classes/{XC}/assignments", json={
    "title": "Nope", "project": "tg1", "tutorial": {"origin": "builtin:no-such-thing", "body": FG}}).status_code == 404)
check("…nor for another teacher's tutorial", teacher.post(f"/api/classes/{XC}/assignments", json={
    "title": "Nope", "project": "tg1", "tutorial": {"origin": "t:" + THEIRS, "body": TUT}}).status_code == 404)
r = teacher.post(f"/api/classes/{XC}/assignments", json={"title": "Mine, 4 points", "project": "tg1", "outOf": 4,
                                                          "tutorial": {"origin": "t:" + TS, "body": TUT.replace("object Ball exists", "object Ball exists (4 points)")}})
check("one of the teacher's own, with new points, is assigned from a new row and theirs is left as it was",
      r.status_code == 201 and r.get_json()["tutorial"] != TS and teacher.get(f"/api/library/{TS}").get_json()["body"] == TUT)
check("…and the class has every one that was made", len(teacher.get(f"/api/classes/{XC}").get_json()["items"]) == before_count + 4)

# The tests' database refuses what Postgres would: a row pointing at nothing.
db = server.SessionLocal()
try:
    db.add(accounts.ClassItem(class_id=987654, title="orphan"))
    db.commit()
    refused = False
except Exception:
    db.rollback()
    refused = True
db.close()
check("the tests' database enforces foreign keys, as Render's Postgres does", refused)

# Deleting a class that has had a random event (rows that point at it).
DC = teacher.post("/api/classes", json={"name": "Short-lived"}).get_json()["id"]
teacher.post(f"/api/classes/{DC}/students", json={"emails": "xa@example.com"})
teacher.post(f"/api/classes/{DC}/event")
xp_before_delete = xa.get("/api/me/xp").get_json()["xp"]
check("a class that has had a random event can be deleted", teacher.delete(f"/api/classes/{DC}").status_code == 200)
check("…and the XP its event gave stays with the students", xa.get("/api/me/xp").get_json()["xp"] == xp_before_delete)

# ---------------------------------------------------------------- the built editor's files
# The blocks editor's media come from our own origin (vite.config.ts copies
# them into dist/blockly-media); without this route the trash can and drag
# cursors 404 in production only, where the dev server isn't there to serve them.
fake_dist = Path(tempfile.mkdtemp())
(fake_dist / "blockly-media").mkdir()
(fake_dist / "blockly-media" / "sprites.svg").write_text("<svg/>")
real_dist, server.DIST = server.DIST, fake_dist
r = anon.get("/blockly-media/sprites.svg")
check("Blockly's media are served from our origin", r.status_code == 200 and r.data == b"<svg/>", r.status_code)
check("…and nothing outside that folder", anon.get("/blockly-media/../index.html").status_code == 404)
(fake_dist / "favicon.svg").write_text("<svg>mark</svg>")
(fake_dist / "tutorials").mkdir()
(fake_dist / "tutorials" / "index.json").write_text('[{"key": "first-game"}]')
real_dist, server.DIST = server.DIST, fake_dist
r = anon.get("/favicon.svg")
check("the favicon is served", r.status_code == 200 and b"mark" in r.data)
r = anon.get("/tutorials/index.json")
check("the built-in tutorials are served", r.status_code == 200 and b"first-game" in r.data)
check("…and nothing beside them", anon.get("/tutorials/../favicon.svg").status_code == 404)
(fake_dist / "library" / "kenney" / "tiny-town").mkdir(parents=True)
(fake_dist / "library" / "kenney" / "tiny-town" / "tiles.png").write_bytes(b"PNGTILES")
r = anon.get("/library/kenney/tiny-town/tiles.png")
check("the free art library's pictures are served", r.status_code == 200 and r.data == b"PNGTILES", r.status_code)
(fake_dist / "starters" / "novel").mkdir(parents=True)
(fake_dist / "starters" / "novel" / "dawn.webp").write_bytes(b"WEBPDAWN")
r = anon.get("/starters/novel/dawn.webp")
check("the Starter Projects' pictures are served", r.status_code == 200 and r.data == b"WEBPDAWN", r.status_code)
server.DIST = real_dist

# ---------------------------------------------------------------- the Python check
import pycheck
from datetime import timedelta as _td
from gamestore import CheckAnswer, CheckState

CHECK_TEACHER, CHECK_STUDENT = "teacher@example.com", "pat.check@example.com"
ct, cs = client(CHECK_TEACHER), client(CHECK_STUDENT)
check("(the Python check's teacher is a teacher)", pycheck.practising(type("U", (), {"email": CHECK_TEACHER})()))

BANK = """# This week
```quiz
What does len("hello") return?
- [ ] 4
- [x] 5
explain: It counts the characters.
```
```quiz
Which keyword repeats code?
answer: secretwhile
```
```quiz
type: predict
What will this print?
~~~python
print(1 + 1)
~~~
answer: 2222
```
```quiz
type: blank
A [[secretblank]] repeats.
```
```quiz
type: match
Match them.
- for -> secretpairone
- if -> secretpairtwo
```
```quiz
type: order
Order them.
- print(1)
- print(2)
```
```quiz
type: bug
Which line is wrong?
~~~python
print(1)
print(2
~~~
bug: 2
```
```quiz
type: sort
Sort them.
group: Number
- 5
group: Text
- "a"
```
"""
KINDS = {"choice", "text", "predict", "blank", "match", "order", "bug", "sort"}
questions, problems = pycheck.read_bank(BANK)
check("every self-marked kind reads in a bank", not problems and {q["kind"] for q in questions} == KINDS, str(problems))
check("an explain line is kept apart from the question", questions[0]["explain"] == "It counts the characters." and "explain" not in questions[0]["prompt"])
for q in questions:
    check(f"a {q['kind']} question's right answer isn't in what students are shown", not (
        [w for w in ("secretwhile", "2222", "secretblank") if w in q["shown"]] or "[x]" in q["shown"] or "explain" in q["shown"] or
        (q["kind"] == "bug" and "bug:" in q["shown"])), q["shown"])
check("a long answer is refused: nobody's there to mark it", "marking by hand" in " ".join(pycheck.read_bank("```quiz\nWhy?\ntype: long\n```")[1]))
check("a question with no answer is refused", "isn't finished" in " ".join(pycheck.read_bank("```quiz\nWhy?\n```")[1]))
check("a file with no questions is refused", pycheck.read_bank("# Just words")[1] != [])
check("one bad question refuses the whole file", pycheck.read_bank(BANK + "```quiz\nWhy?\n```")[1] != [])
check("the server won't take a predict block it would have to run", "hasn't been run" in " ".join(pycheck.read_bank("```python predict\nprint(1)\n```")[1]))
check("an html predict block is refused in words", "web page" in " ".join(pycheck.read_bank("```html predict\n<p>hi</p>\n```")[1]))
SERVER_SOURCE = (BACKEND / "pycheck.py").read_text()
check("the check's server runs nothing it's sent", not any(w in SERVER_SOURCE for w in ("subprocess", "exec(", "eval(", "os.system")))

check("a student can't upload questions", cs.post("/api/check/bank", json={"markdown": BANK, "save": True}).status_code == 403)
check("a student can't read the bank", cs.get("/api/check/bank").status_code == 403)
check("a student can't read the report", cs.get("/api/check/report").status_code == 403)
check("signed out can't read the bank", client().get("/api/check/bank").status_code == 401)

check("(a showcase game saved)", put(ct, "show1", project("show1"), 0).status_code == 200)
SHOW = {"title": "Show", "visibility": "public", "showcase": True, "allowRemix": True}
r = ct.post("/api/projects/show1/publish", json=SHOW)
show = r.get_json()["published"]["id"]
base = f"/api/play/{show}/check"
db = server.SessionLocal()
from gamestore import Published as _P
pub = db.query(_P).filter_by(slug=show).first()
check("a teacher can make a showcase game", pub.showcase == 1)
check("a showcase game can't be remixed, whatever was ticked", pub.allow_remix == 0)
db.close()
check("(a student's game saved)", put(cs, "stud1", project("stud1"), 0).status_code == 200)
cs.post("/api/projects/stud1/publish", json={"title": "Mine", "visibility": "unlisted", "showcase": True})
db = server.SessionLocal()
check("a student can't make a showcase game", db.query(_P).filter_by(title="Mine").first().showcase == 0)
db.close()

_anon = client().get(f"/api/play/{show}")
check("signed out, a showcase game doesn't ask you to sign in: guests play (the teacher's choice)", _anon.status_code != 401 and "Sign in" not in (_anon.get_json() or {}).get("error", ""), _anon.get_json())
db = server.SessionLocal()
db.query(_P).filter_by(slug=show).first().thumbnail = PNG
db.commit()
db.close()
check("…but Explore can still show its picture", client().get(f"/api/play/{show}/thumbnail").status_code == 200)
check("…and its files are theirs to load", client().get(f"/api/play/{show}/assets/x").status_code == 404)
check("a student can't remix it", cs.post(f"/api/play/{show}/remix").status_code == 403)
r = cs.get(f"/api/play/{show}")
check("with no questions uploaded, a student can't play it", r.status_code == 423 and "questions" in r.get_json()["error"], r.data[:100])
check("the teacher can, to try it", ct.get(f"/api/play/{show}").status_code == 200)

r = ct.post("/api/check/bank", json={"markdown": BANK, "name": "Week 1"})
check("reading a bank without saving changes nothing", r.get_json()["count"] == 8 and ct.get("/api/check/bank").get_json()["bank"] is None)
r = ct.post("/api/check/bank", json={"markdown": BANK + "```quiz\nWhy?\n```", "save": True})
check("a bank with a problem isn't saved", r.get_json()["problems"] and ct.get("/api/check/bank").get_json()["bank"] is None)
r = ct.post("/api/check/bank", json={"markdown": BANK, "name": "Week 1", "save": True})
check("a good bank is saved", r.get_json()["bank"]["count"] == 8 and r.get_json()["bank"]["name"] == "Week 1")
check("the teacher sees the answers", "secretwhile" in json.dumps(ct.get("/api/check/bank").get_json()))

info = cs.get(f"/api/play/{show}")
check("now a student can play it", info.status_code == 200 and info.get_json()["info"]["showcase"] is True)
check("…and it offers no remix", info.get_json()["info"]["allowRemix"] is False)
st = cs.post(f"{base}/start", json={}).get_json()
check("the first question is due after five minutes of play", 290 <= st["dueIn"] <= 300 and st["every"] == 300 and st["practice"] is False)
check("too soon, there's no question to be had", cs.post(f"{base}/next", json={}).status_code == 409)
check("…and nothing to answer, so no XP to farm", cs.post(f"{base}/answer", json={"response": "5"}).status_code == 409)
def set_state(**kw):
    db = server.SessionLocal()
    u = db.query(server.accounts.User).filter_by(email=CHECK_STUDENT).first()
    s = db.query(CheckState).get(u.id)
    for k, v in kw.items():
        setattr(s, k, v)
    db.commit()
    db.close()

set_state(play_left=100)
check("reloading doesn't start the clock again", cs.post(f"{base}/start", json={}).get_json()["dueIn"] <= 100)
put(ct, "show2", project("show2"), 0)
show2 = ct.post("/api/projects/show2/publish", json=SHOW).get_json()["published"]["id"]
check("going to another showcase game doesn't either: the clock is the student's", cs.post(f"/api/play/{show2}/check/start", json={}).get_json()["dueIn"] <= 100)

# Only playing counts (the teacher's choice, 2026-11-08): the page reports playing
# time, and nothing else moves the clock.
set_state(play_left=60, ticked_at=None)
check("sitting on a menu brings no question: time alone doesn't move the clock", cs.post(f"{base}/start", json={}).get_json()["dueIn"] == 60)
check("…playing does", cs.post(f"{base}/tick", json={"seconds": 20}).get_json()["dueIn"] == 40)
check("…but never more than has really passed", cs.post(f"{base}/tick", json={"seconds": 25}).get_json()["dueIn"] >= 38)
set_state(ticked_at=pycheck.now() - _td(seconds=100))
check("…nor more than half a minute at once", cs.post(f"{base}/tick", json={"seconds": 1000}).get_json()["dueIn"] >= 40 - pycheck.TICK_MOST - 1)
check("…and it's a number", cs.post(f"{base}/tick", json={"seconds": "lots"}).status_code == 400)
set_state(play_left=2, ticked_at=pycheck.now() - _td(seconds=10))
check("played out, it's due", cs.post(f"{base}/tick", json={"seconds": 5}).get_json()["dueIn"] == 0)
set_state(play_left=100, ticked_at=None)

def due():
    set_state(play_left=0)

def right_response(block):
    """What a person who knows the answer would send, from the bank's own key."""
    q = next(x for x in questions if x["shown"] == block)
    k = q["kind"]
    if k == "choice":
        return q["correct"][0]
    if k in ("text", "predict"):
        return q["answers"][0]
    if k == "blank":
        return json.dumps([a[0] for a in q["answers"]])
    if k in ("match", "sort"):
        return json.dumps(q["correct"])
    if k == "order":
        return json.dumps(q["correct"])
    return q["correct"][0]

def wrong_response(block):
    q = next(x for x in questions if x["shown"] == block)
    k = q["kind"]
    if k == "choice":
        return next(c for c in q["choices"] if c not in q["correct"])
    if k in ("text", "predict"):
        return "nope"
    if k == "blank":
        return json.dumps(["nope"])
    if k == "match":
        return json.dumps(list(reversed(q["correct"])))
    if k == "sort":
        return json.dumps([q["answers"][-1] if c == q["answers"][0] else q["answers"][0] for c in q["correct"]])
    if k == "order":
        return json.dumps(list(reversed(q["correct"])))
    return "1"

# Partly right isn't right: the game only goes on for a whole answer. Asked before the
# questions drawn at random below, which a partly-right-counts bug would derail.
match = next(x for x in questions if x["kind"] == "match")
set_state(pending=match["qid"])
half = json.dumps([match["correct"][0], "nope"])
r = cs.post(f"{base}/answer", json={"response": half}).get_json()
check("partly right isn't right here", r["correct"] is False, str(r))
set_state(strikes=0, pending="")

due()
n1 = cs.post(f"{base}/next", json={})
check("the page is told how long a question may wait for a fair moment", cs.post(f"{base}/start", json={}).get_json().get("fairWait") == pycheck.FAIR_WAIT and pycheck.FAIR_WAIT >= 60)
check("when it's due, a question comes", n1.status_code == 200 and "block" in n1.get_json())
leak = json.dumps(n1.get_json())
# The question is picked at random. A matching question shows its options (that's the
# question); its answer is which goes with which, so that is what mustn't be here.
check("no answer in it", not any(w in leak for w in ("secretwhile", "2222", "secretblank", "[x]", "-> secretpair")), leak)
check("asked again, it's the same one: reloading doesn't change the question", cs.post(f"{base}/next", json={}).get_json()["block"] == n1.get_json()["block"])
check("reloading finds a question waiting", cs.post(f"{base}/start", json={}).get_json()["dueIn"] == 0)
check("…and the student isn't told it's practice", cs.post(f"{base}/start", json={}).get_json()["practice"] is False)

block = n1.get_json()["block"]
r = cs.post(f"{base}/answer", json={"response": wrong_response(block)}).get_json()
check("a wrong answer says so, with the answer", r["correct"] is False and r.get("rightAnswer") and r.get("strikes") == 1 and r.get("strikesOut") == 3, str(r))
n2 = cs.post(f"{base}/next", json={})
check("then a different question", n2.status_code == 200 and n2.get_json()["block"] != block)

block2 = n2.get_json()["block"]
r = cs.post(f"{base}/answer", json={"response": right_response(block2)}).get_json()
check("a right answer is right", r["correct"] is True and "rightAnswer" not in r, str(r))
check("…pays XP", r.get("xp", 0) > 0, str(r))
later = cs.post(f"{base}/start", json={}).get_json()
check("…and the next one is five minutes away", 290 <= later["dueIn"] <= 300)
check("…and the strikes are wiped", later["strikes"] == 0)
check("right again so soon: no question to be had", cs.post(f"{base}/next", json={}).status_code == 409)

# The same question, right again: the XP is once only.
qid2 = next(x for x in questions if x["shown"] == block2)["qid"]
set_state(pending=qid2)
r = cs.post(f"{base}/answer", json={"response": right_response(block2)}).get_json()
check("a question pays XP only once", r["correct"] is True and not r.get("xp"), str(r))

# Three wrong in a row, every kind marked as the notes mark it.
due()
for i in range(3):
    b = cs.post(f"{base}/next", json={}).get_json()["block"]
    r = cs.post(f"{base}/answer", json={"response": wrong_response(b)}).get_json()
    check(f"wrong answer {i + 1} counts", r["correct"] is False and r.get("strikes") == i + 1 and ("locked" in r) == (i == 2), str(r))
    if "locked" in r:
        break
check("the third puts them out", r.get("locked") == 120, str(r))
r = cs.get(f"/api/play/{show}")
check("reloading doesn't let them back in", r.status_code == 423 and "seconds" in r.get_json()["error"])
check("no question while they're out", cs.post(f"{base}/next", json={}).status_code == 423)
check("…and the page is told how long", cs.post(f"{base}/start", json={}).get_json()["locked"] > 100)
set_state(locked_until=pycheck.now() - _td(seconds=5))
check("when the time's up, they can play", cs.get(f"/api/play/{show}").status_code == 200)
check("…with a clean slate", cs.post(f"{base}/start", json={}).get_json()["strikes"] == 0)


# A nonsense answer is refused, not counted.
set_state(pending=match["qid"])
r = cs.post(f"{base}/answer", json={"response": "not a list"})
check("an answer that can't be marked is refused", r.status_code == 400)
set_state(pending="", strikes=0)

report = ct.get("/api/check/report").get_json()["students"]
check("the report counts the student's answers", len(report) == 1 and report[0]["answered"] >= 5 and report[0]["right"] >= 2, str(report))
check("…by name, never an email", "@" not in json.dumps(report))

# The teacher tries it: the same questions, and nothing counts.
tinfo = ct.post(f"{base}/start", json={}).get_json()
check("the teacher's is practice", tinfo["practice"] is True)
db = server.SessionLocal()
tu = db.query(server.accounts.User).filter_by(email=CHECK_TEACHER).first()
ts = db.query(CheckState).get(tu.id)
ts.play_left = 0
db.commit()
db.close()
before = ct.get("/api/check/report").get_json()["students"][0]["answered"]
teacher_out = False
for _ in range(4):
    n = ct.post(f"{base}/next", json={})
    if n.status_code != 200:     # kept waiting, as someone put out would be
        teacher_out = True
        break
    r = ct.post(f"{base}/answer", json={"response": wrong_response(n.get_json()["block"])}).get_json()
    teacher_out = teacher_out or "locked" in r
check("a teacher is never put out", not teacher_out and ct.get(f"/api/play/{show}").status_code == 200, str(r))
check("nor counted in the report", len(ct.get("/api/check/report").get_json()["students"]) == 1 and ct.get("/api/check/report").get_json()["students"][0]["answered"] == before)

# A new week replaces the old at once; a student's waiting question from last week doesn't break it.
set_state(pending=questions[0]["qid"], play_left=0)
ct.post("/api/check/bank", json={"markdown": "```quiz\nNew week?\n- [x] yes\n- [ ] no\n```\n```quiz\nStill new?\nanswer: yes\n```", "name": "Week 2", "save": True})
check("the new week's questions are the bank", ct.get("/api/check/bank").get_json()["bank"]["name"] == "Week 2")
r = cs.post(f"{base}/next", json={}).get_json()
check("a student gets the new week's questions at once", "ew" in r["block"] or "new" in r["block"], str(r))
check("last week's answers stay on record", cs.post(f"{base}/answer", json={"response": "yes"}).status_code == 200)

# Editing: the page gets back what the teacher wrote, not what it became.
WROTE = "```python predict\nprint(1)\n```"
ct.post("/api/check/bank", json={"markdown": "```quiz\ntype: predict\nWhat?\n~~~python\nprint(1)\n~~~\nanswer: 1\n```", "source": WROTE, "name": "Edited", "save": True})
got = ct.get("/api/check/bank").get_json()["bank"]
check("the bank opens as the teacher wrote it", got["source"] == WROTE and got["count"] == 1, str(got)[:200])
check("what the teacher wrote isn't sent to students", "print(1)" in json.dumps(got) and "source" not in json.dumps(cs.post(f"{base}/start", json={}).get_json()))
ct.post("/api/check/bank", json={"markdown": BANK, "name": "Week 3", "save": True})

# Question sets: a set for each class, and a dropdown to choose which one students get.
week = ct.get("/api/check/bank").get_json()
check("saving without naming a set goes into the set in use", len(week["sets"]) == 1 and week["bank"]["name"] == "Week 3" and week["active"] == week["sets"][0]["set"])
P2 = "```quiz\nPeriod two only?\n- [x] yes\n- [ ] no\n```"
r = ct.post("/api/check/bank", json={"markdown": P2, "name": "Period 2", "save": True, "newSet": True}).get_json()
P2KEY = r["bank"]["set"]
check("a new set is made, and isn't the one students get yet", len(r["sets"]) == 2 and r["active"] == week["active"] and r["bank"]["name"] == "Period 2")
set_state(pending="", play_left=0, recent="[]")
_q = cs.post(f"{base}/next", json={}).get_json()
check("…so students still get the set in use", _q.get("block") and "Period two" not in _q["block"], _q)
r = ct.post("/api/check/sets", json={"set": P2KEY, "use": True}).get_json()
check("one choice makes it the set students get", r["active"] == P2KEY)
set_state(pending="", play_left=0, recent="[]")
check("…from their next question", "Period two" in cs.post(f"{base}/next", json={}).get_json().get("block", ""))
cs.post(f"{base}/answer", json={"response": "yes"})
ct.post("/api/check/bank", json={"markdown": P2 + "\n```quiz\nAnd another?\nanswer: yes\n```", "name": "Period 2", "save": True})
r = ct.get("/api/check/bank").get_json()
check("saving the set in use again changes it, and makes no new set", len(r["sets"]) == 2 and r["bank"]["count"] == 2 and r["bank"]["set"] == P2KEY)
check("each set's answers are its own", len(ct.get(f"/api/check/report?set={P2KEY}").get_json()["students"]) == 1
      and ct.get(f"/api/check/report?set={P2KEY}").get_json()["students"][0]["answered"] == 1)
check("any set can be opened to see and edit", ct.get(f"/api/check/bank?set={week['active']}").get_json()["bank"]["name"] == "Week 3")
r = ct.post("/api/check/sets", json={"set": P2KEY, "name": "Period 2: strings"}).get_json()
check("a set can be renamed", "Period 2: strings" in [x["name"] for x in r["sets"]])
check("the set in use can't be removed", ct.post("/api/check/sets", json={"set": P2KEY, "remove": True}).status_code == 409)
_other_t = client("teacher2@example.com")
_r1 = _other_t.post("/api/check/sets", json={"set": P2KEY, "use": True})
_r2 = _other_t.post("/api/check/bank", json={"markdown": P2, "set": P2KEY, "save": True})
check("another teacher can't use, edit or save into it", (_r1.status_code, _r2.status_code) == (404, 404), (_r1.status_code, _r1.data[:100], _r2.status_code))
check("nor can a student", cs.post("/api/check/sets", json={"set": P2KEY, "use": True}).status_code == 403)
ct.post("/api/check/sets", json={"set": week["active"], "use": True})
r = ct.post("/api/check/sets", json={"set": P2KEY, "remove": True}).get_json()
check("one not in use can be removed", [x["set"] for x in r["sets"]] == [week["active"]] and r["active"] == week["active"])
check("…and is gone", ct.get(f"/api/check/bank?set={P2KEY}").get_json()["bank"] is None)

# Timing and penalty: each teacher's own, and their students follow them.
check("a student can't change the timing", cs.post("/api/check/settings", json={"everyMinutes": 60}).status_code == 403)
defaults = ct.get("/api/check/bank").get_json()["settings"]
check("the defaults are five minutes, three wrong, two minutes out, questions on", defaults == {"everyMinutes": 5, "strikesOut": 3, "lockMinutes": 2, "questionsOff": False}, str(defaults))
for bad, why in (({"everyMinutes": 0}, "Minutes of play between"), ({"everyMinutes": 61}, "Minutes of play between"), ({"strikesOut": 0}, "Wrong answers"), ({"strikesOut": 11}, "Wrong answers"),
                 ({"lockMinutes": 0}, "Minutes out"), ({"lockMinutes": "soon"}, "Minutes out"), ({"strikesOut": True}, "Wrong answers")):
    r = ct.post("/api/check/settings", json=bad)
    check(f"refused, in words: {bad}", r.status_code == 400 and why in r.get_json()["error"], r.data[:100])
check("nothing refused was changed", ct.get("/api/check/bank").get_json()["settings"] == defaults)
r = ct.post("/api/check/settings", json={"strikesOut": 2})
check("changing one leaves the others", r.get_json()["settings"] == {"everyMinutes": 5, "strikesOut": 2, "lockMinutes": 2, "questionsOff": False}, str(r.get_json()))
ct.post("/api/check/settings", json={"everyMinutes": 10, "lockMinutes": 7})
set_state(pending="", strikes=0, locked_until=None, play_left=None)
check("students' next question is that far off", 595 <= cs.post(f"{base}/start", json={}).get_json()["dueIn"] <= 600)
check("…and the page is told", cs.post(f"{base}/start", json={}).get_json()["every"] == 600)
due()
b = cs.post(f"{base}/next", json={}).get_json()["block"]
r = cs.post(f"{base}/answer", json={"response": right_response(b)}).get_json()
check("a right answer waits as long as the teacher set", 595 <= cs.post(f"{base}/start", json={}).get_json()["dueIn"] <= 600, str(r))
due()
b = cs.post(f"{base}/next", json={}).get_json()["block"]
r = cs.post(f"{base}/answer", json={"response": wrong_response(b)}).get_json()
check("the student is told how many", r["strikesOut"] == 2 and "locked" not in r, str(r))
b = cs.post(f"{base}/next", json={}).get_json()["block"]
r = cs.post(f"{base}/answer", json={"response": wrong_response(b)}).get_json()
check("they're out after as many as the teacher set, for as long", r.get("locked") == 420, str(r))
check("…and it says so on the way back in", "seconds" in cs.get(f"/api/play/{show}").get_json()["error"] and cs.post(f"{base}/start", json={}).get_json()["locked"] > 400)
check("another teacher's settings are theirs", client("admin@example.com").get("/api/check/bank").get_json()["settings"] == defaults)
ct.post("/api/check/settings", json={"everyMinutes": 5, "strikesOut": 3, "lockMinutes": 2})
set_state(pending="", strikes=0, locked_until=None)

# Another teacher's class gets that teacher's questions.
ct2 = client("admin@example.com")
check("(a second teacher is a teacher)", ct2.get("/api/check/bank").status_code == 200)
ct2.post("/api/check/bank", json={"markdown": "```quiz\nFrom the other teacher?\nanswer: yes\n```", "name": "Other", "save": True})
db = server.SessionLocal()
stud = db.query(server.accounts.User).filter_by(email=CHECK_STUDENT).first()
tch = db.query(server.accounts.User).filter_by(email=CHECK_TEACHER).first()
course = server.accounts.Course(name="Check class", teacher_id=tch.id, app="gameide")
db.add(course)
db.flush()
db.add(server.accounts.Enrollment(class_id=course.id, email=CHECK_STUDENT))
db.commit()
check("a student gets their own teacher's bank, not the newest", pycheck.bank_for(db, stud).name == "Week 3")
db.close()

# The switch (the teacher's ask, 2026-12-04): questions off for their students, and for
# anyone playing the games they published.
r = ct.post("/api/check/settings", json={"questionsOff": "yes"})
check("questions off is yes or no, in words", r.status_code == 400 and "yes or no" in r.get_json()["error"], r.data[:100])
check("a student can't turn questions off", cs.post("/api/check/settings", json={"questionsOff": True}).status_code == 403)
r = ct.post("/api/check/settings", json={"questionsOff": True})
check("a teacher turns questions off, the rest left as it was", r.get_json()["settings"] == {**defaults, "questionsOff": True}, str(r.get_json()))
set_state(pending="", strikes=0, locked_until=pycheck.now() + _td(minutes=5), play_left=0)
_off = cs.post(f"{base}/start", json={}).get_json()
check("off: their student's game says so, and nothing is due or kept out", _off.get("off") is True and _off["locked"] == 0, _off)
check("…no question is handed out, even one that was due", cs.post(f"{base}/next", json={}).status_code == 409)
check("…and a student who was out may play", cs.get(f"/api/play/{show}").status_code == 200)
check("off: a guest playing the teacher's game gets none", client().post(f"{base}/start", json={}).get_json().get("off") is True)
check("off: anyone else playing the teacher's game gets none", alice.post(f"{base}/start", json={}).get_json().get("off") is True)
db = server.SessionLocal()
stud = db.query(server.accounts.User).filter_by(email=CHECK_STUDENT).first()
check("off: their student gets none in anyone's game", pycheck.questions_off(db, stud, None) is True)
check("…another teacher's settings don't turn it off", pycheck.settings_for(db, db.query(server.accounts.User).filter_by(email="admin@example.com").first().id)["off"] is False)
db.close()
ct.post("/api/check/settings", json={"questionsOff": False})
set_state(pending="", strikes=0, locked_until=None, play_left=None)
_on = cs.post(f"{base}/start", json={}).get_json()
check("back on: questions come again, as the teacher timed them", "off" not in _on and _on["dueIn"] > 0, _on)

check("a game that isn't there has no check", cs.post("/api/play/nosuch/check/start", json={}).status_code == 404)
ordinary = alice.post("/api/projects/pub1/publish", json={"title": "Coin Run", "visibility": "unlisted"}).get_json()["published"]["id"]
check("…and refuses to ask", alice.post(f"/api/play/{ordinary}/check/start", json={}).status_code == 400)
check("an ordinary game stays open to everyone", client().get(f"/api/play/{ordinary}").status_code == 200)

# A database from before showcase existed gets the column.
from sqlalchemy import create_engine, text as _text
old_db = Path(tempfile.mkdtemp()) / "old.db"
old = create_engine(f"sqlite:///{old_db}")
with old.begin() as conn:
    conn.execute(_text("CREATE TABLE gameide_published (id INTEGER PRIMARY KEY, slug VARCHAR(16))"))
server.gamestore.create_all(old)
from sqlalchemy import inspect as _inspect
check("an old database gains the showcase column", "showcase" in {c["name"] for c in _inspect(old).get_columns("gameide_published")})
old_db2 = Path(tempfile.mkdtemp()) / "old2.db"
old2 = create_engine(f"sqlite:///{old_db2}")
with old2.begin() as conn:
    conn.execute(_text("CREATE TABLE gameide_check_state (user_id INTEGER PRIMARY KEY, due_at TIMESTAMP, pending VARCHAR(12), strikes INTEGER, locked_until TIMESTAMP, recent TEXT)"))
server.gamestore.create_all(old2)
check("an old database gains the playing-time clock", {"play_left", "ticked_at"} <= {c["name"] for c in _inspect(old2).get_columns("gameide_check_state")})
old_db3 = Path(tempfile.mkdtemp()) / "old3.db"
old3 = create_engine(f"sqlite:///{old_db3}")
with old3.begin() as conn:
    conn.execute(_text("CREATE TABLE gameide_net_messages (id INTEGER PRIMARY KEY, room_id INTEGER, sender INTEGER, data TEXT, sent_at FLOAT)"))
server.gamestore.create_all(old3)
check("an old database gains private messages", "to_number" in {c["name"] for c in _inspect(old3).get_columns("gameide_net_messages")})
old_db4 = Path(tempfile.mkdtemp()) / "old4.db"
old4 = create_engine(f"sqlite:///{old_db4}")
with old4.begin() as conn:
    conn.execute(_text("CREATE TABLE gameide_net_rooms (id INTEGER PRIMARY KEY, published_id INTEGER, class_id INTEGER, code VARCHAR(8), created_by INTEGER, active_at FLOAT)"))
server.gamestore.create_all(old4)
check("an old database gains rooms waiting for a match", "matching" in {c["name"] for c in _inspect(old4).get_columns("gameide_net_rooms")})
old_db5 = Path(tempfile.mkdtemp()) / "old5.db"
old5 = create_engine(f"sqlite:///{old_db5}")
with old5.begin() as conn:
    conn.execute(_text("CREATE TABLE gameide_check_settings (teacher_id INTEGER PRIMARY KEY, every_seconds INTEGER, strikes_out INTEGER, lock_seconds INTEGER, active_set VARCHAR(16))"))
server.gamestore.create_all(old5)
check("an old database gains the questions-off switch", "questions_off" in {c["name"] for c in _inspect(old5).get_columns("gameide_check_settings")})

# Guests (not signed in) get the questions too, kept in their session.
_g1 = client()
_gs = _g1.post(f"{base}/start", json={}).get_json()
check("a guest gets the Python check, as a guest", _gs.get("guest") is True and _gs["dueIn"] > 0 and _gs["locked"] == 0, _gs)
check("a guest's question isn't early either", _g1.post(f"{base}/next", json={}).status_code == 409)
def _guest_due(c):
    with c.session_transaction() as sess:
        g = dict(sess.get(pycheck.GuestState.KEY) or {})
        g["play_left"] = 0
        sess[pycheck.GuestState.KEY] = g
_guest_due(_g1)
_gq = _g1.post(f"{base}/next", json={}).get_json()
check("when it's due, a guest's question comes, with no answer in it", "block" in _gq and "-> secretpair" not in json.dumps(_gq) and "[x]" not in json.dumps(_gq), _gq)
check("…from the bank of the teacher who published the game", _gq["block"] in [q["shown"] for q in questions])
check("…and asked again, it's the same one", _g1.post(f"{base}/next", json={}).get_json()["block"] == _gq["block"])
_db = server.SessionLocal()
_answers_before = _db.query(server.gamestore.CheckAnswer).count()
_db.close()
_cfg = pycheck.settings_for(server.SessionLocal(), server.SessionLocal().query(server.accounts.User).filter_by(email=CHECK_TEACHER).first().id)
for _k in range(_cfg["strikes"]):
    _guest_due(_g1)
    _blk = _g1.post(f"{base}/next", json={}).get_json()["block"]
    _ga = _g1.post(f"{base}/answer", json={"response": wrong_response(_blk)}).get_json()
check("a guest answering wrong is out, like anyone", _ga.get("locked") == _cfg["lock"], _ga)
check("…and reloading doesn't get round it", _g1.get(f"/api/play/{show}").status_code == 423)
check("…another guest isn't out", client().get(f"/api/play/{show}").status_code == 200)
_db = server.SessionLocal()
check("a guest's answers aren't on the teacher's report", _db.query(server.gamestore.CheckAnswer).count() == _answers_before)
_db.close()
_g2 = client()
_g2.post(f"{base}/start", json={})
_guest_due(_g2)
_blk = _g2.post(f"{base}/next", json={}).get_json()["block"]
_ga = _g2.post(f"{base}/answer", json={"response": right_response(_blk)}).get_json()
check("a guest's right answer is right, and pays no XP: there's no one to pay", _ga.get("correct") is True and "xp" not in _ga, _ga)
check("…and their next question is a whole wait away", _g2.post(f"{base}/start", json={}).get_json()["dueIn"] >= _cfg["every"] - 3)
check("…and with questions uploaded, a guest plays", client().get(f"/api/play/{show}").status_code == 200)

# High scores: first names, students only, and only your own school.
M = "mohawk.k12.pa.us"
_amy, _ben, _pat = client(f"amy@{M}"), client(f"ben@{M}"), client(f"pat@{M}")
_far = client("carl@other.example")
_look = client(f"dee@x{M}")
_mail1, _mail2 = client("gail@gmail.com"), client("gus@gmail.com")
_sdb = server.SessionLocal()
for _email, _first, _last in ((f"amy@{M}", "Amy", "Zebrowski"), (f"ben@{M}", "Ben", "Yoder")):
    _u = _sdb.query(accounts.User).filter_by(email=_email).first()
    _u.first_name, _u.last_name, _u.name = _first, _last, f"{_first} {_last}"
_sdb.commit()
put(_amy, "hs1", project("hs1", "Scores"), 0)
HS = _amy.post("/api/projects/hs1/publish", json={"title": "Scores", "visibility": "unlisted"}).get_json()["published"]["id"]
def _score(c, n, slug=None):
    return c.post(f"/api/play/{slug or HS}/score", json={"score": n})
def _board(c, slug=None):
    return c.get(f"/api/play/{slug or HS}/scores").get_json()
_names = lambda c: [(r["name"], r["score"]) for r in _board(c)["scores"]]
check("high scores: signing in comes first", _score(client(), 10).status_code == 401)
check("high scores: signed out shows no names", _board(client()) == {"signedIn": False, "school": False, "scores": [], "mine": None, "lowest": False, "unit": "",
                                                               "board": "", "boards": [{"name": "", "label": "High scores"}]}, _board(client()))
check("high scores: a score is a number above zero", all(_score(_amy, v).status_code == 400 for v in ("100", True, None, 0, -5, 10 ** 13, [1])))
check("high scores: a first score counts (and pays no XP: not a showcase game)", _score(_amy, 100).get_json() == {"kept": True, "xp": 0})
_score(_ben, 300)
_score(_far, 900)
_score(_look, 800)
_score(_mail1, 700)
check("high scores: only your own school, best first", _names(_pat) == [("Ben", 300), ("Amy", 100)], _names(_pat))
check("high scores: a look-alike domain isn't your school", ("Dee", 800) not in _names(_pat) and _names(_look) == [("Dee", 800)], _names(_look))
check("high scores: another school sees only its own", _names(_far) == [("Carl", 900)], _names(_far))
_text_board = _ben.get(f"/api/play/{HS}/scores").get_data(as_text=True)
check("high scores: a first name only, never a last name", "Yoder" not in _text_board and "Zebrowski" not in _text_board, _text_board)
check("high scores: no email goes out", "@" not in _text_board and M not in _text_board, _text_board)
check("high scores: a personal address has no school", _board(_mail2)["school"] is False and _board(_mail2)["scores"] == [] and _board(_mail1)["mine"] is None)
check("high scores: only your best stays", _score(_amy, 50).get_json() == {"kept": False} and dict(_names(_pat))["Amy"] == 100)
_score(_amy, 500)
check("high scores: a better one takes its place", _names(_pat)[0] == ("Amy", 500), _names(_pat))
check("high scores: you can find yourself", _board(_ben)["mine"] == {"score": 300, "rank": 2} and [r["me"] for r in _board(_ben)["scores"]] == [False, True])
# The teacher's own wish: teachers and admins are on their school's board too.
_miss = client(f"miss@{M}")
_te = os.environ["TEACHER_EMAILS"]
os.environ["TEACHER_EMAILS"] = _te + f",miss@{M}"
check("high scores: a teacher's score is kept", _score(_miss, 9999).get_json()["kept"] is True)
check("high scores: a teacher shows on their school's board", (_board(_miss)["mine"] or {}).get("score") == 9999 and 9999 in [s for _, s in _names(_pat)], _names(_pat))
check("high scores: a teacher with only one name shows it", ("Miss", 9999) in _names(_pat), _names(_pat))
_mu = _sdb.query(accounts.User).filter_by(email=f"miss@{M}").first()
_mu.name, _mu.first_name, _mu.last_name = "Mia Stone", "Mia", ""
_sdb.commit()
check("high scores: a teacher's last name from their full name", ("Stone", 9999) in _names(_pat), _names(_pat))
_mu.last_name = "Rivers"
_sdb.commit()
_tb = _pat.get(f"/api/play/{HS}/scores").get_data(as_text=True)
check("high scores: a teacher's last name only, no first name", ("Rivers", 9999) in _names(_pat) and "Mia" not in _tb and "Stone" not in _tb, _tb)
check("high scores: students keep first names beside a teacher", ("Amy", 500) in _names(_pat), _names(_pat))
os.environ["TEACHER_EMAILS"] = _te
_ae = os.environ.get("ADMIN_EMAILS", "")
os.environ["ADMIN_EMAILS"] = _ae + f",miss@{M}"
check("high scores: an admin's last name too", ("Rivers", 9999) in _names(_pat), _names(_pat))
os.environ["ADMIN_EMAILS"] = _ae
check("high scores: …and a student's first name, the same person once not staff", ("Mia", 9999) in _names(_pat), _names(_pat))
os.environ["TEACHER_EMAILS"] = _te
_sdb.query(server.gamestore.HighScore).filter_by(score=9999).delete()
_sdb.commit()
for _k in range(25):
    _score(client(f"kid{_k}@{M}"), 1000 + _k)
_all = _board(_pat)["scores"]
check("high scores: the top twenty", len(_all) == 20 and _all[0]["score"] == 1024, len(_all))
check("high scores: past twenty you still know your place", _board(_ben)["mine"]["rank"] == 27 and all(not r["me"] for r in _board(_ben)["scores"]), _board(_ben)["mine"])
_kc = accounts.Course(teacher_id=_sdb.query(accounts.User).filter_by(email="teacher@example.com").first().id, name="Scores class", app="gameide")
_sdb.add(_kc)
_sdb.flush()
_sdb.add(accounts.Enrollment(class_id=_kc.id, email=f"amy@{M}", name="amy"))
_sdb.commit()
put(_amy, "hs2", project("hs2", "Class only"), 0)
_cg = _amy.post("/api/projects/hs2/publish", json={"title": "Class only", "visibility": "class", "classId": _kc.id}).get_json()["published"]["id"]
check("high scores: a class game's board is only for its class", _pat.get(f"/api/play/{_cg}/scores").status_code == 403 and _score(_pat, 5, _cg).status_code == 403)
# XP for high scores (the kids' ask, 2026-11-20): showcase games only, students only; a place
# on the school's board once per game (1st 40, top 3 20, top 10 10), a new best 3, 15 a day.
put(ct, "hsx", project("hsx", "Showcase scores"), 0)
HSX = ct.post("/api/projects/hsx/publish", json={"title": "Showcase scores", "visibility": "public", "showcase": True}).get_json()["published"]["id"]
_xa, _xb, _xg = client(f"xpa@{M}"), client(f"xpb@{M}"), client("xpg@gmail.com")
check("score XP: a first score in a showcase game: a best, and 1st, top 3 and top 10 at school", _score(_xa, 100, HSX).get_json() == {"kept": True, "xp": 3 + 40 + 20 + 10}, _score(_xa, 1, HSX).get_json())
check("score XP: a better one: only the best (each place pays once)", _score(_xa, 200, HSX).get_json()["xp"] == 3)
check("score XP: not a better one: nothing", _score(_xa, 150, HSX).get_json() == {"kept": False})
_paid = [_score(_xa, n, HSX).get_json()["xp"] for n in (300, 400, 500, 600)]
check("score XP: new bests pay at most 15 a day", _paid == [3, 3, 3, 0], _paid)
check("score XP: second at school: a best, top 3 and top 10", _score(_xb, 50, HSX).get_json()["xp"] == 3 + 20 + 10)
check("score XP: no school (a personal address): a best only", _score(_xg, 9000, HSX).get_json()["xp"] == 3)
check("score XP: a game that isn't a showcase pays nothing", _score(client(f"xpc@{M}"), 10).get_json() == {"kept": True, "xp": 0})
os.environ["TEACHER_EMAILS"] = _te + f",xpt@{M}"
check("score XP: teachers earn none", _score(client(f"xpt@{M}"), 99999, HSX).get_json() == {"kept": True, "xp": 0})
os.environ["TEACHER_EMAILS"] = _te
_xdb = server.SessionLocal()
_xu = _xdb.query(accounts.User).filter_by(email=f"xpa@{M}").first()
_rows = _xdb.query(accounts.XpAward).filter_by(user_id=_xu.id).all()
check("score XP: in the XP list, said in words, as GameIDE's", sum(r.xp for r in _rows) == 3 * 5 + 70 and all(r.app == "gameide" for r in _rows)
      and any("Showcase scores" in r.reason for r in _rows), [(r.source, r.xp, r.reason) for r in _rows])
_xdb.close()

# A new version, published again (My Games' Update, then Publish): the board stays.
put(_amy, "hs1", project("hs1", "Scores v2"), 1)
check("high scores: publishing a new version keeps the board", _amy.post("/api/projects/hs1/publish", json={"title": "Scores", "visibility": "unlisted"}).get_json()["published"]["id"] == HS
      and _board(_amy)["mine"]["score"] == 500)
# A new version imported as a game of its own and published by itself, then put in place of the old one.
put(_amy, "hs9", project("hs9", "Scores v3"), 0)
_new = _amy.post("/api/projects/hs9/publish", json={"title": "Scores v3", "visibility": "unlisted"}).get_json()["published"]["id"]
_score(_amy, 600, _new)                      # better than her 500 on the old board
_score(_ben, 10, _new)                       # worse than his 300
_zoe = client(f"zoe@{M}")
_score(_zoe, 77, _new)                       # only on the new one
_ben.put(f"/api/play/{_new}/save", json={"data": {"v": "new"}, "at": 5000})
_ben.put(f"/api/play/{HS}/save", json={"data": {"v": "old"}, "at": 4000})
check("publish offers their other games to put it in place of", HS in [o["id"] for o in _amy.get("/api/projects/hs9/publish").get_json()["others"]])
check("…never anyone else's", _ben.post("/api/projects/hs9/publish", json={"title": "x", "visibility": "unlisted", "replace": HS}).status_code == 403
      and _pat.get("/api/projects/hs9/publish").status_code == 403)
_plays_before = _sdb.query(server.gamestore.Published).filter_by(slug=HS).first().plays
r = _amy.post("/api/projects/hs9/publish", json={"title": "Scores", "visibility": "unlisted", "replace": HS})
check("published in place of the old one: the old link", r.status_code == 200 and r.get_json()["published"]["id"] == HS, r.get_json())
check("…playing the new version", client().get(f"/api/play/{HS}").get_json()["project"]["name"] == "Scores v3")
check("…and its own link is gone", client().get(f"/api/play/{_new}").status_code == 404)
_mine = lambda c: (_board(c)["mine"] or {}).get("score")
check("…each player keeps their best of the two boards", (_mine(_amy), _mine(_ben), _mine(_zoe)) == (600, 300, 77), (_mine(_amy), _mine(_ben), _mine(_zoe)))
check("…and their newer save", _ben.get(f"/api/play/{HS}/save").get_json()["data"] == {"v": "new"})
check("…from one of their own only", _amy.post("/api/projects/hs9/publish", json={"title": "x", "visibility": "unlisted", "replace": "nosuchgame"}).status_code == 404)
put(_ben, "hsb", project("hsb", "Ben's"), 0)
_bens = _ben.post("/api/projects/hsb/publish", json={"title": "Ben's", "visibility": "unlisted"}).get_json()["published"]["id"]
check("…never in place of someone else's game", _amy.post("/api/projects/hs9/publish", json={"title": "x", "visibility": "unlisted", "replace": _bens}).status_code == 404
      and client().get(f"/api/play/{_bens}").get_json()["project"]["name"] == "Ben's")
_sdb.close()
_sdb = server.SessionLocal()
_pid = _sdb.query(server.gamestore.Published).filter_by(slug=HS).first().id
check("…and the game it came from no longer has it", _amy.get("/api/projects/hs1/publish").get_json()["published"] is None)
_sdb.close()
_sdb = server.SessionLocal()
check("high scores: unpublishing takes the scores with it", _amy.delete("/api/projects/hs9/publish").status_code == 200 and _sdb.query(server.gamestore.HighScore).filter_by(published_id=_pid).count() == 0)
# Lowest wins, and clock times: ranked by the published game's own settings.
put(_amy, "hs3", project("hs3", "Golfish", settings={"stepsPerSecond": 60, "scoreboard": {"lowest": True, "unit": "strokes"}}), 0)
LO = _amy.post("/api/projects/hs3/publish", json={"title": "Golfish", "visibility": "unlisted"}).get_json()["published"]["id"]
_score(_amy, 50, LO)
_score(_ben, 40, LO)
_b = _board(_pat, LO)
check("high scores: lowest wins when the game says so", [r["score"] for r in _b["scores"]] == [40, 50] and _b["lowest"] is True and _b["unit"] == "strokes", _b)
check("high scores: a higher score isn't your best then", _score(_ben, 60, LO).get_json() == {"kept": False} and _board(_ben, LO)["mine"] == {"score": 40, "rank": 1})
check("high scores: a lower one is", _score(_amy, 30, LO).get_json()["kept"] is True and _board(_amy, LO)["mine"] == {"score": 30, "rank": 1})
_forged = _ben.post(f"/api/play/{LO}/score", json={"score": 90, "lowest": False, "unit": "points"}).get_json()
_bf = _board(_pat, LO)
check("high scores: a page can't change the rules", _forged == {"kept": False} and _bf["lowest"] is True and _bf["unit"] == "strokes", (_forged, _bf))
put(_amy, "hs4", project("hs4", "Racer", settings={"stepsPerSecond": 60, "scoreboard": {"lowest": True, "unit": "time"}}), 0)
TI = _amy.post("/api/projects/hs4/publish", json={"title": "Racer", "visibility": "unlisted"}).get_json()["published"]["id"]
_score(_amy, 65.5, TI)
check("high scores: a time keeps its hundredths", _board(_amy, TI)["mine"]["score"] == 6550 and _board(_amy, TI)["unit"] == "time", _board(_amy, TI))
put(_amy, "hs5", project("hs5", "Plain"), 0)
PL = _amy.post("/api/projects/hs5/publish", json={"title": "Plain", "visibility": "unlisted"}).get_json()["published"]["id"]
_bp = _board(_amy, PL)
check("high scores: a game that says nothing is highest wins", _bp["lowest"] is False and _bp["unit"] == "", _bp)
# More than one board (the kids' ask, 2026-12-04: Thin Air's unlimited mode beside its daily one):
# each named in the game's settings; a score names its board; each board ranks on its own.
put(_amy, "hs6", project("hs6", "Boards", settings={"stepsPerSecond": 60, "scoreboard": {"unit": "points", "name": "Daily",
    "boards": [{"name": "Unlimited"}, {"name": "Fast", "lowest": True, "unit": "time"}]}}), 0)
MB = _amy.post("/api/projects/hs6/publish", json={"title": "Boards", "visibility": "unlisted"}).get_json()["published"]["id"]
_nb = lambda c, b: c.get(f"/api/play/{MB}/scores?board={b}").get_json()
_ns = lambda c, n, b: c.post(f"/api/play/{MB}/score", json={"score": n, "board": b})
check("boards: the game's boards are listed, its own first, by the names its settings give",
      _board(_amy, MB)["boards"] == [{"name": "", "label": "Daily"}, {"name": "Unlimited", "label": "Unlimited"}, {"name": "Fast", "label": "Fast"}], _board(_amy, MB))
check("boards: a score on a named board is kept there", _ns(_amy, 400, "Unlimited").get_json()["kept"] is True and _ns(_ben, 900, "Unlimited").get_json()["kept"] is True)
_score(_amy, 70, MB)
check("boards: …and the game's own board is separate", [r["score"] for r in _board(_pat, MB)["scores"]] == [70]
      and [(r["name"], r["score"]) for r in _nb(_pat, "Unlimited")["scores"]] == [("Ben", 900), ("Amy", 400)], (_board(_pat, MB), _nb(_pat, "Unlimited")))
check("boards: only your best stays on each", _ns(_amy, 300, "Unlimited").get_json() == {"kept": False} and _nb(_amy, "Unlimited")["mine"] == {"score": 400, "rank": 2})
check("boards: a board the game doesn't name takes nothing", _ns(_amy, 5, "Made up").status_code == 400 and _ns(_amy, 5, 7).status_code == 400)
check("boards: …and has nothing to show", _amy.get(f"/api/play/{MB}/scores?board=Made%20up").status_code == 404)
_ns(_amy, 61.25, "Fast")
_ns(_ben, 59.5, "Fast")
_fb = _nb(_pat, "Fast")
check("boards: a board's own rules (lowest wins, a time)", [r["score"] for r in _fb["scores"]] == [5950, 6125] and _fb["lowest"] is True and _fb["unit"] == "time" and _fb["board"] == "Fast", _fb)
check("boards: …and the others keep the game's", _nb(_pat, "Unlimited")["lowest"] is False and _nb(_pat, "Unlimited")["unit"] == "points")
_tnb = _pat.get(f"/api/play/{MB}/scores?board=Unlimited").get_data(as_text=True)
check("boards: first names only, no email, on a named board too", "Yoder" not in _tnb and "Zebrowski" not in _tnb and "@" not in _tnb, _tnb)
from datetime import datetime, timedelta, timezone  # noqa: E402
# A daily board (the kids' ask, 2026-12-15, Thin Air): only today's scores, from the school's midnight.
put(_amy, "hs7", project("hs7", "Daily", settings={"stepsPerSecond": 60, "scoreboard": {"daily": True, "boards": [{"name": "Ever"}, {"name": "Runs", "daily": True}]}}), 0)
DY = _amy.post("/api/projects/hs7/publish", json={"title": "Daily", "visibility": "unlisted"}).get_json()["published"]["id"]
_score(_amy, 500, DY); _score(_ben, 200, DY)
_amy.post(f"/api/play/{DY}/score", json={"score": 50, "board": "Ever"})
_amy.post(f"/api/play/{DY}/score", json={"score": 70, "board": "Runs"})
_dyid = _sdb.query(server.gamestore.Published).filter_by(slug=DY).first().id
for _r in _sdb.query(server.gamestore.HighScore).filter_by(published_id=_dyid).all():
    if _r.score == 500:
        _r.updated_at = server.publishing.day_start() - timedelta(minutes=1)   # Amy's was last night
_sdb.query(server.gamestore.BoardScore).filter_by(published_id=_dyid).update({"updated_at": server.publishing.day_start() - timedelta(days=3)})
_sdb.commit()
check("daily board: yesterday's scores are gone from it", [(r["name"], r["score"]) for r in _board(_pat, DY)["scores"]] == [("Ben", 200)]
      and _board(_amy, DY)["mine"] is None, _board(_pat, DY))
check("daily board: …and today's first score counts, though lower than yesterday's", _score(_amy, 100, DY).get_json()["kept"] is True
      and [(r["name"], r["score"]) for r in _board(_pat, DY)["scores"]] == [("Ben", 200), ("Amy", 100)], _board(_pat, DY))
check("daily board: a board not marked daily keeps old scores", [r["score"] for r in _pat.get(f"/api/play/{DY}/scores?board=Ever").get_json()["scores"]] == [50])
# Thin Air's Unlimited (the teacher, 2026-12-17: "make sure all the daily scores are cleared daily")
check("daily board: a named board marked daily empties too", _pat.get(f"/api/play/{DY}/scores?board=Runs").get_json()["scores"] == [])
check("daily board: …and its first score today counts, though lower", _amy.post(f"/api/play/{DY}/score", json={"score": 20, "board": "Runs"}).get_json()["kept"] is True
      and [r["score"] for r in _pat.get(f"/api/play/{DY}/scores?board=Runs").get_json()["scores"]] == [20])
_ny = lambda *a: datetime(*a, tzinfo=timezone.utc)
check("daily board: the day starts at midnight in New York (winter and summer)",
      server.publishing.day_start(_ny(2026, 12, 15, 4, 59)) == datetime(2026, 12, 14, 5, 0)
      and server.publishing.day_start(_ny(2026, 12, 15, 5, 0)) == datetime(2026, 12, 15, 5, 0)
      and server.publishing.day_start(_ny(2026, 7, 1, 12, 0)) == datetime(2026, 7, 1, 4, 0))
_mbid = _sdb.query(server.gamestore.Published).filter_by(slug=MB).first().id
check("boards: unpublishing takes every board's scores with it", _amy.delete("/api/projects/hs6/publish").status_code == 200
      and _sdb.query(server.gamestore.BoardScore).filter_by(published_id=_mbid).count() == 0)
check("high scores: …and the game's gone", client(f"pat@{M}").get(f"/api/play/{HS}/scores").status_code == 404)
_sdb.close()

# ---------------------------------------------------------------- multiplayer rooms (multiplayer.py)
import multiplayer  # noqa: E402
S = "net.example"
_ndb = server.SessionLocal()
_tid = _ndb.query(accounts.User).filter_by(email="teacher@example.com").first().id
_k1 = accounts.Course(teacher_id=_tid, name="Net K1", app="gameide")
_k2 = accounts.Course(teacher_id=_tid, name="Net K2", app="gameide")
_kpy = accounts.Course(teacher_id=_tid, name="Net Python", app="pyide")
_ndb.add_all([_k1, _k2, _kpy])
_ndb.flush()
K1, K2, KPY = _k1.id, _k2.id, _kpy.id
for _e in ["nia", "oli"] + [f"k{i}" for i in range(20)]:
    _ndb.add(accounts.Enrollment(class_id=K1, email=f"{_e}@{S}", name=_e))
_ndb.add(accounts.Enrollment(class_id=K2, email=f"pam@{S}", name="pam"))
_ndb.add(accounts.Enrollment(class_id=KPY, email=f"pyo@{S}", name="pyo"))
_ndb.commit()
_nia, _oli, _pam, _quinn, _pyo = (client(f"{n}@{S}") for n in ("nia", "oli", "pam", "quinn", "pyo"))
_nteach = client("teacher@example.com")
for _email, _first, _last in ((f"nia@{S}", "Nia", "Quartermain"), (f"oli@{S}", "Oli", "Vandersloot")):
    _u = _ndb.query(accounts.User).filter_by(email=_email).first()
    _u.first_name, _u.last_name, _u.name = _first, _last, f"{_first} {_last}"
_ndb.commit()
put(_nia, "net1", project("net1", "Climb"), 0)
NG = _nia.post("/api/projects/net1/publish", json={"title": "Climb", "visibility": "unlisted"}).get_json()["published"]["id"]
put(_nia, "net2", project("net2", "Other"), 0)
NG2 = _nia.post("/api/projects/net2/publish", json={"title": "Other", "visibility": "unlisted"}).get_json()["published"]["id"]


def _sync(c, tok, **kw):
    return c.post("/api/net/sync", json={"token": tok, **kw})


def _others(c, tok, **kw):
    return {p["number"]: p for p in (_sync(c, tok, **kw).get_json() or {}).get("players", [])}


check("rooms: signing in comes first", client().post(f"/api/play/{NG}/net/create", json={}).status_code == 401
      and client().post(f"/api/play/{NG}/net/join", json={"code": "BCDF"}).status_code == 401)
# Not tied to classes (the teacher's decision, 2026-11-08): they use GameIDE across all
# their classes, so anyone signed in, any email, makes and joins rooms.
_qr = _quinn.post(f"/api/play/{NG}/net/create", json={})
check("rooms: anyone signed in makes a room, in a class or not", _qr.status_code == 200 and _qr.get_json()["number"] == 1, _qr.get_json())
_quinn.post("/api/net/leave", json={"token": _qr.get_json()["token"]})
_r = _nia.post(f"/api/play/{NG}/net/create", json={}).get_json()
CODE, NT = _r["code"], _r["token"]
check("rooms: a room has a four-letter code with no vowels", re.fullmatch(r"[B-DF-HJ-NP-TV-XZ]{4}", CODE) is not None, CODE)
check("rooms: its maker is player 1, by first name", _r["number"] == 1 and _r["name"] == "Nia" and _r["state"] == {}, _r)
_anyone = [c.post(f"/api/play/{NG}/net/join", json={"code": CODE}).get_json() for c in (_pam, _pyo, _quinn)]
check("rooms: anyone signed in joins by the code: another class, a PyIDE class, no class", all(a.get("token") for a in _anyone), _anyone)
for _c, _a in zip((_pam, _pyo, _quinn), _anyone):
    _c.post("/api/net/leave", json={"token": _a.get("token")})
_r = _oli.post(f"/api/play/{NG}/net/join", json={"code": " " + CODE.lower()[:2] + " " + CODE.lower()[2:]}).get_json()
OT = _r["token"]
check("rooms: someone joins by the code, typed any old way", _r["number"] == 2 and _r["code"] == CODE, _r)
_no_room = _pam.post(f"/api/play/{NG}/net/join", json={"code": "ZZZZ" if CODE != "ZZZZ" else "BBBB"})
check("rooms: a wrong code is told so", _no_room.status_code == 404 and "no room" in _no_room.get_json()["error"], _no_room.get_json())
check("rooms: a code is for its own game", _oli.post(f"/api/play/{NG2}/net/join", json={"code": CODE}).status_code == 404)
_tj = _nteach.post(f"/api/play/{NG}/net/join", json={"code": CODE}).get_json()
check("rooms: a teacher joins, by last name", _tj.get("number") == 3 and _tj.get("name") != "", _tj)
_nteach.post("/api/net/leave", json={"token": _tj["token"]})

_sync(_nia, NT, state={"x": 10, "y": -400, "pic": 2})
_seen = _others(_oli, OT)
check("rooms: a player's state reaches the others", _seen.get(1) == {"number": 1, "name": "Nia", "state": {"x": 10, "y": -400, "pic": 2}}, _seen)
check("rooms: …and not themselves", 1 not in _others(_nia, NT) and 2 in _others(_nia, NT))
_raw = _sync(_oli, OT).get_data(as_text=True)
check("rooms: no email, last name or token goes out", "@" not in _raw and "Quartermain" not in _raw and "Vandersloot" not in _raw and NT not in _raw and "user" not in _raw, _raw)
check("rooms: someone else's token does nothing", _sync(_pam, NT).status_code == 410 and _sync(client(), NT).status_code == 401)
check("rooms: a state is a small dict", _sync(_nia, NT, state=[1]).status_code == 400
      and _sync(_nia, NT, state={"a": "x" * 3000}).status_code == 400 and _sync(_nia, NT, msgs=[{}] * 11).status_code == 400)

_a = _sync(_oli, OT).get_json()["after"]
_sync(_nia, NT, msgs=[{"snowball": [1, 2]}])
_got = _sync(_oli, OT, after=_a).get_json()
check("rooms: a message reaches the others once", [m["data"] for m in _got["msgs"]] == [{"snowball": [1, 2]}] and _got["msgs"][0]["from"] == 1, _got)
check("rooms: …once", _sync(_oli, OT, after=_got["after"]).get_json()["msgs"] == [])
check("rooms: …and not its sender", _sync(_nia, NT, after=_a).get_json()["msgs"] == [])

_a = _sync(_oli, OT).get_json()["after"]
_held = _sync(_oli, OT, away=True, after=_a).get_json()
check("rooms: an away player is hidden from the others", 2 not in _others(_nia, NT))
_sync(_nia, NT, msgs=[{"snowball": [3, 4]}])
_held2 = _sync(_oli, OT, away=True, after=_held["after"]).get_json()
check("rooms: an away player gets no messages", _held2["msgs"] == [] and _held2["after"] > _held["after"], _held2)
_back = _sync(_oli, OT, away=False, after=_held2["after"]).get_json()
check("rooms: …and none of what they missed when they're back", _back["msgs"] == [] and 2 in _others(_nia, NT), _back)
_sync(_oli, OT, away=True, msgs=[{"snowball": [9, 9]}])
check("rooms: an away player's messages go nowhere", _sync(_nia, NT, after=_back["after"]).get_json()["msgs"] == [])
_sync(_oli, OT, away=False)

_sync(_oli, OT, state={"best": 1234})
with _oli.session_transaction() as sess:
    sess["act"], sess["busy"] = int(time.time()) - 600, 0
_sync(_oli, OT)
_oli.post("/api/net/leave", json={"token": "nothing"})
with _oli.session_transaction() as sess:
    _act, _busy = sess["act"], sess.get("busy", 0)
check("rooms: playing isn't working: a sync adds no XP working time", _busy == 0 and int(time.time()) - _act >= 599, (_act, _busy))
_oli.post("/api/net/leave", json={"token": OT})
check("rooms: leaving is at once", 2 not in _others(_nia, NT))
check("rooms: …and a closing page's late sync doesn't bring them back", _sync(_oli, OT, away=True).status_code == 410 and _sync(_nia, NT).get_json()["here"] == 1)
_r = _oli.post(f"/api/play/{NG}/net/join", json={"code": CODE}).get_json()
check("rooms: coming back keeps your number and state", _r["number"] == 2 and _r["state"] == {"best": 1234}, _r)
check("rooms: …and the old page's token stops", _sync(_oli, OT).status_code == 410)
OT = _r["token"]
_r2 = _oli.post(f"/api/play/{NG}/net/join", json={"code": CODE}).get_json()
check("rooms: a second tab takes over from the first", _sync(_oli, OT).status_code == 410 and _sync(_oli, _r2["token"]).status_code == 200)
OT = _r2["token"]

_kids = [client(f"k{i}@{S}") for i in range(20)]
_kt = [k.post(f"/api/play/{NG}/net/join", json={"code": CODE}).get_json() for k in _kids]
check("rooms: twenty at most", [bool(t.get("token")) for t in _kt].count(True) == 18 and _kids[18].post(f"/api/play/{NG}/net/join", json={"code": CODE}).status_code == 409,
      [t.get("number") for t in _kt])
check("rooms: numbers 1 to 20, each once", sorted([1, 2] + [t["number"] for t in _kt if t.get("token")]) == list(range(1, 21)))
check("rooms: everyone sees the other nineteen", len(_others(_nia, NT)) == 19 and _sync(_nia, NT).get_json()["here"] == 20)

# net_tell: a message for one player only (a secret role, say); net_host: the game in charge.
_ka, _kb = [(_kids[i], _kt[i]['token'], _kt[i]['number']) for i in (1, 2)][0], [(_kids[i], _kt[i]['token'], _kt[i]['number']) for i in (1, 2)][1]
_a0 = _sync(_ka[0], _ka[1]).get_json()["after"]
_b0 = _sync(_kb[0], _kb[1]).get_json()["after"]
_n0 = _sync(_nia, NT).get_json()["after"]
_sync(_nia, NT, tells=[[_ka[2], {"role": "mimic"}]])
_ga = _sync(_ka[0], _ka[1], after=_a0).get_json()["msgs"]
check("rooms: a private message reaches its player, marked private", _ga == [{"from": 1, "data": {"role": "mimic"}, "age": _ga[0]["age"], "private": True}] if _ga else False, _ga)
check("rooms: …and nobody else", _sync(_kb[0], _kb[1], after=_b0).get_json()["msgs"] == [])
check("rooms: …nor back to its sender", _sync(_nia, NT, after=_n0).get_json()["msgs"] == [])
check("rooms: a message to one player is shaped [number, message]", _sync(_nia, NT, tells=[["two", 1]]).status_code == 400 and _sync(_nia, NT, tells=[[2]]).status_code == 400)
check("rooms: the host is the room's maker", _sync(_ka[0], _ka[1]).get_json()["host"] == 1)
_sync(_nia, NT, away=True)
check("rooms: …and the next one while they're away", _sync(_ka[0], _ka[1]).get_json()["host"] == 2)
_sync(_nia, NT, away=False)
check("rooms: …and theirs again when they're back", _sync(_ka[0], _ka[1]).get_json()["host"] == 1)
_kids[0].post("/api/net/leave", json={"token": _kt[0]["token"]})
_r = _kids[19].post(f"/api/play/{NG}/net/join", json={"code": CODE}).get_json()
check("rooms: someone leaving makes room, and their number is given out again", _r.get("number") == _kt[0]["number"], _r)
for k, t in zip(_kids, _kt):
    if t.get("token"):
        k.post("/api/net/leave", json={"token": t["token"]})

_r = _oli.post(f"/api/play/{NG}/net/create", json={}).get_json()
check("rooms: one room per game: making another leaves the first", 2 not in _others(_nia, NT) and _r["number"] == 1)
_rdb = server.SessionLocal()
_old = _rdb.query(gamestore.NetRoom).filter_by(code=_r["code"], published_id=_rdb.query(gamestore.Published).filter_by(slug=NG).first().id).first()
_old.active_at = time.time() - multiplayer.ROOM_IDLE_SECONDS - 5
_old_id = _old.id
_rdb.commit()
_rdb.close()
_nia.post(f"/api/play/{NG}/net/join", json={"code": CODE})
_rdb = server.SessionLocal()
check("rooms: a room idle half an hour is deleted, players and all", _rdb.get(gamestore.NetRoom, _old_id) is None
      and _rdb.query(gamestore.NetPlayer).filter_by(room_id=_old_id).count() == 0)
_pid = _rdb.query(gamestore.Published).filter_by(slug=NG).first().id
_rdb.close()
_sync(_nia, _nia.post(f"/api/play/{NG}/net/join", json={"code": CODE}).get_json()["token"], msgs=[{"a": 1}])
check("rooms: unpublishing takes its rooms with it", _nia.delete("/api/projects/net1/publish").status_code == 200)
_rdb = server.SessionLocal()
check("rooms: …all of them", _rdb.query(gamestore.NetRoom).filter_by(published_id=_pid).count() == 0
      and _rdb.query(gamestore.NetPlayer).count() == _rdb.query(gamestore.NetPlayer).join(gamestore.NetRoom, gamestore.NetRoom.id == gamestore.NetPlayer.room_id).count())
_rdb.close()
_ndb.close()

# ---- How many a room holds: 20, unless the published game's settings.netPlayers says
# otherwise, up to 25 (Undertow asks for 25: the teacher's choice, 2026-11-09).
def _fill(game, settings, people):
    put(_nia, game, project(game, game, settings={"stepsPerSecond": 60, **settings}), 0)
    pid = _nia.post(f"/api/projects/{game}/publish", json={"title": game, "visibility": "unlisted"}).get_json()["published"]["id"]
    made = client(f"{game}0@{S}").post(f"/api/play/{pid}/net/create", json={}).get_json()
    joined = [made] + [client(f"{game}{i}@{S}").post(f"/api/play/{pid}/net/join", json={"code": made["code"]}) for i in range(1, people)]
    return [made] + [r.get_json() for r in joined[1:]], [r.status_code for r in joined[1:]]


_got, _codes = _fill("cap20", {}, 21)
check("rooms: 20 players at most, as a game says nothing", _codes[:19] == [200] * 19 and _codes[19] == 409
      and "20 players" in _got[-1].get("error", ""), (_codes, _got[-1]))
_got, _codes = _fill("cap25", {"netPlayers": 25}, 26)
check("rooms: a game asking for 25 (Undertow) holds 25, and no more", _codes[:24] == [200] * 24 and _codes[24] == 409
      and "25 players" in _got[-1].get("error", "") and _got[24].get("number") == 25, (_codes, _got[-1]))
_cdb = server.SessionLocal()
_room = _cdb.query(gamestore.NetRoom).order_by(gamestore.NetRoom.id.desc()).first()
_pub = _cdb.get(gamestore.Published, _room.published_id)
_was = _pub.data
_sizes = []
for _ask in (99, 1, "lots", True, None):
    _d = json.loads(_was)
    _d["settings"]["netPlayers"] = _ask
    _pub.data = json.dumps(_d)
    _cdb.commit()
    _sizes.append(multiplayer.room_size(_cdb, _room))
_pub.data = _was
_cdb.commit()
check("rooms: a game can't ask for more than 25, or for nonsense", _sizes == [25, 2, 20, 20, 20], _sizes)
_cdb.close()

# ---- "Find me a match" (Tabletop Siege, the teacher's ask 2026-11-09): pairs whoever is waiting.
put(_nia, "duel", project("duel", "Duel", settings={"stepsPerSecond": 60, "netPlayers": 2}), 0)
DUEL = _nia.post("/api/projects/duel/publish", json={"title": "Duel", "visibility": "unlisted"}).get_json()["published"]["id"]
_m = {n: client(f"match{n}@{S}") for n in "abcdef"}
_ma = _m["a"].post(f"/api/play/{DUEL}/net/match", json={}).get_json()
_ma2 = _m["a"].post(f"/api/play/{DUEL}/net/match", json={}).get_json()
check("matching: the first waits in a new room of their own, and a reload finds it again",
      _ma.get("number") == 1 and _ma2.get("code") == _ma["code"] and _ma2.get("number") == 1, (_ma, _ma2))
_mb = _m["b"].post(f"/api/play/{DUEL}/net/match", json={}).get_json()
check("matching: the next is put in with them", _mb.get("code") == _ma["code"] and _mb.get("number") == 2, _mb)
_mc = _m["c"].post(f"/api/play/{DUEL}/net/match", json={}).get_json()
check("matching: a full room isn't handed out: the third waits in a new one",
      _mc.get("code") not in (None, _ma["code"]) and _mc.get("number") == 1, _mc)
_m["c"].post("/api/net/leave", json={"token": _mc["token"]})
_md = _m["d"].post(f"/api/play/{DUEL}/net/match", json={}).get_json()
check("matching: a room whose waiter has gone isn't handed out", _md.get("code") not in (None, _mc["code"], _ma["code"]) and _md.get("number") == 1, _md)
check("matching: signing in comes first", client().post(f"/api/play/{DUEL}/net/match", json={}).status_code == 401)
# A game whose rooms hold more (20, saying nothing): matching still pairs, two to a room.
put(_nia, "trio", project("trio", "Trio"), 0)
TRIO = _nia.post("/api/projects/trio/publish", json={"title": "Trio", "visibility": "unlisted"}).get_json()["published"]["id"]
_t1, _t2, _t3 = (_m[n].post(f"/api/play/{TRIO}/net/match", json={}).get_json() for n in "abc")
check("matching: pairs, even in a game whose rooms hold more", _t2.get("code") == _t1.get("code") and _t3.get("code") not in (None, _t1.get("code")), (_t1, _t2, _t3))
_me = _m["e"].post(f"/api/play/{DUEL}/net/join", json={"code": _ma["code"]})
check("matching: a matched room is full at two, by its code too", _me.status_code == 409, _me.get_json())

# ---- The same rooms, LIVE: one process, rooms in memory (GAMEIDE_ONE_PROCESS=1 on Render).
# Pages use WebSockets then (the browser tests); a page that can't polls, served from
# memory: these checks poll. The rules are the same; the database is touched only
# every few seconds.
multiplayer.LIVE = True
multiplayer.Live.reset()
put(_nia, "net3", project("net3", "Live"), 0)
NG3 = _nia.post("/api/projects/net3/publish", json={"title": "Live", "visibility": "unlisted"}).get_json()["published"]["id"]
_lr = _nia.post(f"/api/play/{NG3}/net/create", json={}).get_json()
LCODE, LNT = _lr["code"], _lr["token"]
_lo = _oli.post(f"/api/play/{NG3}/net/join", json={"code": LCODE}).get_json()
LOT = _lo["token"]
check("live rooms: made and joined as before", _lr["number"] == 1 and _lo["number"] == 2 and multiplayer.Live.player(LNT, _lr and server.SessionLocal().query(accounts.User).filter_by(email=f"nia@{S}").first().id) is not None)
_rdb = server.SessionLocal()
_msgs_before = _rdb.query(gamestore.NetMessage).count()
_rdb.close()
_sync(_nia, LNT, state={"x": 7, "y": 8})
check("live rooms: a state reaches the others", _others(_oli, LOT).get(1) == {"number": 1, "name": "Nia", "state": {"x": 7, "y": 8}})
check("live rooms: …not themselves", 1 not in _others(_nia, LNT))
_raw = _sync(_oli, LOT).get_data(as_text=True)
check("live rooms: no email, last name or token goes out", "@" not in _raw and "Quartermain" not in _raw and LNT not in _raw, _raw)
check("live rooms: someone else's token does nothing", _sync(_pam, LNT).status_code == 410 and _sync(client(), LNT).status_code == 401)
check("live rooms: a state is a small dict", _sync(_nia, LNT, state=[1]).status_code == 400 and _sync(_nia, LNT, state={"a": "x" * 3000}).status_code == 400)
_a = _sync(_oli, LOT).get_json()["after"]
_sync(_nia, LNT, msgs=[{"snowball": [1, 2]}])
_got = _sync(_oli, LOT, after=_a).get_json()
check("live rooms: a message reaches the others", [m["data"] for m in _got["msgs"]] == [{"snowball": [1, 2]}] and _got["msgs"][0]["from"] == 1, _got)
check("live rooms: …once", _sync(_oli, LOT, after=_got["after"]).get_json()["msgs"] == [])
check("live rooms: …and not its sender", _sync(_nia, LNT, after=_a).get_json()["msgs"] == [])
_rdb = server.SessionLocal()
check("live rooms: messages never touch the database", _rdb.query(gamestore.NetMessage).count() == _msgs_before)
_rdb.close()
_a = _sync(_oli, LOT).get_json()["after"]
_h = _sync(_oli, LOT, away=True, after=_a).get_json()
check("live rooms: an away player is hidden", 2 not in _others(_nia, LNT))
_sync(_nia, LNT, msgs=[{"snowball": [3, 4]}])
_h2 = _sync(_oli, LOT, away=True, after=_h["after"]).get_json()
check("live rooms: …gets no messages, and none of them when back", _h2["msgs"] == [] and _sync(_oli, LOT, away=False, after=_h2["after"]).get_json()["msgs"] == [])
_sync(_oli, LOT, away=True, msgs=[{"lost": 1}])
check("live rooms: …and what they send meanwhile goes nowhere", _sync(_nia, LNT, after=_h2["after"]).get_json()["msgs"] == [])
_sync(_oli, LOT, away=False, state={"best": 77})
# Its state reaches the database now and then, for joins and reloads to read.
multiplayer.Live.write_back(multiplayer.Live.player(LOT, server.SessionLocal().query(accounts.User).filter_by(email=f"oli@{S}").first().id), force=True)
_oli.post("/api/net/leave", json={"token": LOT})
check("live rooms: leaving is at once", 2 not in _others(_nia, LNT) and _sync(_nia, LNT).get_json()["here"] == 1)
check("live rooms: …and a closing page's late sync doesn't bring them back", _sync(_oli, LOT, away=True).status_code == 410)
_lo = _oli.post(f"/api/play/{NG3}/net/join", json={"code": LCODE}).get_json()
check("live rooms: coming back keeps your number and state", _lo["number"] == 2 and _lo["state"] == {"best": 77}, _lo)
LOT = _lo["token"]
check("live rooms: …and they're back in the others' game", 2 in _others(_nia, LNT))
# A restart empties memory: the database still knows who's in which room.
multiplayer.Live.reset()
check("live rooms: after a restart, a page carries on", _sync(_oli, LOT).status_code == 200 and 2 in _others(_nia, LNT))
_lk = [client(f"k{i}@{S}") for i in range(19)]
_lkt = [k.post(f"/api/play/{NG3}/net/join", json={"code": LCODE}).get_json() for k in _lk]
check("live rooms: twenty at most", [bool(t.get("token")) for t in _lkt].count(True) == 18 and _sync(_nia, LNT).get_json()["here"] == 20, [t.get("number") for t in _lkt])

# net_tell: a message for one player only (a secret role, say); net_host: the game in charge.
_ka, _kb = [(_lk[i], _lkt[i]['token'], _lkt[i]['number']) for i in (1, 2)][0], [(_lk[i], _lkt[i]['token'], _lkt[i]['number']) for i in (1, 2)][1]
_a0 = _sync(_ka[0], _ka[1]).get_json()["after"]
_b0 = _sync(_kb[0], _kb[1]).get_json()["after"]
_n0 = _sync(_nia, LNT).get_json()["after"]
_sync(_nia, LNT, tells=[[_ka[2], {"role": "mimic"}]])
_ga = _sync(_ka[0], _ka[1], after=_a0).get_json()["msgs"]
check("live rooms: a private message reaches its player, marked private", _ga == [{"from": 1, "data": {"role": "mimic"}, "age": _ga[0]["age"], "private": True}] if _ga else False, _ga)
check("live rooms: …and nobody else", _sync(_kb[0], _kb[1], after=_b0).get_json()["msgs"] == [])
check("live rooms: …nor back to its sender", _sync(_nia, LNT, after=_n0).get_json()["msgs"] == [])
check("live rooms: a message to one player is shaped [number, message]", _sync(_nia, LNT, tells=[["two", 1]]).status_code == 400 and _sync(_nia, LNT, tells=[[2]]).status_code == 400)
check("live rooms: the host is the room's maker", _sync(_ka[0], _ka[1]).get_json()["host"] == 1)
_sync(_nia, LNT, away=True)
check("live rooms: …and the next one while they're away", _sync(_ka[0], _ka[1]).get_json()["host"] == 2)
_sync(_nia, LNT, away=False)
check("live rooms: …and theirs again when they're back", _sync(_ka[0], _ka[1]).get_json()["host"] == 1)
for k, t in zip(_lk, _lkt):
    if t.get("token"):
        k.post("/api/net/leave", json={"token": t["token"]})
check("live rooms: unpublishing takes its rooms, memory and all", _nia.delete("/api/projects/net3/publish").status_code == 200 and multiplayer.Live.rooms == {})
multiplayer.LIVE = False
multiplayer.Live.reset()

# ---------------------------------------------------------------- raids (raids.py)
# Kingdoms kept here, matched at the same school by trophies; the server decides the loot,
# the trophies and the shield, and checks a result against its offer. First names only.
import raids
put(_amy, "rd1", project("rd1", "Kingdom"), 0)
RD = _amy.post("/api/projects/rd1/publish", json={"title": "Kingdom", "visibility": "unlisted"}).get_json()["published"]["id"]
_KEEP = [{"kind": "keep", "gx": 33, "gy": 33, "level": 2}, {"kind": "wall", "gx": 30, "gy": 30, "level": 1}]
def _share(c, gold=10000, food=5000, buildings=None, power=2):
    return c.put(f"/api/play/{RD}/raid/base", json={"buildings": _KEEP if buildings is None else buildings, "gold": gold, "food": food, "power": power})
def _find(c):
    return c.post(f"/api/play/{RD}/raid/find", json={}).get_json()
def _finish(c, rid, **kw):
    body = {"stars": 0, "percent": 0, "gold": 0, "food": 0, "replay": []}
    body.update(kw)
    return c.post(f"/api/play/{RD}/raid/{rid}", json=body)
def _news(c):
    return c.get(f"/api/play/{RD}/raid/news").get_json()
check("raids: signing in comes first", client().put(f"/api/play/{RD}/raid/base", json={}).status_code == 401
      and client().post(f"/api/play/{RD}/raid/find", json={}).status_code == 401)
check("raids: a kingdom is buildings, gold, food and power",
      all(_share(_amy, buildings=b).status_code == 400 for b in ("castle", [{"kind": "Keep!", "gx": 1, "gy": 1, "level": 1}],
                                                                [{"kind": "keep", "gx": "1", "gy": 1, "level": 1}], [{"kind": "keep"}]))
      and _share(_amy, gold=-1).status_code == 400 and _share(_amy, gold=True).status_code == 400)
check("raids: nobody else yet: nobody to raid", _share(_amy).status_code == 200 and _find(_amy)["raid"] is None)
_share(_ben, gold=20000, food=8000)
_share(_far)
_share(_look)
_share(_mail2)
def _give_up(c, f):
    """A raid found and left: finished with nothing, so its defender is free again."""
    if f["raid"]:
        _finish(c, f["raid"]["id"])
    return f
# Picked at random among the nearest: asked a dozen times, only ever someone at the same school.
check("raids: only ever matched at your own school (never another school, a look-alike domain or a gmail)",
      all((_give_up(_pat, _find(_pat))["raid"] or {}).get("name") in ("Amy", "Ben") for _ in range(12)))
_f = _find(_amy)
_r = _f["raid"]
check("raids: matched with someone at your own school (never a look-alike domain or another school)", _r and _r["name"] == "Ben", _f)
_raw = json.dumps(_f)
check("raids: a raid names a first name, never an email or a last name", "@" not in _raw and "Yoder" not in _raw and M not in _raw, _raw)
check("raids: the loot on offer is the server's share of what they have", (_r["gold"], _r["food"]) == (4000, 1600), _r)
check("raids: a kingdom comes as its buildings only", _r["buildings"] == _KEEP)
check("raids: a personal address has no school, so nobody to raid", _find(_mail2)["raid"] is None)
# Picked at random among the nearest: asked a dozen times, never the one being raided.
check("raids: someone being raided isn't offered to anyone else meanwhile",
      all((_give_up(_pat, _find(_pat))["raid"] or {}).get("name") != "Ben" for _ in range(12)))
check("raids: no more loot than was on offer", _finish(_amy, _r["id"], stars=3, gold=4001, replay=[[0.1, "footman", 1, 1]]).status_code == 400
      and _finish(_amy, _r["id"], stars=4).status_code == 400)
check("raids: someone else can't finish your raid", _finish(_ben, _r["id"], stars=3).status_code == 404)
check("raids: a replay is a list of [time, troop, x, y]", _finish(_amy, _r["id"], replay=[["x", "footman", 1, 2]]).status_code == 400)
check("raids: …its steps troops, champions (\"warlord_5_900\"), spells (\"rage_3\") or abilities, nothing else",
      _finish(_amy, _r["id"], replay=[[0.1, "Warlord!", 1, 2]]).status_code == 400
      and _finish(_amy, _r["id"], replay=[[0.1, "<b>", 1, 2]]).status_code == 400)
_amy_before = _news(_amy)["trophies"]
_done = _finish(_amy, _r["id"], stars=2, percent=60, gold=3000, food=1000,
                replay=[[0.5, "footman", 20.5, 21], [1.0, "archer", 20, 22], [1.2, "warlord_5_900", 20, 21], [2.0, "rage_3", 25, 25], [2.0, "cry", 0, 0]])
check("raids: two stars win two thirds of what's at stake", _done.status_code == 200 and _done.get_json()["trophies"] == _r["win"] * 2 // 3, _done.get_json())
check("raids: …and it can't be finished twice", _finish(_amy, _r["id"], stars=3).status_code == 404)
_bn = _news(_ben)
_d = _bn["defenses"][0]
check("raids: the defender hears of it: who, the stars, what was taken, the trophies lost, and the replay",
      (_d["name"], _d["stars"], _d["gold"], _d["food"], _d["trophies"], _d["new"], len(_d["replay"])) == ("Amy", 2, 3000, 1000, -(_r["win"] * 2 // 3), True, 5), _d)
check("raids: …with no email or last name in it", "@" not in json.dumps(_bn) and "Zebrowski" not in json.dumps(_bn))
_top = _bn["top"]
check("raids: the news has the school's best raiders by trophies, first names, you marked, nobody from elsewhere",
      [t["name"] for t in _top] == sorted([t["name"] for t in _top], key=lambda n: -next(x["trophies"] for x in _top if x["name"] == n))
      and {t["name"] for t in _top} <= {"Amy", "Ben", "Pat"} and [t["you"] for t in _top if t["name"] == "Ben"] == [True], _top)
check("raids: two stars give the defender a shield of eight hours", 8 * 3600 - 60 < _bn["shield"] <= 8 * 3600, _bn["shield"])
check("raids: a shielded kingdom isn't offered", all((_give_up(_pat, _find(_pat))["raid"] or {}).get("name") != "Ben" for _ in range(12)))
check("raids: the raider's trophies go up by that", _done.get_json()["mine"] == _amy_before + _r["win"] * 2 // 3, _done.get_json())
_sdb = server.SessionLocal()
# The loot taken comes off the defender's kingdom kept here.
_bb = _sdb.query(raids.RaidBase).join(accounts.User, accounts.User.id == raids.RaidBase.user_id).filter(accounts.User.email == f"ben@{M}").first()
check("raids: the loot taken comes off the defender's kingdom kept here", (_bb.gold, _bb.food) == (17000, 7000), (_bb.gold, _bb.food))
_sdb.close()
check("raids: only the defender's game can say it's taken the loss",
      _amy.post(f"/api/play/{RD}/raid/seen", json={"ids": [_d["id"]]}).status_code == 200
      and _news(_ben)["defenses"][0]["new"] is True and _d["id"] not in [x["id"] for x in _news(_amy)["defenses"]])
check("raids: the defender's game says it's taken the loss", _ben.post(f"/api/play/{RD}/raid/seen", json={"ids": [_d["id"]]}).status_code == 200
      and _news(_ben)["defenses"][0]["new"] is False)
# Raiding ends your own shield; no stars lose trophies; trophies never below nothing.
_pr = _find(_ben)["raid"]
check("raids: raiding ends your own shield", _news(_ben)["shield"] == 0 and _pr is not None)
_before = _news(_ben)["trophies"]
check("raids: stars need troops", _finish(_ben, _pr["id"], stars=1).status_code == 400)
check("raids: no stars lose what's at stake", _finish(_ben, _pr["id"], stars=0, replay=[[0.1, "footman", 1, 1]]).get_json()["trophies"] == -_pr["lose"])
_lf = _find(_ben)["raid"]
check("raids: leaving without sending a troop costs nothing", _lf is None or _finish(_ben, _lf["id"]).get_json()["trophies"] == 0)
check("raids: …never below nothing", _news(_ben)["trophies"] == max(0, _before - _pr["lose"]))
check("raids: the trophies at stake: more against someone ahead, less against someone behind",
      raids.stakes(0, 300)[0] > raids.stakes(0, 0)[0] > raids.stakes(300, 0)[0] and raids.stakes(300, 0)[1] > raids.stakes(0, 300)[1])
check("raids: unpublishing takes the kingdoms and raids", _amy.delete("/api/projects/rd1/publish").status_code == 200
      and server.SessionLocal().query(raids.Raid).count() == 0 and server.SessionLocal().query(raids.RaidBase).count() == 0)

# ---------------------------------------------------------------- alliances (alliances.py)
# Same school only, first names only, no typed words (numbers for names, banners, phrases).
import alliances
put(_amy, "al1", project("al1", "Kingdom"), 0)
AL = _amy.post("/api/projects/al1/publish", json={"title": "Kingdom", "visibility": "unlisted"}).get_json()["published"]["id"]
def _al(c):
    return c.get(f"/api/play/{AL}/alliance").get_json()
def _ap(c, path, body=None):
    return c.post(f"/api/play/{AL}/alliance/{path}", json=body or {})
for _c, _t in ((_amy, 100), (_ben, 50), (_pat, 10)):
    _c.put(f"/api/play/{AL}/raid/base", json={"buildings": [{"kind": "keep", "gx": 1, "gy": 1, "level": 3}], "gold": 1, "food": 1, "power": 3})
_sdb = server.SessionLocal()
for _email, _t in ((f"amy@{M}", 100), (f"ben@{M}", 50), (f"pat@{M}", 10)):
    _u = _sdb.query(accounts.User).filter_by(email=_email).first()
    for _b in _sdb.query(raids.RaidBase).filter_by(user_id=_u.id).all():
        _b.trophies = _t
_sdb.commit()
_sdb.close()
check("alliances: signing in comes first", client().get(f"/api/play/{AL}/alliance").status_code == 401)
check("alliances: a personal address has no school, so no alliances", _ap(_mail2, "create", {"words": [1, 2], "banner": 3}).status_code == 403)
check("alliances: a name is two word numbers and a banner number, never words",
      all(_ap(_amy, "create", b).status_code == 400 for b in ({"words": ["Iron", "Wolves"], "banner": 1}, {"words": [1], "banner": 1},
                                                            {"words": [1, 99], "banner": 1}, {"words": [1, 2], "banner": "red"})))
_aid = _ap(_amy, "create", {"words": [4, 9], "banner": 2}).get_json()["id"]
check("alliances: founded, its founder its leader", _al(_amy)["alliance"]["you_lead"] is True and _al(_amy)["alliance"]["words"] == [4, 9])
check("alliances: …one alliance at a time", _ap(_amy, "create", {"words": [1, 1], "banner": 1}).status_code == 409)
check("alliances: classmates see it; another school doesn't", [a["id"] for a in _al(_ben)["school"]] == [_aid] and _al(_far)["school"] == [])
check("alliances: …and can't join it", _ap(_far, f"{_aid}/join").status_code == 404 and _ap(_look, f"{_aid}/join").status_code == 404)
check("alliances: a classmate joins", _ap(_ben, f"{_aid}/join").status_code == 200 and _al(_ben)["alliance"]["members"][1]["name"] == "Ben")
_raw = json.dumps(_al(_ben))
check("alliances: members by first name, never an email or a last name", "@" not in _raw and "Zebrowski" not in _raw and M not in _raw, _raw)
check("alliances: its trophies are its members' together", _al(_pat)["school"][0]["trophies"] == 150)
# Troops: asked for, given by an ally, taken once.
check("alliances: asking needs an alliance", _ap(_pat, "ask", {"room": 10}).status_code == 404)
check("alliances: asking for troops", _ap(_ben, "ask", {"room": 10}).status_code == 200)
check("alliances: …not again straight away", _ap(_ben, "ask", {"room": 10}).status_code == 429)
_rq = _al(_amy)["alliance"]["requests"][0]
check("alliances: allies see the request", (_rq["name"], _rq["room"], _rq["filled"], _rq["yours"]) == ("Ben", 10, 0, False))
check("alliances: you can't fill your own request", _ap(_ben, "give", {"request": _rq["id"], "kind": "footman", "count": 1, "space": 1}).status_code == 400)
check("alliances: someone outside the alliance can't give", _ap(_pat, "give", {"request": _rq["id"], "kind": "footman", "count": 1, "space": 1}).status_code == 400)
check("alliances: a gift is a troop's kind, a count and its room", _ap(_amy, "give", {"request": _rq["id"], "kind": "<b>", "count": 1, "space": 1}).status_code == 400)
check("alliances: an ally gives", _ap(_amy, "give", {"request": _rq["id"], "kind": "archer", "count": 3, "space": 1}).status_code == 200)
check("alliances: …no more than fits", _ap(_amy, "give", {"request": _rq["id"], "kind": "brute", "count": 2, "space": 5}).status_code == 409)
check("alliances: …nor more than five of yours to one request", _ap(_amy, "give", {"request": _rq["id"], "kind": "archer", "count": 3, "space": 1}).status_code == 409)
_g = _al(_ben)["alliance"]["gifts"]
check("alliances: the asker's game hears of the gift", [(x["from"], x["kind"], x["count"]) for x in _g] == [("Amy", "archer", 3)], _g)
check("alliances: …and says when it's taken them", _ap(_ben, "taken", {"ids": [_g[0]["id"]]}).status_code == 200 and _al(_ben)["alliance"]["gifts"] == [])
_ap(_pat, "create", {"words": [2, 3], "banner": 1})
check("alliances: another alliance's member can't fill a request", _ap(_pat, "give", {"request": _rq["id"], "kind": "footman", "count": 1, "space": 1}).status_code == 404)
_ap(_pat, "leave")
# Twenty at most: the twenty-first classmate is turned away.
_crowd = [client(f"s{_n}@{M}") for _n in range(19)]
for _c in _crowd[:18]:
    _ap(_c, f"{_aid}/join")
check("alliances: twenty at most", _ap(_crowd[18], f"{_aid}/join").status_code == 409 and len(_al(_ben)["alliance"]["members"]) == 20)
for _c in _crowd[:18]:
    _ap(_c, "leave")
# Messages: phrases by number only.
check("alliances: a message is a phrase's number", _ap(_amy, "say", {"phrase": "hello"}).status_code == 400 and _ap(_amy, "say", {"phrase": 3}).status_code == 200)
check("alliances: allies read it", [(m["name"], m["phrase"]) for m in _al(_ben)["alliance"]["messages"]] == [("Amy", 3)])
check("alliances: only the last forty are kept", all(_ap(_ben, "say", {"phrase": 1}).status_code == 200 for _ in range(45)) and len(_al(_ben)["alliance"]["messages"]) == 40)
# No raiding your own allies.
put(_amy, "al1", project("al1", "Kingdom"), 1)
check("alliances: raids never match you with an ally (Ben, nearest in trophies, never comes up)",
      all((_f := _amy.post(f"/api/play/{AL}/raid/find", json={}).get_json()["raid"]) is None or _f["name"] != "Ben" for _ in range(8)))
# Leaving: the leader passes on; the last one out ends it.
check("alliances: the leader leaves, the next longest-serving leads", _ap(_amy, "leave").status_code == 200 and _al(_ben)["alliance"]["you_lead"] is True)
check("alliances: the last one out ends it", _ap(_ben, "leave").status_code == 200 and _al(_ben)["school"] == [])
_ap(_ben, "create", {"words": [1, 2], "banner": 0})
check("alliances: unpublishing takes them", _amy.delete("/api/projects/al1/publish").status_code == 200
      and server.SessionLocal().query(alliances.Alliance).count() == 0 and server.SessionLocal().query(alliances.AllianceMember).count() == 0)

# ---------------------------------------------------------------- each file stored once
# gamestore.GameAsset: a copy points at the row holding the bytes. The database
# reached 90% of its plan on copies (2026-12-31): 310 MB of game files, 145 MB of them distinct.
from datetime import timedelta as _td
from sqlalchemy import text as _sql
_GA, _GP = gamestore.GameAsset, gamestore.GameProject


def _arow(slug, aid):
    db = server.SessionLocal()
    try:
        r = (db.query(_GA).join(_GP, _GA.project_id == _GP.id).filter(_GP.slug == slug, _GA.asset_id == aid).one())
        return {"id": r.id, "holds": r.data is not None, "same_as": r.same_as, "hash": r.hash}
    finally:
        db.close()


def _invariant():
    with server.engine.connect() as c:
        return sum(c.execute(_sql(f"select count(*) from {t} where (data is null) = (same_as is null)")).scalar()
                   for t in ("gameide_assets", "gameide_published_assets"))


PNG_A, PNG_B, PNG_C, PNG_D = (PNG + b"\x00" + bytes([n]) * 40 for n in (1, 2, 3, 4))
fred = client("fred@example.com")
for _s in ("one1", "one2"):
    put(fred, _s, project(_s, "Once " + _s, sprites=[{"frames": ["f1"]}]), 0)
fred.put("/api/projects/one1/assets/f1", data=PNG_A)
fred.put("/api/projects/one2/assets/f1", data=PNG_A)
_h, _c = _arow("one1", "f1"), _arow("one2", "f1")
check("store once: the first upload keeps the bytes", _h["holds"] and _h["same_as"] is None and _h["hash"])
check("store once: the same file in a second game points at it instead", not _c["holds"] and _c["same_as"] == _h["id"], (_h, _c))
check("store once: …and still comes back whole", fred.get("/api/projects/one2/assets/f1").data == PNG_A)
check("store once: sending it again is still accepted", fred.put("/api/projects/one2/assets/f1", data=PNG_A).status_code == 200)
check("store once: …and different bytes under its id still refused", fred.put("/api/projects/one2/assets/f1", data=PNG_B).status_code == 409)
check("store once: the account's space still counts every copy", fred.get("/api/projects").get_json()["used"] >= 2 * len(PNG_A))

_r = fred.post("/api/projects/one2/publish", json={"title": "Once", "visibility": "unlisted"})
_ps = _r.get_json()["published"]["id"]
with server.engine.connect() as _cx:
    _prow = _cx.execute(_sql("select data is null, same_as from gameide_published_assets where asset_id = 'f1' and published_id = "
                             "(select id from gameide_published where slug = :s)"), {"s": _ps}).one()
check("store once: publishing copies no bytes", _prow[0] and _prow[1] == _h["id"], _prow)
check("store once: …and the game plays with its file", client().get(f"/api/play/{_ps}/assets/f1").data == PNG_A)
# And from the game that HOLDS the bytes (one1), not only from one whose row already points.
_ps1 = fred.post("/api/projects/one1/publish", json={"title": "Holder", "visibility": "unlisted"}).get_json()["published"]["id"]
with server.engine.connect() as _cx:
    _prow1 = _cx.execute(_sql("select data is null, same_as from gameide_published_assets where asset_id = 'f1' and published_id = "
                              "(select id from gameide_published where slug = :s)"), {"s": _ps1}).one()
check("store once: publishing the game that holds the file points at its row", _prow1[0] and _prow1[1] == _h["id"], _prow1)
check("store once: …and plays with it", client().get(f"/api/play/{_ps1}/assets/f1").data == PNG_A)
_rm = bob.post(f"/api/play/{_ps}/remix").get_json()["slug"]
check("store once: a remix copies no bytes", (lambda r: not r["holds"] and r["same_as"] == _h["id"])(_arow(_rm, "f1")))
check("store once: …and opens with its file", bob.get(f"/api/projects/{_rm}/assets/f1").data == PNG_A)
fred.delete("/api/projects/one2/publish")
check("store once: unpublishing leaves the game's own file", fred.get("/api/projects/one2/assets/f1").data == PNG_A)
import classes as _classes  # noqa: E402
_db = server.SessionLocal()
_src = _db.query(_GP).filter_by(slug="one2").one()
_cp = _classes.copy_project(_db, _src, _db.query(accounts.User).filter_by(email="bob@example.com").one(), "Class copy")
_db.commit()
_cps = _cp.slug
_db.close()
check("store once: a class's copy of a game copies no bytes, even from a copy (straight to the holder)",
      (lambda r: not r["holds"] and r["same_as"] == _h["id"])(_arow(_cps, "f1")))
check("store once: …and opens with its file", bob.get(f"/api/projects/{_cps}/assets/f1").data == PNG_A)

# Packing the rows from before: bytes in every copy, no fingerprints.
for _s in ("old1", "old2", "old3"):
    put(fred, _s, project(_s, "Old " + _s), 0)
_db = server.SessionLocal()
_pid = {p.slug: p.id for p in _db.query(_GP).filter(_GP.slug.in_(["old1", "old2", "old3", "one1"]))}
for _s in ("old1", "old2"):
    _db.add(_GA(project_id=_pid[_s], asset_id="leg", content_type="image/png", data=PNG_C, size=len(PNG_C)))
_db.commit()
_db.close()
# A file uploaded after the new code went up, before packing: it can't match the
# unfingerprinted old rows, so it holds its own bytes; then a copy of it points at it.
fred.put("/api/projects/old3/assets/leg", data=PNG_C)
_db = server.SessionLocal()
_newh = _db.query(_GA).filter_by(project_id=_pid["old3"], asset_id="leg").one().id
_db.add(_GA(project_id=_pid["one1"], asset_id="leg", content_type="image/png", size=len(PNG_C), data=None,
            hash=gamestore.file_hash(PNG_C), same_as=_newh))
_db.commit()
_db.close()
_r2 = fred.post("/api/projects/one1/publish", json={"title": "Pack", "visibility": "unlisted"})
_ps2 = _r2.get_json()["published"]["id"]
with server.engine.begin() as _cx:  # a published copy from before, with its own bytes
    _cx.execute(_sql("insert into gameide_published_assets (published_id, asset_id, content_type, data, size) "
                     "select id, 'oldpub', 'image/png', :d, :n from gameide_published where slug = :s"),
                {"d": PNG_C, "n": len(PNG_C), "s": _ps2})
    _cx.execute(_sql("insert into gameide_published_assets (published_id, asset_id, content_type, data, size) "
                     "select id, 'lonely', 'image/png', :d, :n from gameide_published where slug = :s"),
                {"d": PNG_D, "n": len(PNG_D), "s": _ps2})
_mid = {"batches": 0, "broken": []}


def _readable(*_):
    """Between batches: every row holds its bytes or points at a row that does."""
    _mid["batches"] += 1
    with server.engine.connect() as _c:
        for _t in ("gameide_assets", "gameide_published_assets"):
            _bad = _c.execute(_sql(f"select count(*) from {_t} x left join gameide_assets h on h.id = x.same_as "
                                   "where (x.data is null) = (x.same_as is null) "
                                   "or (x.same_as is not null and (h.data is null or h.id is null))")).scalar()
            if _bad:
                _mid["broken"].append((_mid["batches"], _t, _bad))


_out = gamestore.pack_assets(server.engine, between=_readable, size=1)
check("pack: it works a batch at a time (here one row a batch)", _mid["batches"] >= 4, _mid)
check("pack: after every batch, every file can still be read", not _mid["broken"], _mid["broken"])
_o1, _o2, _o3, _oc = _arow("old1", "leg"), _arow("old2", "leg"), _arow("old3", "leg"), _arow("one1", "leg")
check("pack: the lowest old row keeps the bytes", _o1["holds"] and _o1["hash"] == gamestore.file_hash(PNG_C), _o1)
check("pack: the other old copy points at it", not _o2["holds"] and _o2["same_as"] == _o1["id"], _o2)
check("pack: a holder made before packing points at it too", not _o3["holds"] and _o3["same_as"] == _o1["id"], _o3)
check("pack: …and its copy is pointed straight at the holder, never at a pointer", _oc["same_as"] == _o1["id"], _oc)
with server.engine.connect() as _cx:
    _pp = dict(_cx.execute(_sql("select asset_id, same_as from gameide_published_assets where asset_id in ('oldpub', 'lonely')")).all())
check("pack: an old published copy points at the game's row", _pp.get("oldpub") == _o1["id"], _pp)
check("pack: a published file no game has keeps its own bytes", _pp.get("lonely") is None, _pp)
check("pack: every row holds its bytes or points, never both or neither", _invariant() == 0, _invariant())
check("pack: every copy still opens whole", all(fred.get(f"/api/projects/{_s}/assets/leg").data == PNG_C for _s in ("old1", "old2", "old3", "one1"))
      and client().get(f"/api/play/{_ps2}/assets/oldpub").data == PNG_C and client().get(f"/api/play/{_ps2}/assets/lonely").data == PNG_D)
check("pack: running it again does nothing", gamestore.pack_assets(server.engine) == {"assets": 0, "published": 0})
_refused = False
try:
    with server.engine.begin() as _cx:
        _cx.execute(_sql("delete from gameide_assets where id = :i"), {"i": _o1["id"]})
except Exception:  # the foreign key: IntegrityError
    _refused = True
check("pack: a holder can't be deleted while pointed at (the foreign key)", _refused and _arow("old1", "leg")["holds"])

# Clearing out long-deleted games' files: only what nothing needs.
_long, _soon = gamestore.now() - _td(days=40), gamestore.now() - _td(days=5)
_files = {"del1": b"1", "del2": b"2", "del3": b"3", "del4": b"4"}
for _s, _n in _files.items():
    put(fred, _s, project(_s, "Deleted " + _s), 0)
    fred.put(f"/api/projects/{_s}/assets/x", data=PNG + b"\x00del" + _n * 60)
put(fred, "liv1", project("liv1", "Alive"), 0)
fred.put("/api/projects/liv1/assets/x", data=PNG + b"\x00del" + b"2" * 60)   # the same file as del2's
_db = server.SessionLocal()
for _s in _files:
    _db.query(_GP).filter_by(slug=_s).one().deleted_at = _soon if _s == "del3" else _long
_db.add(gamestore.GameVersion(project_id=_db.query(_GP).filter_by(slug="del4").one().id, version=1, kind="turned-in", data="{}"))
_db.commit()
_db.close()
_dry = gamestore.deleted_game_files(server.engine, delete=False)
with server.engine.connect() as _cx:
    _still = _cx.execute(_sql("select count(*) from gameide_assets a join gameide_projects p on p.id = a.project_id "
                              "where p.slug = 'del1'")).scalar()
check("clear out: counting deletes nothing", _still == 1, _still)
_kept = []
_mid = {"batches": 0, "broken": []}
_done = gamestore.deleted_game_files(server.engine, delete=True, before_delete=lambda c, ids: _kept.extend(ids),
                                     between=_readable, size=1)
check("clear out: deleting goes a batch at a time, every file readable after each", _mid["batches"] == _done["rows"] and not _mid["broken"], _mid)
check("clear out: the count was what deleting freed", _dry == _done and _done["rows"] >= 1, (_dry, _done))
with server.engine.connect() as _cx:
    _left = {s for (s,) in _cx.execute(_sql("select p.slug from gameide_assets a join gameide_projects p on p.id = a.project_id "
                                            "where p.slug like 'del%'")).all()}
check("clear out: a game deleted long ago loses its files", "del1" not in _left, _left)
check("clear out: …but not a file another game points at", "del2" in _left, _left)
check("clear out: …nor a game deleted only days ago", "del3" in _left, _left)
check("clear out: …nor a game with a turned-in version", "del4" in _left, _left)
check("clear out: the tool is shown every row before it goes (its backup)", len(_kept) == _done["rows"], (_kept, _done))
check("clear out: the live game still opens with the shared file", fred.get("/api/projects/liv1/assets/x").data == PNG + b"\x00del" + b"2" * 60)
check("clear out: the rows still hold or point", _invariant() == 0)

print()
if failures:
    print(f"FAILED: {len(failures)} — " + "; ".join(failures))
    sys.exit(1)
print("all server checks ok")
