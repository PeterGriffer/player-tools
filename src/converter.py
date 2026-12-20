import hashlib
import os
import struct
from PIL import Image, ImageEnhance
from models import CoverResult


def rgb_to_rgb565(img: Image.Image) -> bytes:
    """RGB565 big-endian (старший байт первым)."""
    w, h = img.size
    px = img.load()
    data = bytearray(w * h * 2)
    i = 0
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            rgb = ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)
            data[i] = (rgb >> 8) & 0xFF
            data[i + 1] = rgb & 0xFF
            i += 2
    return bytes(data)


def rgb565_to_image(data: bytes, size) -> Image.Image:
    w, h = size
    img = Image.new("RGB", (w, h))
    px = img.load()
    i = 0
    for y in range(h):
        for x in range(w):
            rgb = (data[i] << 8) | data[i + 1]
            r = (rgb >> 11) & 0x1F
            g = (rgb >> 5) & 0x3F
            b = rgb & 0x1F
            px[x, y] = ((r << 3) | (r >> 2),
                        (g << 2) | (g >> 4),
                        (b << 3) | (b >> 2))
            i += 2
    return img


def save_bmp(img: Image.Image, path: str) -> int:
    """Сохраняет 24-битный BMP (BGR, снизу вверх, выравнивание до 4 байт)."""
    w, h = img.size
    px = img.load()
    row_bytes = w * 3
    stride = ((row_bytes + 3) // 4) * 4
    pad = stride - row_bytes

    pixels = bytearray()
    for y in range(h - 1, -1, -1):
        for x in range(w):
            r, g, b = px[x, y]
            pixels.append(b)
            pixels.append(g)
            pixels.append(r)
        if pad:
            pixels.extend(b"\x00" * pad)

    file_size = 14 + 40 + len(pixels)
    file_header = struct.pack("<2sIHHI", b"BM", file_size, 0, 0, 14 + 40)
    info_header = struct.pack("<IiiHHIIiiII",
                              40, w, h, 1, 24, 0,
                              len(pixels), 2835, 2835, 0, 0)
    with open(path, "wb") as f:
        f.write(file_header)
        f.write(info_header)
        f.write(pixels)
    return file_size


def _apply_params(img: Image.Image, brightness=1.0, contrast=1.0,
                  saturation=1.0, gamma=1.0, invert=False) -> Image.Image:
    if abs(brightness - 1.0) > 1e-3:
        img = ImageEnhance.Brightness(img).enhance(brightness)
    if abs(contrast - 1.0) > 1e-3:
        img = ImageEnhance.Contrast(img).enhance(contrast)
    if abs(saturation - 1.0) > 1e-3:
        img = ImageEnhance.Color(img).enhance(saturation)
    if abs(gamma - 1.0) > 1e-3:
        lut = [min(255, int(round(255 * ((i / 255.0) ** (1.0 / gamma))))) for i in range(256)]
        img = img.point(lut * 3)
    if invert:
        img = Image.eval(img, lambda p: 255 - p)
    return img


def convert_cover(src_path: str, dst_path: str, size: int = 80,
                  brightness=1.0, contrast=1.0, saturation=1.0,
                  gamma=1.0, invert=False) -> CoverResult:
    with Image.open(src_path) as im:
        img = im.convert("RGB").resize((size, size), Image.LANCZOS)
    img = _apply_params(img, brightness, contrast, saturation, gamma, invert)
    bmp_size = save_bmp(img, dst_path)

    with open(dst_path, "rb") as f:
        checksum = hashlib.sha256(f.read()).hexdigest()

    return CoverResult(bmp_path=dst_path, bmp_size=bmp_size, checksum=checksum)