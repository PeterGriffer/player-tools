import os

from models import Track


class SourceNotFoundError(Exception):
    pass


IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp")

def scan_source(folder: str, recursive: bool = False) -> list[Track]:
    if not os.path.isdir(folder):
        raise SourceNotFoundError(f"Папка не найдена: {folder}")

    mp3_files = []
    if recursive:
        for root, _, files in os.walk(folder):
            for f in files:
                if f.lower().endswith(".mp3"):
                    mp3_files.append(os.path.join(root, f))
    else:
        for f in os.listdir(folder):
            full = os.path.join(folder, f)
            if os.path.isfile(full) and f.lower().endswith(".mp3"):
                mp3_files.append(full)

    image_map = {}
    for f in os.listdir(folder):
        name, ext = os.path.splitext(f)
        if ext.lower() in IMAGE_EXTENSIONS:
            image_map[name] = os.path.join(folder, f)

    tracks = []
    for mp3_path in mp3_files:
        file_name = os.path.splitext(os.path.basename(mp3_path))[0]
        bmp_path = image_map.get(file_name)
        tracks.append(Track(file_name=file_name, mp3_path=mp3_path, bmp_path=bmp_path))

    tracks.sort(key=lambda t: t.file_name)
    return tracks