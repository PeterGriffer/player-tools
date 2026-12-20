import csv
import os

from mutagen import MutagenError

from models import Track, ValidationError

try:
    from mutagen.id3 import ID3
    from mutagen.mp3 import MP3
    MUTAGEN_AVAILABLE = True
except ImportError:
    MUTAGEN_AVAILABLE = False


PLACEHOLDER_VALUES = {"unknown", "track", "без названия", "unknown artist", ""}


def load_csv_map(csv_path: str) -> dict:
    """Читает metadata.csv: file_name;title;artist"""
    result = {}
    if not os.path.isfile(csv_path):
        return result
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.reader(f, delimiter=";")
        for row in reader:
            if len(row) < 3:
                continue
            file_name, title, artist = row[0].strip(), row[1].strip(), row[2].strip()
            if file_name:
                result[file_name] = (title, artist)
    return result


def _is_placeholder(value: str) -> bool:
    return value.strip().lower() in PLACEHOLDER_VALUES


def _parse_filename(file_name: str) -> tuple[str, str]:
    """Пытается разобрать 'Исполнитель - Название'."""
    if " - " in file_name:
        artist, title = file_name.split(" - ", 1)
        artist, title = artist.strip(), title.strip()
        if artist and title:
            return title, artist
    return file_name, "Unknown"


def extract_metadata(track: Track, csv_map: dict | None = None) -> list[ValidationError]:
    """Заполняет track.title, track.artist, track.duration_sec, track.metadata_source.
    Возвращает список ошибок (пустой — успех)."""
    errors = []
    csv_map = csv_map or {}

    # 1. ID3
    title = artist = ""
    if MUTAGEN_AVAILABLE:
        try:
            tags = ID3(track.mp3_path)
            title = str(tags.get("TIT2", "")).strip()
            artist = str(tags.get("TPE1", "")).strip()
        except (MutagenError, OSError, KeyError, ValueError):
            title = artist = ""

    if title and artist and not _is_placeholder(title) and not _is_placeholder(artist):
        track.title, track.artist = title, artist
        track.metadata_source = "id3"
    elif track.file_name in csv_map:
        # 2. CSV
        track.title, track.artist = csv_map[track.file_name]
        track.metadata_source = "csv"
    else:
        # 3. Имя файла
        track.title, track.artist = _parse_filename(track.file_name)
        track.metadata_source = "filename"

    # Длительность — всегда автоматически
    if MUTAGEN_AVAILABLE:
        try:
            audio = MP3(track.mp3_path)
            track.duration_sec = round(audio.info.length)
        except (MutagenError, OSError, ValueError):
            track.duration_sec = 0
            errors.append(ValidationError(
                track.file_name, "BAD_DURATION", "Не удалось вычислить длительность"))
    else:
        track.duration_sec = 0
        errors.append(ValidationError(
            track.file_name, "BAD_DURATION", "mutagen не установлен"))

    return errors