import os
from models import Track
from writer import write_cartridge


def test_write_structure(tmp_path, sample_track):
    sd = tmp_path / "sd"
    sd.mkdir()
    bmp_paths = {"track1": sample_track.bmp_path}
    result = write_cartridge(str(sd), [sample_track],
                             ["T|A|100|track1"], bmp_paths)
    music = sd / "music"
    assert music.is_dir()
    assert (music / "playlist.txt").is_file()
    assert (music / "track1.mp3").is_file()
    assert (music / "track1.bmp").is_file()
    assert (music / "playlist.txt").read_text(encoding="utf-8").strip() == "T|A|100|track1"
    assert result.status == "ok"