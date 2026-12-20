from PIL import Image

from converter import convert_cover, rgb565_to_image, rgb_to_rgb565, save_bmp


def test_bmp_size_after_convert(tmp_path):
    src = tmp_path / "src.jpg"
    dst = tmp_path / "dst.bmp"
    Image.new("RGB", (64, 64), (200, 100, 50)).save(src, format="JPEG")
    result = convert_cover(str(src), str(dst))
    img = Image.open(dst)
    assert img.size == (128, 128)
    assert result.bmp_size > 0
    assert len(result.checksum) == 64


def test_rgb_to_rgb565_length():
    img = Image.new("RGB", (128, 128), (255, 0, 0))
    data = rgb_to_rgb565(img)
    assert len(data) == 128 * 128 * 2


def test_rgb565_roundtrip():
    img = Image.new("RGB", (4, 4), (255, 0, 0))
    data = rgb_to_rgb565(img)
    back = rgb565_to_image(data, (4, 4))
    r, g, b = back.getpixel((0, 0))
    assert r == 255 and g == 0 and b == 0


def test_save_bmp_file_size(tmp_path):
    img = Image.new("RGB", (128, 128), (0, 0, 0))
    path = tmp_path / "out.bmp"
    size = save_bmp(img, str(path))
    assert size == path.stat().st_size