from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps


WIDTH = 1280
HEIGHT = 720


def _font(size: int):
    candidates = [
        r"C:\\Windows\\Fonts\\arialbd.ttf",
        r"C:\\Windows\\Fonts\\meiryob.ttc",
        r"C:\\Windows\\Fonts\\YuGothB.ttc",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def _cover(image: Image.Image) -> Image.Image:
    image = ImageOps.exif_transpose(image).convert("RGB")
    scale = max(WIDTH / image.width, HEIGHT / image.height)
    resized = image.resize(
        (int(image.width * scale), int(image.height * scale)),
        Image.Resampling.LANCZOS,
    )
    left = (resized.width - WIDTH) // 2
    top = (resized.height - HEIGHT) // 2
    return resized.crop((left, top, left + WIDTH, top + HEIGHT))


def create_thumbnail(image_path: str, title: str, output_path: str | Path) -> Path:
    source = Path(image_path)
    output = Path(output_path)

    if not source.exists():
        raise FileNotFoundError(f"画像が見つかりません。\n{source}")

    output.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(source) as opened:
        canvas = _cover(opened).convert("RGBA")

    shade = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    shade_draw = ImageDraw.Draw(shade)
    for y in range(360, HEIGHT):
        alpha = int(210 * (y - 360) / (HEIGHT - 360))
        shade_draw.line((0, y, WIDTH, y), fill=(0, 0, 0, alpha))
    canvas = Image.alpha_composite(canvas, shade)

    draw = ImageDraw.Draw(canvas)
    font = _font(72)
    brand_font = _font(34)

    clean_title = title.replace("#Shorts", "").strip()
    words = clean_title.split()
    lines = []
    current = ""

    for word in words:
        test = f"{current} {word}".strip()
        box = draw.textbbox((0, 0), test, font=font, stroke_width=0)
        if box[2] - box[0] <= 1120:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    lines = lines[:3]

    y = HEIGHT - (len(lines) * 86) - 55
    for line in lines:
        box = draw.textbbox((0, 0), line, font=font, stroke_width=5)
        width = box[2] - box[0]
        x = (WIDTH - width) // 2
        draw.text(
            (x, y),
            line,
            font=font,
            fill="white",
            stroke_width=5,
            stroke_fill="black",
        )
        y += 86

    draw.rounded_rectangle(
        (35, 30, 315, 90),
        radius=20,
        fill=(255, 255, 255, 220),
    )
    draw.text(
        (55, 40),
        "🐼 Tiny Panda Stories",
        font=brand_font,
        fill="black",
    )

    canvas.convert("RGB").save(output, "PNG", optimize=True)
    return output
