from pathlib import Path

import pytest
from PIL import Image

from core.converter import PNGToPDFConverter, collect_png_files


def test_collect_png_files_finds_supported_images(tmp_path: Path) -> None:
    png_file = tmp_path / "sample.png"
    Image.new("RGBA", (10, 10), color=(255, 0, 0)).save(png_file)
    other_file = tmp_path / "notes.txt"
    other_file.write_text("ignore me")

    result = collect_png_files([str(png_file), str(other_file)])

    assert result == [png_file]


def test_converter_creates_pdf_from_pngs(tmp_path: Path) -> None:
    output = tmp_path / "output.pdf"
    input_dir = tmp_path / "images"
    input_dir.mkdir()

    first = input_dir / "first.png"
    second = input_dir / "second.png"
    Image.new("RGB", (20, 20), color=(255, 0, 0)).save(first)
    Image.new("RGB", (10, 10), color=(0, 255, 0)).save(second)

    converter = PNGToPDFConverter(output_path=output)
    result = converter.convert([first, second])

    assert result.exists()
    assert result.stat().st_size > 0


def test_converter_rejects_invalid_inputs(tmp_path: Path) -> None:
    output = tmp_path / "output.pdf"
    invalid_file = tmp_path / "invalid.png"
    invalid_file.write_text("not a real png")

    converter = PNGToPDFConverter(output_path=output)

    with pytest.raises(ValueError):
        converter.convert([invalid_file])
