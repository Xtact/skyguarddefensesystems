from html import escape
from pathlib import Path
import re
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ORIGIN = "https://skyguarddefense.com"
BG, TEAL, WHITE = "#071326", "#27e8d2", "#f5f7f8"
PAGES = (
    ("index.html", "/", "SkyGuard Labs | OTIS", "Physics-based verification for airspace sensing.", "OTIS", "Physics-based airspace sensing", "skyguard-home-v1.png"),
    ("physics/index.html", "/physics/", "The Physics Behind O.T.I.S. | SkyGuard Labs", "A short visual walkthrough of physical geometry in optical sensing.", "The Physics Behind O.T.I.S.", "A SkyGuard Labs visual walkthrough", "skyguard-physics-v1.png"),
)


def emblem(opaque=False):
    img = Image.new("RGBA", (256, 256), BG if opaque else (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if not opaque:
        d.rounded_rectangle((3, 3, 252, 252), radius=48, fill=BG)
    d.polygon([(36, 49), (108, 72), (132, 109), (149, 73), (220, 45), (197, 107), (164, 133), (186, 148), (197, 172), (171, 165), (158, 192), (136, 217), (141, 175), (113, 153), (77, 125)], fill=WHITE)
    d.polygon([(50, 63), (104, 84), (128, 124), (105, 117), (78, 106)], fill=TEAL)
    d.polygon([(205, 61), (157, 86), (140, 119), (175, 107)], fill=TEAL)
    return img


def font(size):
    try:
        return ImageFont.truetype("DejaVuSans-Bold.ttf", size)
    except OSError:
        return ImageFont.load_default(size=size)


def card(wordmark, headline, subtitle, name):
    img = Image.new("RGBA", (1200, 630), BG)
    d = ImageDraw.Draw(img)
    for x in range(0, 1200, 60):
        d.line((x, 0, x, 630), fill="#101f31")
    for y in range(0, 630, 60):
        d.line((0, y, 1200, y), fill="#101f31")
    d.rounded_rectangle((54, 48, 1146, 582), radius=28, fill=BG, outline="#244255", width=2)
    logo = wordmark.copy()
    logo.thumbnail((650, 195), Image.Resampling.LANCZOS)
    img.alpha_composite(logo, ((1200 - logo.width) // 2, 118 + (195 - logo.height) // 2))
    d.rounded_rectangle((555, 337, 645, 341), radius=2, fill=TEAL)
    d.text((600, 409), headline, fill=WHITE, font=font(62), anchor="mm")
    d.text((600, 476), subtitle, fill="#bdc9d3", font=font(30), anchor="mm")
    img.convert("RGB").save(ROOT / name, optimize=True)


def update_head(path, url, title, desc, headline, image):
    full_url = ORIGIN + url
    image_url = ORIGIN + "/" + image
    alt = "SkyGuard Labs logo and " + headline
    attrs = {
        "og:type": "website", "og:site_name": "SkyGuard Labs", "og:url": full_url,
        "og:title": title, "og:description": desc, "og:image": image_url,
        "og:image:type": "image/png", "og:image:width": "1200", "og:image:height": "630",
        "og:image:alt": alt, "twitter:card": "summary_large_image", "twitter:title": title,
        "twitter:description": desc, "twitter:image": image_url, "twitter:image:alt": alt,
    }
    tags = [f'<link rel="canonical" href="{full_url}">', '<link rel="icon" href="/favicon.ico">',
            '<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">']
    for key, value in attrs.items():
        attr = "property" if key.startswith("og:") else "name"
        tags.append(f'<meta {attr}="{key}" content="{escape(value, quote=True)}">')
    target = ROOT / path
    source = target.read_bytes().decode("utf-8")
    newline = "\r\n" if "\r\n" in source else "\n"
    start, end = "<!-- skyguard:preview:start -->", "<!-- skyguard:preview:end -->"
    source = re.sub(re.escape(start) + r".*?" + re.escape(end) + r"(?:\r?\n)?", "", source, flags=re.S)
    block = newline.join([start, *tags, end, ""])
    source, count = re.subn(r"</head\s*>", lambda m: block + m[0], source, count=1, flags=re.I)
    if count != 1:
        raise ValueError(f"Missing closing head: {path}")
    target.write_bytes(source.encode("utf-8"))


with Image.open(ROOT / "trans_sky_logo.png") as original:
    logo = original.convert("RGBA")
bounds = logo.getchannel("A").getbbox()
if bounds is None:
    raise ValueError("The SkyGuard wordmark is empty")
logo = logo.crop(bounds)
emblem().save(ROOT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
emblem(opaque=True).resize((180, 180), Image.Resampling.LANCZOS).convert("RGB").save(ROOT / "apple-touch-icon.png", optimize=True)
for page, url, title, desc, headline, subtitle, image in PAGES:
    card(logo, headline, subtitle, image)
    update_head(page, url, title, desc, headline, image)
