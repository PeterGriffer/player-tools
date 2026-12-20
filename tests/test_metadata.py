import pytest
from models import Track
from metadata import extract_metadata, load_csv_map, _parse_filename


def test_parse_filename_with_separator():
    title, artist = _parse_filename("Artist - Title")
    assert title == "Title"
    assert artist == "Artist"


def test_parse_filename_without_separator():
    title, artist = _parse_filename("track1")
    assert title == "track1"
    assert artist == "Unknown"


def test_csv_fallback(tmp_path, monkeypatch):
    mp3 = tmp_path / "track1.mp3"
    mp3.write_bytes(b"\x00" * 1024)
    csv_map = {"track1": ("CSV Title", "CSV Artist")}
    track = Track(file_name="track1", mp3_path=str(mp3), bmp_path=None)
    extract_metadata(track, csv_map)
    assert track.title == "CSV Title"
    assert track.artist == "CSV Artist"
    assert track.metadata_source == "csv"


def test_filename_fallback(tmp_path):
    mp3 = tmp_path / "track1.mp3"
    mp3.write_bytes(b"\x00" * 1024)
    track = Track(file_name="track1", mp3_path=str(mp3), bmp_path=None)
    extract_metadata(track, {})
    assert track.title == "track1"
    assert track.artist == "Unknown"
    assert track.metadata_source == "filename"


def test_load_csv_map(tmp_path):
    csv = tmp_path / "metadata.csv"
    csv.write_text("track1;Title;Artist\n", encoding="utf-8")
    result = load_csv_map(str(csv))
    assert result["track1"] == ("Title", "Artist")


def test_bad_duration_when_file_broken(tmp_path):
    mp3 = tmp_path / "track1.mp3"
    mp3.write_bytes(b"not an mp3")
    track = Track(file_name="track1", mp3_path=str(mp3), bmp_path=None)
    errors = extract_metadata(track, {})
    assert any(e.error_code == "BAD_DURATION" for e in errors)