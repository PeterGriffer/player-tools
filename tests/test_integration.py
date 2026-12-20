from cli import build_cartridge


def test_build_cartridge_end_to_end(source_folder, tmp_path):
    sd = tmp_path / "sd"
    sd.mkdir()
    db = tmp_path / "journal.db"
    result = build_cartridge(source_folder, str(sd), str(db),
                             csv_path=str(tmp_path / "source" / "metadata.csv"))
    assert result.status == "ok"
    assert (sd / "music" / "playlist.txt").is_file()
    assert (sd / "music" / "track1.mp3").is_file()
    assert (sd / "music" / "track1.bmp").is_file()
    text = (sd / "music" / "playlist.txt").read_text(encoding="utf-8")
    assert "Title One|Artist One|" in text