"""
image_processor.py
Post-processing pipeline applied to raw images returned by the
Stable Diffusion API: light quality/sharpness improvements and
optional upscaling, all done with Pillow (no heavy GPU deps).
"""

import io
from PIL import Image, ImageEnhance, ImageFilter


def bytes_to_image(image_bytes: bytes) -> Image.Image:
    return Image.open(io.BytesIO(image_bytes)).convert("RGB")


def image_to_bytes(image: Image.Image, fmt: str = "PNG") -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format=fmt)
    return buffer.getvalue()


def sharpen(image: Image.Image, factor: float = 1.3) -> Image.Image:
    enhancer = ImageEnhance.Sharpness(image)
    return enhancer.enhance(factor)


def boost_contrast(image: Image.Image, factor: float = 1.1) -> Image.Image:
    enhancer = ImageEnhance.Contrast(image)
    return enhancer.enhance(factor)


def boost_color(image: Image.Image, factor: float = 1.05) -> Image.Image:
    enhancer = ImageEnhance.Color(image)
    return enhancer.enhance(factor)


def denoise(image: Image.Image) -> Image.Image:
    # A mild smoothing filter to reduce diffusion artifacts without
    # destroying detail.
    return image.filter(ImageFilter.SMOOTH_MORE)


def upscale(image: Image.Image, scale: float = 1.5) -> Image.Image:
    new_size = (int(image.width * scale), int(image.height * scale))
    return image.resize(new_size, Image.LANCZOS)


def add_watermark(image: Image.Image, text: str = "AI Generated") -> Image.Image:
    """Adds a small, unobtrusive text watermark bottom-right corner."""
    from PIL import ImageDraw, ImageFont

    image = image.copy()
    draw = ImageDraw.Draw(image)
    try:
        font = ImageFont.load_default()
    except Exception:
        font = None

    margin = 10
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w, text_h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    position = (image.width - text_w - margin, image.height - text_h - margin)

    # semi-transparent backdrop for legibility
    draw.rectangle(
        [position[0] - 4, position[1] - 2, image.width - margin + 4, image.height - margin + 2],
        fill=(0, 0, 0, 128),
    )
    draw.text(position, text, fill=(255, 255, 255), font=font)
    return image


def postprocess_pipeline(
    image_bytes: bytes,
    apply_sharpen: bool = True,
    apply_contrast: bool = True,
    apply_color: bool = False,
    apply_denoise: bool = False,
    apply_upscale: bool = False,
    upscale_factor: float = 1.5,
    watermark: bool = False,
) -> bytes:
    """Runs the selected post-processing steps in a sensible order and
    returns the final image as PNG bytes."""
    image = bytes_to_image(image_bytes)

    if apply_denoise:
        image = denoise(image)
    if apply_sharpen:
        image = sharpen(image)
    if apply_contrast:
        image = boost_contrast(image)
    if apply_color:
        image = boost_color(image)
    if apply_upscale:
        image = upscale(image, upscale_factor)
    if watermark:
        image = add_watermark(image)

    return image_to_bytes(image)
