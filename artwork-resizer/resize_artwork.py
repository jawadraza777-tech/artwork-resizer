from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image


DEFAULT_SIZES = [140, 300, 500, 1440, 1500, 4000]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create resized JPG variants for every artwork in a folder."
    )
    parser.add_argument(
        "input_folder",
        type=Path,
        help="Folder containing source JPG/JPEG artwork files.",
    )
    parser.add_argument(
        "--sizes",
        default=",".join(str(size) for size in DEFAULT_SIZES),
        help="Comma-separated square sizes. Example: 140,300,500,1440,1500,4000",
    )
    parser.add_argument(
        "--output-folder",
        type=Path,
        help="Optional output folder. Defaults to <input_folder>\\resized_variants",
    )
    parser.add_argument(
        "--quality",
        type=int,
        default=95,
        help="JPEG quality from 1 to 100. Default: 95",
    )
    return parser.parse_args()


def load_sizes(raw_sizes: str) -> list[int]:
    sizes: list[int] = []
    for chunk in raw_sizes.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        size = int(chunk)
        if size <= 0:
            raise ValueError(f"Invalid size: {chunk}")
        sizes.append(size)

    if not sizes:
        raise ValueError("At least one size is required.")

    return sizes


def iter_source_images(input_folder: Path):
    for path in sorted(input_folder.iterdir()):
        if path.is_file() and path.suffix.lower() in {".jpg", ".jpeg"}:
            yield path


def resize_image(source_path: Path, size: int, destination_path: Path, quality: int) -> None:
    with Image.open(source_path) as image:
        rgb_image = image.convert("RGB")
        resized = rgb_image.resize((size, size), Image.Resampling.LANCZOS)
        destination_path.parent.mkdir(parents=True, exist_ok=True)
        resized.save(destination_path, format="JPEG", quality=quality, optimize=True)


def main() -> int:
    args = parse_args()
    input_folder = args.input_folder.resolve()

    if not input_folder.exists() or not input_folder.is_dir():
        raise FileNotFoundError(f"Input folder not found: {input_folder}")

    sizes = load_sizes(args.sizes)
    output_folder = (args.output_folder or input_folder / "resized_variants").resolve()
    sources = list(iter_source_images(input_folder))

    if not sources:
        print(f"No JPG files found in: {input_folder}")
        return 0

    created_count = 0
    for source_path in sources:
        for size in sizes:
            destination_path = output_folder / f"{size}x{size}" / source_path.name
            resize_image(source_path, size, destination_path, args.quality)
            created_count += 1
            print(f"Created: {destination_path}")

    print(
        f"Done. Processed {len(sources)} source file(s) into {created_count} resized JPG file(s)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
