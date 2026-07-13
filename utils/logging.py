from __future__ import annotations

import logging
from pathlib import Path


def setup_logger(log_dir: str | Path | None = None) -> logging.Logger:
    base_dir = Path(log_dir or Path(__file__).resolve().parents[1] / "logs")
    base_dir.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("png_to_pdf")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

    file_handler = logging.FileHandler(base_dir / "conversion.log", encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    return logger
