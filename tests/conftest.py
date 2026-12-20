import os
import struct
import pytest
from PIL import Image

from models import Track


import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


@pytest.fixture
def sample_track(tmp_path):
    """Трек с существующими MP3 и BMP (минимальные файлы)."""
    mp3 = tmp_path / "track1.mp3"
    mp3.write_bytes(b"\x00" * 1024)  # заглушка MP3
    bmp = tmp_path / "track1.bmp"
    Image.new("RGB", (128, 128), (10, 20, 30)).save(bmp, format="BMP")
    return Track(
        file_name="track1",
        mp3_path=str(mp3),
        bmp_path=str(bmp),
        title="Test Title",
        artist="Test Artist",
        duration_sec=100,
        metadata_source="filename",
    )


@pytest.fixture
def source_folder(tmp_path):
    """Исходная папка с двумя треками и metadata.csv."""
    folder = tmp_path / "source"
    folder.mkdir()
    for name in ("track1", "track2"):
        (folder / f"{name}.mp3").write_bytes(b"\x00" * 1024)
        Image.new("RGB", (128, 128), (10, 20, 30)).save(
            folder / f"{name}.bmp", format="BMP")
    (folder / "metadata.csv").write_text(
        "track1;Title One;Artist One\ntrack2;Title Two;Artist Two\n",
        encoding="utf-8")
    return str(folder)