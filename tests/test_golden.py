import os
from pathlib import Path
from cli import build_cartridge

GOLDEN_DIR = Path(__file__).parent / "golden"


def test_golden_playlist(source_folder, tmp_path):
    sd = tmp_path / "sd"
    sd.mkdir()
    db = tmp_path / "journal.db"
    build_cartridge(source_folder, str(sd), str(db),
                    csv_path=str(tmp_path / "source" / "metadata.csv"))
    actual = (sd / "music" / "playlist.txt").read_text(encoding="utf-8")
    expected = (GOLDEN_DIR / "playlist.txt").read_text(encoding="utf-8")
    assert actual == expected


def test_golden_bmp_bytes(source_folder, tmp_path):
    sd = tmp_path / "sd"
    sd.mkdir()
    db = tmp_path / "journal.db"
    build_cartridge(source_folder, str(sd), str(db),
                    csv_path=str(tmp_path / "source" / "metadata.csv"))
    actual = (sd / "music" / "track1.bmp").read_bytes()
    expected = (GOLDEN_DIR / "track1.bmp").read_bytes()
    assert actual == expected