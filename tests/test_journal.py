import sqlite3

from journal import init_db, log_to_journal
from models import BuildResult, CoverResult, ValidationError


def test_log_creates_records(tmp_path, sample_track):
    db = tmp_path / "journal.db"
    init_db(str(db))
    result = BuildResult(
        tracks=[sample_track],
        covers={"track1": CoverResult(bmp_path="x.bmp", bmp_size=10, checksum="abc")},
        playlist_lines=["T|A|100|track1"],
        errors=[ValidationError("track1", "EMPTY_ARTIST", "msg")],
        status="error",
    )
    cid = log_to_journal(str(db), result, "/src", "2026-12-01T10:00:00")
    conn = sqlite3.connect(str(db))
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM cartridges WHERE id = ?", (cid,))
    assert cur.fetchone()[0] == 1
    cur.execute("SELECT COUNT(*) FROM tracks WHERE cartridge_id = ?", (cid,))
    assert cur.fetchone()[0] == 1
    cur.execute("SELECT COUNT(*) FROM validation_errors WHERE cartridge_id = ?", (cid,))
    assert cur.fetchone()[0] == 1
    conn.close()