import os

from PIL import Image, UnidentifiedImageError

from models import Track, ValidationError


def validate_track(track: Track, seen_names: set) -> list[ValidationError]:
    errors = []
    
    if not track.bmp_path or not os.path.isfile(track.bmp_path):
        errors.append(ValidationError(track.file_name, "MISSING_BMP", "Обложка не найдена"))
        
    if not track.mp3_path or not os.path.isfile(track.mp3_path):
        errors.append(ValidationError(track.file_name, "MISSING_MP3", "MP3-файл не найден"))

    if track.bmp_path and os.path.isfile(track.bmp_path):
        try:
            with Image.open(track.bmp_path) as img:
                img.verify()
        except (OSError, UnidentifiedImageError):
            errors.append(ValidationError(
                track.file_name, "BAD_BMP_SIZE", "Не удалось открыть изображение"))

    if not track.title or not track.title.strip():
        errors.append(ValidationError(track.file_name, "EMPTY_TITLE", "Название не заполнено"))

    if not track.artist or not track.artist.strip():
        errors.append(ValidationError(track.file_name, "EMPTY_ARTIST", "Исполнитель не заполнен"))

    if track.duration_sec <= 0:
        errors.append(ValidationError(track.file_name, "BAD_DURATION", "Некорректная длительность"))

    if track.file_name in seen_names:
        errors.append(ValidationError(track.file_name, "DUPLICATE_NAME", "Дубликат имени файла"))
    else:
        seen_names.add(track.file_name)

    return errors


def validate_all(tracks: list[Track]) -> list[ValidationError]:
    seen = set()
    all_errors = []
    for t in tracks:
        all_errors.extend(validate_track(t, seen))
    return all_errors