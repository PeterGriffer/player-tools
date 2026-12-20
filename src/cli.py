import argparse
import datetime
import os

from converter import convert_cover
from journal import log_to_journal
from metadata import extract_metadata, load_csv_map
from models import BuildResult
from playlist import build_playlist_lines
from scanner import SourceNotFoundError, scan_source
from validator import validate_all
from writer import write_cartridge


def build_cartridge(source_folder: str, sd_path: str,
                    db_path: str, csv_path: str | None = None,
                    with_header: bool = False) -> BuildResult:
    result = BuildResult()

    tracks = scan_source(source_folder)
    result.tracks = tracks

    csv_map = load_csv_map(csv_path) if csv_path else {}
    for t in tracks:
        meta_errors = extract_metadata(t, csv_map)
        result.errors.extend(meta_errors)

    result.errors.extend(validate_all(tracks))
    result.status = "ok" if not result.errors else "error"

    # конвертация обложек (только для валидных треков с BMP)
    covers = {}
    bmp_paths = {}
    tmp_dir = os.path.join(source_folder, "_converted")
    os.makedirs(tmp_dir, exist_ok=True)
    for t in tracks:
        if not t.bmp_path:
            continue
        dst = os.path.join(tmp_dir, f"{t.file_name}.bmp")
        cover = convert_cover(t.bmp_path, dst)
        covers[t.file_name] = cover
        bmp_paths[t.file_name] = dst
    result.covers = covers

    lines = build_playlist_lines(tracks, with_header=with_header)
    result.playlist_lines = lines

    if result.status == "ok":
        write_cartridge(sd_path, tracks, lines, bmp_paths)

    created_at = datetime.datetime.now().isoformat(timespec="seconds")
    result.cartridge_id = log_to_journal(db_path, result, source_folder, created_at)
    return result


def main():
    parser = argparse.ArgumentParser(description="Генератор картриджа")
    parser.add_argument("source", help="Исходная папка с MP3 и обложками")
    parser.add_argument("sd", help="Путь к SD-карте (целевая папка)")
    parser.add_argument("--db", default="cartridge_journal.db", help="Файл журнала")
    parser.add_argument("--csv", default=None, help="Файл metadata.csv")
    parser.add_argument("--header", action="store_true", help="Добавить комментарий-шапку")
    args = parser.parse_args()

    try:
        result = build_cartridge(args.source, args.sd, args.db, args.csv, args.header)
    except SourceNotFoundError as e:
        print(f"Ошибка: {e}")
        return 1

    print(f"Картридж собран: id={result.cartridge_id}, статус={result.status}")
    if result.errors:
        print(f"Ошибок валидации: {len(result.errors)}")
        for e in result.errors:
            print(f"  [{e.file_name}] {e.error_code}: {e.message}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())