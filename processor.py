from PIL import Image, ImageOps

PIXELS_PER_BLOCK = 16


def create_painting(
    image: Image.Image,
    width_blocks: int = 3,
    height_blocks: int = 2,
    repetitions: int = 4,
    grayscale: bool = False,
) -> Image.Image:
    """Create a blocky Minecraft-like image from a source photograph."""
    if image is None:
        raise ValueError("Не передано зображення.")
    if not (1 <= width_blocks <= 64 and 1 <= height_blocks <= 64):
        raise ValueError("Ширина та висота мають бути від 1 до 64 блоків.")
    if not (1 <= repetitions <= 12):
        raise ValueError("Масштаб має бути від 1 до 12.")

    working = ImageOps.exif_transpose(image).convert("RGB")
    target_size = (width_blocks * PIXELS_PER_BLOCK,
                   height_blocks * PIXELS_PER_BLOCK)
    fitted = ImageOps.fit(
        working, target_size,
        method=Image.Resampling.LANCZOS,
        centering=(0.5, 0.5)
    )

    if grayscale:
        fitted = ImageOps.grayscale(fitted).convert("RGB")

    tiny = fitted.resize((width_blocks, height_blocks), Image.Resampling.BOX)
    output_size = (
        width_blocks * PIXELS_PER_BLOCK * repetitions,
        height_blocks * PIXELS_PER_BLOCK * repetitions
    )
    return tiny.resize(output_size, Image.Resampling.NEAREST)
