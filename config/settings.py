from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass
class AppSettings:
    theme: str = "light"
    last_folder: str = ""
    output_folder: str = ""
    output_name: str = "converted.pdf"
    paper_size: str = "A4"
    orientation: str = "portrait"
    margins_mm: tuple[float, float, float, float] = (10.0, 10.0, 10.0, 10.0)
    margin_unit: str = "mm"
    dpi: int = 300
    quality: str = "high"
    compression: str = "none"
    open_after_convert: bool = False
    timestamp_output: bool = False


class SettingsManager:
    def __init__(self, settings_path: str | Path | None = None) -> None:
        base_dir = Path(__file__).resolve().parents[1]
        self.settings_path = Path(settings_path or base_dir / "config" / "settings.json")
        self.settings_path.parent.mkdir(parents=True, exist_ok=True)

    def load(self) -> AppSettings:
        if not self.settings_path.exists():
            return AppSettings()
        with self.settings_path.open("r", encoding="utf-8") as handle:
            raw = json.load(handle)
        return AppSettings(**raw)

    def save(self, settings: AppSettings) -> None:
        with self.settings_path.open("w", encoding="utf-8") as handle:
            json.dump(asdict(settings), handle, indent=2)
