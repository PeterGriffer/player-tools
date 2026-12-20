import pytest

from scanner import SourceNotFoundError, scan_source


def test_source_not_found(tmp_path):
    with pytest.raises(SourceNotFoundError):
        scan_source(str(tmp_path / "nope"))


def test_scan_finds_mp3_and_bmp(source_folder):
    tracks = scan_source(source_folder)
    assert len(tracks) == 2
    assert all(t.bmp_path for t in tracks)


def test_scan_sorted(source_folder):
    tracks = scan_source(source_folder)
    assert [t.file_name for t in tracks] == ["track1", "track2"]


def test_scan_missing_bmp(tmp_path):
    (tmp_path / "track1.mp3").write_bytes(b"\x00" * 1024)
    tracks = scan_source(str(tmp_path))
    assert tracks[0].bmp_path is None