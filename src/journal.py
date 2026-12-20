import sqlite3

from models import BuildResult

SCHEMA = """
CREATE TABLE IF NOT EXISTS cartridges (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    track_count INTEGER NOT NULL CHECK (track_count >= 0),
    status TEXT NOT NULL CHECK (status IN ('ok','error')),
    source_path TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS tracks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cartridge_id INTEGER NOT NULL REFERENCES cartridges(id),
    title TEXT NOT NULL,
    artist TEXT NOT NULL,
    duration_sec INTEGER NOT NULL CHECK (duration_sec > 0),
    file_name TEXT NOT NULL,
    mp3_path TEXT NOT NULL,
    bmp_path TEXT,
    metadata_source TEXT NOT NULL CHECK (metadata_source IN ('id3','csv','filename')),
    UNIQUE (cartridge_id, file_name)
);
CREATE TABLE IF NOT EXISTS covers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    track_id INTEGER NOT NULL UNIQUE REFERENCES tracks(id),
    source_path TEXT NOT NULL,
    bmp_width INTEGER NOT NULL CHECK (bmp_width = 128),
    bmp_height INTEGER NOT NULL CHECK (bmp_height = 128),
    bmp_size INTEGER NOT NULL,
    checksum TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS playlist_lines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cartridge_id INTEGER NOT NULL REFERENCES cartridges(id),
    track_id INTEGER NOT NULL REFERENCES tracks(id),
    line_text TEXT NOT NULL,
    line_order INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS validation_errors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cartridge_id INTEGER NOT NULL REFERENCES cartridges(id),
    file_name TEXT NOT NULL,
    error_code TEXT NOT NULL,
    message TEXT NOT NULL
);
"""


def init_db(db_path: str) -> None:
    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA)
    conn.commit()
    conn.close()


def log_to_journal(db_path: str, result: BuildResult,
                   source_path: str, created_at: str) -> int:
    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA)
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO cartridges (created_at, track_count, status, source_path) "
        "VALUES (?, ?, ?, ?)",
        (created_at, len(result.tracks), result.status, source_path))
    cartridge_id = cur.lastrowid

    track_ids = {}
    for t in result.tracks:
        if t.duration_sec <= 0:
            continue
        cur.execute(
            "INSERT INTO tracks (cartridge_id, title, artist, duration_sec, "
            "file_name, mp3_path, bmp_path, metadata_source) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (cartridge_id, t.title, t.artist, t.duration_sec,
            t.file_name, t.mp3_path, t.bmp_path, t.metadata_source))
        track_ids[t.file_name] = cur.lastrowid

    for file_name, cover in result.covers.items():
        tid = track_ids.get(file_name)
        if tid is None:
            continue
        cur.execute(
            "INSERT INTO covers (track_id, source_path, bmp_width, bmp_height, "
            "bmp_size, checksum) VALUES (?, ?, ?, ?, ?, ?)",
            (tid, cover.bmp_path, 128, 128, cover.bmp_size, cover.checksum))

    for order, line in enumerate(result.playlist_lines):
        # последняя часть строки — file_name
        file_name = line.rsplit("|", 1)[-1]
        tid = track_ids.get(file_name)
        if tid is None:
            continue
        cur.execute(
            "INSERT INTO playlist_lines (cartridge_id, track_id, line_text, line_order) "
            "VALUES (?, ?, ?, ?)",
            (cartridge_id, tid, line, order))

    for err in result.errors:
        cur.execute(
            "INSERT INTO validation_errors (cartridge_id, file_name, error_code, message) "
            "VALUES (?, ?, ?, ?)",
            (cartridge_id, err.file_name, err.error_code, err.message))

    conn.commit()
    conn.close()
    return cartridge_id