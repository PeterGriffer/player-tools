import pytest
from PIL import Image

from models import Track
from validator import validate_all, validate_track


def _codes(errors):
    return [e.error_code for e in errors]


def test_missing_mp3(tmp_path):
    track = Track(file_name="t", mp3_path=str(tmp_path / "nope.mp3"),
                  bmp_path=str(tmp_path / "t.bmp"),
                  title="T", artist="A", duration_sec=100)
    assert "MISSING_MP3" in _codes(validate_track(track, set()))


def test_missing_bmp(tmp_path):
    track = Track(file_name="t", mp3_path=str(tmp_path / "t.mp3"),
                  bmp_path=None, title="T", artist="A", duration_sec=100)
    assert "MISSING_BMP" in _codes(validate_track(track, set()))


@pytest.mark.parametrize("title", ["", " ", "   "])
def test_empty_title(tmp_path, title):
    track = Track(file_name="t", mp3_path=str(tmp_path / "t.mp3"),
                  bmp_path=str(tmp_path / "t.bmp"),
                  title=title, artist="A", duration_sec=100)
    assert "EMPTY_TITLE" in _codes(validate_track(track, set()))


@pytest.mark.parametrize("duration", [0, -1])
def test_bad_duration(tmp_path, duration):
    track = Track(file_name="t", mp3_path=str(tmp_path / "t.mp3"),
                  bmp_path=str(tmp_path / "t.bmp"),
                  title="T", artist="A", duration_sec=duration)
    assert "BAD_DURATION" in _codes(validate_track(track, set()))


def test_duplicate_name(tmp_path):
    seen = {"track1"}
    track = Track(file_name="track1", mp3_path=str(tmp_path / "track1.mp3"),
                  bmp_path=str(tmp_path / "track1.bmp"),
                  title="T", artist="A", duration_sec=100)
    assert "DUPLICATE_NAME" in _codes(validate_track(track, seen))


def test_bad_bmp_size(tmp_path):
    mp3 = tmp_path / "t.mp3"
    mp3.write_bytes(b"\x00" * 1024)
    bmp = tmp_path / "t.bmp"
    Image.new("RGB", (64, 64)).save(bmp, format="BMP")
    track = Track(file_name="t", mp3_path=str(mp3),
                  bmp_path=str(bmp), title="T", artist="A", duration_sec=100)
    assert "BAD_BMP_SIZE" in _codes(validate_track(track, set()))


def test_valid_track(sample_track):
    assert validate_track(sample_track, set()) == []


def test_validate_all_accumulates(sample_track, tmp_path):
    bad = Track(file_name="bad", mp3_path=str(tmp_path / "bad.mp3"),
                bmp_path=None, title="", artist="", duration_sec=0)
    errors = validate_all([sample_track, bad])
    codes = _codes(errors)
    assert "MISSING_MP3" in codes
    assert "EMPTY_TITLE" in codes
    assert "EMPTY_ARTIST" in codes