import os
import shutil

from models import Track, WriteResult


def write_cartridge(sd_path: str, tracks: list[Track],
                    lines: list[str], bmp_paths: dict) -> WriteResult:
    music_dir = os.path.join(sd_path, "music")
    os.makedirs(music_dir, exist_ok=True)

    written = []
    for t in tracks:
        dst_mp3 = os.path.join(music_dir, os.path.basename(t.mp3_path))
        shutil.copy2(t.mp3_path, dst_mp3)
        written.append(dst_mp3)

    for file_name, bmp_path in bmp_paths.items():
        dst_bmp = os.path.join(music_dir, f"{file_name}.bmp")
        shutil.copy2(bmp_path, dst_bmp)
        written.append(dst_bmp)

    playlist_path = os.path.join(music_dir, "playlist.txt")
    with open(playlist_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    written.append(playlist_path)

    return WriteResult(status="ok", written_files=written)