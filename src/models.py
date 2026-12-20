from dataclasses import dataclass, field


@dataclass
class Track:
    file_name: str
    mp3_path: str
    bmp_path: str | None = None
    title: str = ""
    artist: str = ""
    duration_sec: int = 0
    metadata_source: str = ""


@dataclass
class ValidationError:
    file_name: str
    error_code: str
    message: str


@dataclass
class CoverResult:
    bmp_path: str
    bmp_size: int
    checksum: str


@dataclass
class WriteResult:
    status: str
    written_files: list = field(default_factory=list)


@dataclass
class BuildResult:
    cartridge_id: int | None = None
    tracks: list = field(default_factory=list)
    covers: list = field(default_factory=list)
    playlist_lines: list = field(default_factory=list)
    errors: list = field(default_factory=list)
    status: str = "ok"