"""Draw simple rooms so the demo needs no real listing photos."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

HERE = Path(__file__).resolve().parent


def room(shift=0):
    img = Image.new("RGB", (1200, 800), (214, 208, 196))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 560, 1200, 800), fill=(142, 104, 70))
    for x in range(0, 1200, 60):
        d.line((x, 560, x * 2 - 600, 800), fill=(96, 66, 42), width=4)
    d.rectangle((120 + shift, 120, 420 + shift, 420), fill=(150, 190, 220), outline=(60, 50, 44), width=14)
    d.line((270 + shift, 120, 270 + shift, 420), fill=(60, 50, 44), width=10)
    d.rectangle((560, 420, 1060, 640), fill=(58, 92, 98), outline=(24, 40, 44), width=8)
    for x in range(580, 1050, 40):
        d.line((x, 440, x, 620), fill=(88, 128, 132), width=5)
    d.rectangle((640, 150, 940, 330), fill=(196, 92, 60), outline=(40, 30, 28), width=10)
    return img


def main():
    sets = {
        "clear": [room(i * 20) for i in range(4)],
        "dark-blurry": [ImageEnhance.Brightness(room(i * 20)).enhance(0.35).filter(ImageFilter.GaussianBlur(9)) for i in range(4)],
        "upright-soft": [room(i * 20).crop((300, 0, 850, 800)).filter(ImageFilter.GaussianBlur(5)) for i in range(4)],
    }
    card = Image.new("RGB", (1200, 800), (40, 60, 90))
    ImageDraw.Draw(card).text((480, 390), "PHOTOS COMING SOON", fill="white", font_size=30)
    sets["coming-soon"] = [card]
    for name, images in sets.items():
        folder = HERE / "photos" / name
        folder.mkdir(parents=True, exist_ok=True)
        for i, img in enumerate(images):
            img.save(folder / f"{i + 1}.jpg", quality=88)


if __name__ == "__main__":
    main()
