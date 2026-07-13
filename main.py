<<<<<<< HEAD
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

from core.converter import PNGToPDFConverter, collect_png_files
from gui.app import run


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Convert PNG images to a single PDF")
    parser.add_argument("--input", nargs="+", dest="inputs", help="PNG files or folders to convert")
    parser.add_argument("--output", default="output/converted.pdf", help="Output PDF path")
    parser.add_argument("--paper-size", default="A4", help="Paper size: A4, A3, Letter, Legal, Custom")
    parser.add_argument("--orientation", default="portrait", help="Orientation: portrait or landscape")
    parser.add_argument("--dpi", type=int, default=300, help="Image DPI for rendering")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.inputs:
        input_paths = args.inputs
        images = collect_png_files(input_paths)
        if not images:
            raise SystemExit("No PNG files were found in the supplied paths.")
        output_path = Path(args.output)
        converter = PNGToPDFConverter(output_path=output_path)
        converter.convert(images)
        print(f"Created {output_path}")
        return 0

    run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
=======
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

from core.converter import PNGToPDFConverter, collect_png_files
from gui.app import run


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Convert PNG images to a single PDF")
    parser.add_argument("--input", nargs="+", dest="inputs", help="PNG files or folders to convert")
    parser.add_argument("--output", default="output/converted.pdf", help="Output PDF path")
    parser.add_argument("--paper-size", default="A4", help="Paper size: A4, A3, Letter, Legal, Custom")
    parser.add_argument("--orientation", default="portrait", help="Orientation: portrait or landscape")
    parser.add_argument("--dpi", type=int, default=300, help="Image DPI for rendering")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.inputs:
        input_paths = args.inputs
        images = collect_png_files(input_paths)
        if not images:
            raise SystemExit("No PNG files were found in the supplied paths.")
        output_path = Path(args.output)
        converter = PNGToPDFConverter(output_path=output_path)
        converter.convert(images)
        print(f"Created {output_path}")
        return 0

    run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
>>>>>>> 51f7236f0f96221bbb686d26ee1f58664c4d421d
