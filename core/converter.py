from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional, Sequence
from io import BytesIO

from PIL import Image, ImageOps
from reportlab.lib.pagesizes import A3, A4, letter, legal
from reportlab.lib.units import inch, mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas


@dataclass
class PDFSettings:
    paper_size: str = "A4"
    orientation: str = "portrait"
    margins_mm: tuple[float, float, float, float] = (10.0, 10.0, 10.0, 10.0)
    margin_unit: str = "mm"
    scale_mode: str = "fit"
    alignment: tuple[str, str] = ("center", "center")
    background: str = "white"
    dpi: int = 300
    quality: str = "high"
    compression: str = "none"
    custom_width_mm: float = 210.0
    custom_height_mm: float = 297.0


class PNGToPDFConverter:
    def __init__(self, output_path: str | Path, settings: Optional[PDFSettings] = None) -> None:
        self.output_path = Path(output_path)
        self.settings = settings or PDFSettings()

    def convert(
        self,
        image_paths: Sequence[str | Path],
        progress_callback: Optional[Callable[[int, str, str], None]] = None,
    ) -> Path:
        resolved_images = self._resolve_images(image_paths)
        if not resolved_images:
            raise ValueError("No valid PNG images were provided for conversion.")

        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        page_size = self._get_page_size()
        pdf_canvas = canvas.Canvas(str(self.output_path), pagesize=page_size)

        for index, image_path in enumerate(resolved_images):
            self._add_image_page(pdf_canvas, image_path, page_size)
            if progress_callback is not None:
                progress_callback(
                    int(((index + 1) / len(resolved_images)) * 100),
                    image_path.name,
                    f"Processing {image_path.name}",
                )
            if index < len(resolved_images) - 1:
                pdf_canvas.showPage()

        pdf_canvas.save()
        return self.output_path

    def _resolve_images(self, image_paths: Sequence[str | Path]) -> list[Path]:
        resolved: list[Path] = []
        for raw_path in image_paths:
            path = Path(raw_path).expanduser().resolve()
            if not path.exists():
                continue
            if path.is_dir():
                resolved.extend(collect_png_files([path]))
            elif path.is_file():
                if self._is_supported_png(path):
                    resolved.append(path)
                else:
                    raise ValueError(f"Unsupported or invalid image: {path}")
        unique_paths = []
        seen = set()
        for path in sorted(resolved):
            if path not in seen:
                seen.add(path)
                unique_paths.append(path)
        return unique_paths

    def _is_supported_png(self, path: Path) -> bool:
        if path.suffix.lower() != ".png":
            return False
        try:
            with Image.open(path) as image:
                image.verify()
        except Exception as exc:  # pragma: no cover - exercised via invalid tests
            raise ValueError(f"Could not read PNG file: {path}") from exc
        return True

    def _get_page_size(self) -> tuple[float, float]:
        if self.settings.paper_size.lower() == "original":
            return (8.5 * inch, 11 * inch)
        if self.settings.paper_size.lower() == "a4":
            return A4
        if self.settings.paper_size.lower() == "a3":
            return A3
        if self.settings.paper_size.lower() == "letter":
            return letter
        if self.settings.paper_size.lower() == "legal":
            return legal
        width = self.settings.custom_width_mm * mm
        height = self.settings.custom_height_mm * mm
        if self.settings.orientation.lower() == "landscape":
            return (height, width)
        return (width, height)

    def _add_image_page(self, pdf_canvas: canvas.Canvas, image_path: Path, page_size: tuple[float, float]) -> None:
        page_width, page_height = page_size
        margin_left, margin_bottom, margin_right, margin_top = self._get_margins(page_size)
        with Image.open(image_path) as image:
            image = ImageOps.exif_transpose(image)
            width_px, height_px = image.size
            if image.mode in {"RGBA", "LA", "P"}:
                image = image.convert("RGBA")
            else:
                image = image.convert("RGB")

            width_pt = width_px / self.settings.dpi * 72
            height_pt = height_px / self.settings.dpi * 72

            available_width = page_width - margin_left - margin_right
            available_height = page_height - margin_bottom - margin_top
            if self.settings.scale_mode == "fill":
                scale = max(available_width / width_pt, available_height / height_pt)
            elif self.settings.scale_mode == "stretch":
                scale_x = available_width / width_pt
                scale_y = available_height / height_pt
                scale = (scale_x, scale_y)
            elif self.settings.scale_mode == "original":
                scale = 1.0
            else:
                scale = min(available_width / width_pt, available_height / height_pt)

            if isinstance(scale, tuple):
                draw_width = width_pt * scale[0]
                draw_height = height_pt * scale[1]
            else:
                draw_width = width_pt * scale
                draw_height = height_pt * scale

            if self.settings.alignment[0] == "center":
                x = margin_left + (available_width - draw_width) / 2
            elif self.settings.alignment[0] == "right":
                x = margin_left + (available_width - draw_width)
            else:
                x = margin_left

            if self.settings.alignment[1] == "center":
                y = margin_bottom + (available_height - draw_height) / 2
            elif self.settings.alignment[1] == "bottom":
                y = margin_bottom
            else:
                y = margin_bottom + (available_height - draw_height)

            if self.settings.background != "transparent":
                pdf_canvas.setFillColorRGB(1, 1, 1)
                pdf_canvas.rect(0, 0, page_width, page_height, fill=1, stroke=0)

            buffer = BytesIO()
            image.save(buffer, format="PNG")
            buffer.seek(0)
            pdf_canvas.drawImage(ImageReader(buffer), x, y, width=draw_width, height=draw_height)

    def _get_margins(self, page_size: tuple[float, float]) -> tuple[float, float, float, float]:
        width, height = page_size
        left, bottom, right, top = self.settings.margins_mm
        if self.settings.margin_unit == "inches":
            left *= inch
            bottom *= inch
            right *= inch
            top *= inch
        elif self.settings.margin_unit == "pixels":
            left = left / self.settings.dpi * 72
            bottom = bottom / self.settings.dpi * 72
            right = right / self.settings.dpi * 72
            top = top / self.settings.dpi * 72
        else:
            left *= mm
            bottom *= mm
            right *= mm
            top *= mm
        return (left, bottom, right, top)


def collect_png_files(paths: Sequence[str | Path]) -> list[Path]:
    discovered: list[Path] = []
    for raw_path in paths:
        path = Path(raw_path).expanduser().resolve()
        if not path.exists():
            continue
        if path.is_dir():
            for file_path in sorted(path.rglob("*")):
                if file_path.is_file() and file_path.suffix.lower() == ".png":
                    discovered.append(file_path)
        elif path.is_file() and path.suffix.lower() == ".png":
            discovered.append(path)
    return sorted({path.resolve() for path in discovered})
