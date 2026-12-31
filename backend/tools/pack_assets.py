"""Store each game file once, and clear out the files of long-deleted games.

    backend/.venv/bin/python backend/tools/pack_assets.py              # pack, and count what deleting would free
    backend/.venv/bin/python backend/tools/pack_assets.py --delete-old-games --vacuum

Run it against the real database AFTER the code that reads pointers
(gamestore.GameAsset, 2026-12-31) is deployed: create_all adds the hash and
same_as columns at start-up, and this refuses to run without them.

Copy the database's External Database URL from Render first; it is read from
the clipboard (or DATABASE_URL), so the password is never on a command line.

  pack                every copy of a file gives up its bytes and points at
                      the one row that keeps them. Nothing a student sees
                      changes. Safe to run again.
  --delete-old-games  deletes the files of games deleted from My Games more
                      than 30 days ago that nothing needs (gamestore.
                      deleted_game_files says what "needs" means). PERMANENT
                      in the database, so a copy of every file deleted is
                      written first to ~/Desktop/gameide_deleted_files.sqlite.
  --vacuum            VACUUM FULL on the two asset tables. Postgres never
                      hands space back by itself: until this runs, Render's
                      storage figure doesn't move. It locks those tables
                      while it runs (a minute or two): run it when no class
                      is using GameIDE.
"""
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

BACKUP = Path.home() / "Desktop" / "gameide_deleted_files.sqlite"


def url():
    u = os.environ.get("DATABASE_URL", "").strip()
    if not u:
        u = subprocess.run(["pbpaste"], capture_output=True, text=True).stdout.strip()
    if not u.startswith(("postgres://", "postgresql://")):
        sys.exit("Copy the External Database URL from Render first (it starts postgresql://).")
    return "postgresql://" + u.split("://", 1)[1]


def mb(n):
    return "%.1f MB" % (float(n or 0) / 1e6)


def main():
    args = set(sys.argv[1:])
    unknown = args - {"--delete-old-games", "--vacuum"}
    if unknown:
        sys.exit("Unknown: " + ", ".join(sorted(unknown)))
    from sqlalchemy import create_engine, inspect, text
    import gamestore

    engine = create_engine(url(), connect_args={"connect_timeout": 20})
    for t in ("gameide_assets", "gameide_published_assets"):
        if "same_as" not in {c["name"] for c in inspect(engine).get_columns(t)}:
            sys.exit(f"{t} has no same_as column yet: deploy GameIDE's new code first (it adds them as it starts).")

    def sizes(label):
        with engine.connect() as c:
            db = c.execute(text("select pg_database_size(current_database())")).scalar()
            a = c.execute(text("select pg_total_relation_size('gameide_assets')")).scalar()
            p = c.execute(text("select pg_total_relation_size('gameide_published_assets')")).scalar()
        print(f"{label}: database {mb(db)}; gameide_assets {mb(a)}; gameide_published_assets {mb(p)}")

    sizes("Before")
    out = gamestore.pack_assets(engine)
    print(f"Packed: {out['assets']} game files and {out['published']} published files now point at one copy.")
    with engine.connect() as c:
        held = c.execute(text("select count(*), coalesce(sum(size),0) from gameide_assets where data is not null")).one()
        bad = c.execute(text("select count(*) from gameide_assets where (data is null) = (same_as is null)")).scalar()
        bad += c.execute(text("select count(*) from gameide_published_assets where (data is null) = (same_as is null)")).scalar()
    print(f"Files kept once: {held[0]}, {mb(held[1])}.")
    if bad:
        sys.exit(f"STOPPED: {bad} rows have both bytes and a pointer, or neither. Nothing more was done.")

    if "--delete-old-games" in args:
        keep = sqlite3.connect(BACKUP)
        keep.execute("create table if not exists files (id integer primary key, project text, asset_id text, "
                     "content_type text, data blob)")

        def before_delete(conn, ids):
            rows = conn.execute(text(
                "select a.id, p.slug, a.asset_id, a.content_type, a.data from gameide_assets a "
                "join gameide_projects p on p.id = a.project_id where a.id in (%s)" % ",".join(map(str, ids)))).all()
            keep.executemany("insert or replace into files values (?, ?, ?, ?, ?)",
                             [(r[0], r[1], r[2], r[3], bytes(r[4]) if r[4] is not None else None) for r in rows])
            keep.commit()

        gone = gamestore.deleted_game_files(engine, delete=True, before_delete=before_delete)
        keep.close()
        print(f"Deleted {gone['rows']} files of long-deleted games ({mb(gone['bytes'])}); a copy is in {BACKUP}.")
    else:
        would = gamestore.deleted_game_files(engine, delete=False)
        print(f"Deleting long-deleted games' files would free {mb(would['bytes'])} ({would['rows']} rows). "
              "Nothing deleted: run again with --delete-old-games to do it.")
        # Whose games those are, before anyone decides: the same rules as
        # deleted_game_files, by game, without the file-by-file pointer check.
        with engine.connect() as c:
            owners = c.execute(text(
                "select u.email, count(distinct p.id), max(p.deleted_at) from gameide_projects p join users u on u.id = p.owner_id "
                "where p.deleted_at < now() - interval '30 days' "
                "and p.id not in (select starter_id from gameide_assignment_games) "
                "and p.id not in (select project_id from gameide_assignment_work) "
                "and p.id not in (select project_id from gameide_versions where kind in ('turned-in', 'graded')) "
                "and exists (select 1 from gameide_assets a where a.project_id = p.id) "
                "group by u.email order by 2 desc")).all()
        print("  Their games, by owner:")
        for email, n, last in owners:
            print(f"    {email:36} {n:4} games, the latest deleted {last:%Y-%m-%d}")

    if "--vacuum" in args:
        with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as c:
            for t in ("gameide_published_assets", "gameide_assets"):
                print(f"VACUUM FULL {t}…", flush=True)
                c.execute(text(f"VACUUM FULL {t}"))
    sizes("After")


if __name__ == "__main__":
    main()
