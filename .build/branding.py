from base64 import b64decode
from html import escape
from io import BytesIO
from pathlib import Path
import re
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SITE = 'https://skyguarddefense.com'
BG = (7, 12, 20)
with Image.open(BytesIO(b64decode((HERE / 'wireframe.b64').read_bytes().strip(), validate=True))) as im:
    ART = im.convert('RGB')


def mark(h, percent, radius):
    return ART.resize((round(ART.width * h / ART.height), h), Image.Resampling.LANCZOS).filter(ImageFilter.UnsharpMask(radius, percent, 3))


def icon(n):
    im = Image.new('RGB', (n, n), BG)
    art = mark(n - (2 if n < 64 else 8), 100 if n < 64 else 70, .65 if n < 64 else .8)
    im.paste(art, ((n - art.width) // 2, (n - art.height) // 2))
    return im


def card(title, desc, filename):
    im = Image.new('RGB', (1200, 630), BG)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((47, 47, 1152, 582), radius=24, outline='#214251', width=2)
    art = mark(300, 60, .75)
    im.paste(art, (207 - art.width // 2, 165))
    for y, text, size, color in [(217, 'SKYGUARD LABS', 27, '#55d7eb'), (310, title, 47, '#f5f7f8'), (385, desc, 25, '#bdc9d3')]:
        try:
            font = ImageFont.truetype('DejaVuSans-Bold.ttf', size)
        except OSError:
            font = ImageFont.load_default(size=size)
        d.text((380, y), text, font=font, fill=color, anchor='lm')
    im.save(ROOT / filename, optimize=True)


def update(path, route, title, desc, image):
    url, image_url = SITE + route, SITE + '/' + image
    alt = 'SkyGuard Labs cyan wireframe logo and ' + title
    tags = [f'<link rel="canonical" href="{url}">', '<link rel="icon" href="/favicon.ico?v=3">', '<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png?v=3">']
    og = {'type': 'website', 'site_name': 'SkyGuard Labs', 'url': url, 'title': title, 'description': desc, 'image': image_url, 'image:type': 'image/png', 'image:width': '1200', 'image:height': '630', 'image:alt': alt}
    tw = {'card': 'summary_large_image', 'title': title, 'description': desc, 'image': image_url, 'image:alt': alt}
    for prefix, attr, data in [('og', 'property', og), ('twitter', 'name', tw)]:
        tags.extend(f'<meta {attr}="{prefix}:{key}" content="{escape(value, quote=True)}">' for key, value in data.items())
    target = ROOT / path
    src = target.read_bytes().decode('utf-8')
    nl = '\r\n' if '\r\n' in src else '\n'
    start, end = '<!-- skyguard:preview:start -->', '<!-- skyguard:preview:end -->'
    src = re.sub(re.escape(start) + r'.*?' + re.escape(end) + r'(?:\r?\n)?', '', src, flags=re.S)
    block = nl.join([start, *tags, end, ''])
    src, count = re.subn(r'</head\s*>', lambda m: block + m[0], src, count=1, flags=re.I)
    if count != 1:
        raise ValueError(f'Missing closing head: {path}')
    target.write_bytes(src.encode('utf-8'))


icon(48).save(ROOT / 'favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)], append_images=[icon(16), icon(32)])
icon(180).save(ROOT / 'apple-touch-icon.png', optimize=True)
for path, route, title, desc, headline, subtitle, image in [
    ('index.html', '/', 'SkyGuard Labs | OTIS', 'Physics-based verification for airspace sensing.', 'OTIS', 'Physics-based airspace sensing', 'skyguard-home-v3.png'),
    ('physics/index.html', '/physics/', 'The Physics Behind O.T.I.S. | SkyGuard Labs', 'A short visual walkthrough of physical geometry in optical sensing.', 'The Physics Behind O.T.I.S.', 'A SkyGuard Labs visual walkthrough', 'skyguard-physics-v3.png'),
]:
    card(headline, subtitle, image)
    # The homepage now declares its brand-kit metadata directly in index.html.
    if path != 'index.html':
        update(path, route, title, desc, image)
