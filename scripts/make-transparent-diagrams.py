#!/usr/bin/env python3
"""Regenerate the inline plot variants from the original exports (requires Pillow)."""

from pathlib import Path

from PIL import Image


IMAGES = Path(__file__).resolve().parents[1] / 'assets/images'
DIAGRAMS = {
    '2018-12-12-ml-model-selection/cv_illustration.png': 255,
    '2018-12-12-ml-model-selection/learning_curve_illustration.png': 240,
    '2018-12-12-ml-model-selection/nested_cv_pic.png': 255,
    '2021-06-04-pandas-memory/memory_consumption_v1-looped.jpg': 250,
    '2021-06-04-pandas-memory/memory_consumption_v1.jpg': 250,
    '2021-06-04-pandas-memory/memory_consumption_v2.jpg': 250,
}


def unmatte(pixel, matte):
    # Undo the light matte without leaving pale antialiasing halos on dark backgrounds.
    low = min(pixel)
    if low >= matte:
        return (0, 0, 0, 0)
    alpha = (matte - low) / matte
    rgb = tuple(round(min(255, (channel - low) / alpha)) for channel in pixel)
    return (*rgb, round(255 * alpha))


def main():
    for relative, matte in DIAGRAMS.items():
        source = IMAGES / relative
        with Image.open(source) as image:
            pixels = image.convert('RGB')
        pixels.thumbnail((1800, 1800), Image.Resampling.LANCZOS)
        transparent = Image.new('RGBA', pixels.size)
        data = pixels.get_flattened_data() if hasattr(pixels, 'get_flattened_data') else pixels.getdata()
        transparent.putdata([unmatte(pixel, matte) for pixel in data])
        transparent.save(source.with_name(f'{source.stem}-transparent.webp'), lossless=True)


if __name__ == '__main__':
    main()
