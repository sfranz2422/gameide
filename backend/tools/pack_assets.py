"""Store each game file once, and clear out the files of long-deleted games.

    backend/.venv/bin/python backend/tools/pack_assets.py --disk-gb 2
    backend/.venv/bin/python backend/tools/pack_assets.py --disk-gb 2 --delete-old-games
    backend/.venv/bin/python backend/tools/pack_assets.py --disk-gb 2 --vacuum

--disk-gb is the database's storage as Render's dashboard shows it. The tool
stops by itself before the database passes STOP_AT of it, and refuses any
step it can't fit. Render's disk also holds Postgres's log (WAL), which no
query here can see, hence the margin.

Run it against the real database AFTER the code that reads pointers
(gamestore.GameAsset, 2026-12-31) is deployed: this refuses to run without
its columns. Copy the External Database URL from Render first; it is read
from the clipboard (or DATABASE_URL), so the password is never on a command
line.

Why batches (2026-12-31): the first version changed every row in one
transaction, Postgres kept every old row and logged every new one until the
end, and Render's disk filled up mid-way and took the database down until
its storage was raised. Now everything is decided by reading first, then
done a few hundred rows at a time, each batch saved on its own, with a plain
VACUUM every few batches so the space they free is reused. Stopping at any
point (Ctrl-C, a dropped connection, the size check) leaves every game
working, and running it again carries on.

  (no flags)          packs: every copy of a file gives up its bytes and points
                      at the one row that keeps them; nothing a student sees
                      changes. Then counts what --delete-old-games would free,
                      and whose games those are. Deletes nothing.
  --delete-old-games  deletes the files of games deleted from My Games more than
                      30 days ago that nothing needs (gamestore.
                      deleted_game_files), after copying each one to
                      ~/Desktop/gameide_deleted_files.sqlite.
  --vacuum            VACUUM FULL on the two asset tables, published first: the
                      only thing that gives space back to the disk, so Render's
                      storage figure moves. It rewrites each table, so it needs
                      room for the new copy and its log; checked first. Locks
                      those tables while it runs: only when no class is on GameIDE.
"""
import os
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(line_buffering=True)   # progress shows as it happens, even through a pipe

BACKUP = Path.home() / "Desktop" / "gameide_deleted_files.sqlite"
STOP_AT = 0.80          # of the disk, by pg_database_size (WAL is extra and unseen)
VACUUM_EVERY = 4        # batches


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
    argv = sys.argv[1:]
    disk = None
    if "--disk-gb" in argv:
        k = argv.index("--disk-gb")
        try:
            disk = float(argv[k + 1]) * 1e9
        except (IndexError, ValueError):
            sys.exit("--disk-gb needs a number: the storage Render's dashboard shows, in GB.")
        del argv[k:k + 2]
    if disk is None:
        sys.exit("Say how big the database's disk is: --disk-gb N (Render's dashboard → the database → Storage).")
    args = set(argv)
    unknown = args - {"--delete-old-games", "--vacuum"}
    if unknown:
        sys.exit("Unknown: " + ", ".join(sorted(unknown)))
    from sqlalchemy import create_engine, inspect, text
    import gamestore

    engine = create_engine(url(), pool_pre_ping=True, connect_args={
        "connect_timeout": 20, "keepalives": 1, "keepalives_idle": 30, "keepalives_interval": 10})
    for t in ("gameide_assets", "gameide_published_assets"):
        if "same_as" not in {c["name"] for c in inspect(engine).get_columns(t)}:
            sys.exit(f"{t} has no same_as column yet: deploy GameIDE's new code first (it adds them as it starts).")

    def db_size():
        with engine.connect() as c:
            return c.execute(text("select pg_database_size(current_database())")).scalar()

    limit = disk * STOP_AT

    def sizes(label):
        with engine.connect() as c:
            a = c.execute(text("select pg_total_relation_size('gameide_assets')")).scalar()
            p = c.execute(text("select pg_total_relation_size('gameide_published_assets')")).scalar()
        print(f"{label}: database {mb(db_size())} of a {mb(disk)} disk (stops at {mb(limit)}); "
              f"gameide_assets {mb(a)}; gameide_published_assets {mb(p)}")

    sizes("Before")
    if db_size() > limit:
        sys.exit("STOPPED before starting: the database is already past the safe share of the disk.")

    counter = {"n": 0}

    def between(table, done, total):
        """After each saved batch: now and then a plain VACUUM, so the next
        batches reuse what these freed; always the size check."""
        counter["n"] += 1
        if counter["n"] % VACUUM_EVERY == 0 or done == total:
            with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as c:
                c.execute(text(f"VACUUM {table}"))
        size = db_size()
        if counter["n"] % 10 == 0 or done == total:
            print(f"  {table}: {done} of {total} rows; database {mb(size)}")
        if size > limit:
            sys.exit(f"STOPPED safely at {done} of {total} rows of {table}: the database is {mb(size)}, past "
                     f"{mb(limit)}. Every batch saved so far is fine and every game still opens. Wait a few "
                     "minutes (Postgres recycles its log) and run the same command again: it carries on.")
        time.sleep(0.3)

    print("Packing (reading every file's fingerprint first: a minute or two)…")
    out = gamestore.pack_assets(engine, between=between)
    print(f"Packed: {out['assets']} game files and {out['published']} published files now point at one copy.")
    with engine.connect() as c:
        held = c.execute(text("select count(*), coalesce(sum(size),0) from gameide_assets where data is not null")).one()
        bad = sum(c.execute(text(f"select count(*) from {t} where (data is null) = (same_as is null)")).scalar()
                  for t in ("gameide_assets", "gameide_published_assets"))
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

        gone = gamestore.deleted_game_files(engine, delete=True, before_delete=before_delete, between=between)
        keep.close()
        print(f"Deleted {gone['rows']} files of long-deleted games ({mb(gone['bytes'])}); a copy is in {BACKUP}.")
    else:
        would = gamestore.deleted_game_files(engine, delete=False)
        print(f"Deleting long-deleted games' files would free {mb(would['bytes'])} ({would['rows']} rows). "
              "Nothing deleted: run again with --delete-old-games to do it.")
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
        for t in ("gameide_published_assets", "gameide_assets"):
            with engine.connect() as c:
                kept = c.execute(text(f"select coalesce(sum(size), 0) from {t} where data is not null")).scalar()
            need = 2 * kept + 50e6        # the new copy, and the log of writing it
            now = db_size()
            if now + need > limit:
                sys.exit(f"STOPPED before VACUUM FULL {t}: it needs about {mb(need)} free and the database is {mb(now)} "
                         f"of a safe {mb(limit)}. Nothing was changed by this step.")
            print(f"VACUUM FULL {t} (needs about {mb(need)})…")
            with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as c:
                c.execute(text(f"VACUUM FULL {t}"))
            print(f"  done: database {mb(db_size())}")
    sizes("After")


if __name__ == "__main__":
    main()
