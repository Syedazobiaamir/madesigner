"""Generates 5 mock advertising images for testing image_tagger.py"""

from PIL import Image, ImageDraw, ImageFont
import os

OUT = "test_images"
os.makedirs(OUT, exist_ok=True)

W, H = 800, 600

def draw_text_centered(draw, text, y, font, fill, width=W):
    bbox = draw.textbbox((0, 0), text, font=font)
    x = (width - (bbox[2] - bbox[0])) // 2
    draw.text((x, y), text, fill=fill, font=font)

def get_font(size):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except:
        return ImageFont.load_default()

# ── 1. Sportswear Ad ──────────────────────────────────────────────────────────
img = Image.new("RGB", (W, H), "#0a0a2e")
draw = ImageDraw.Draw(img)
# background gradient strips
for i in range(H):
    r = int(10 + (i / H) * 30)
    g = int(10 + (i / H) * 20)
    b = int(46 + (i / H) * 80)
    draw.line([(0, i), (W, i)], fill=(r, g, b))
# dynamic swoosh lines
for offset in range(0, 200, 20):
    draw.arc([-200 + offset, 100, 600 + offset, 700], start=210, end=330, fill="#FF4500", width=4)
# runner silhouette (simple shapes)
draw.ellipse([355, 140, 445, 230], fill="#FFD700")  # head
draw.rectangle([375, 230, 425, 370], fill="#222")   # torso
draw.polygon([(375, 370), (340, 490), (370, 490), (400, 380)], fill="#222")  # left leg
draw.polygon([(425, 370), (430, 490), (460, 490), (400, 380)], fill="#222")  # right leg
draw.polygon([(375, 240), (320, 310), (350, 320), (390, 260)], fill="#FF4500")  # left arm
draw.polygon([(425, 240), (480, 290), (460, 310), (400, 260)], fill="#FF4500")  # right arm
# text
draw.text((60, 80), "APEX", fill="#FF4500", font=get_font(90))
draw.text((60, 170), "SPORT", fill="white", font=get_font(55))
draw.text((60, 480), "UNLEASH YOUR POTENTIAL", fill="#FF4500", font=get_font(28))
draw.text((60, 530), "New Collection — Spring 2025", fill="#aaa", font=get_font(20))
img.save(f"{OUT}/sportswear_ad.png")
print("  Created sportswear_ad.png")

# ── 2. Coffee Brand ───────────────────────────────────────────────────────────
img = Image.new("RGB", (W, H), "#1a0a00")
draw = ImageDraw.Draw(img)
for i in range(H):
    v = int(26 + (i / H) * 20)
    draw.line([(0, i), (W, i)], fill=(v, int(v * 0.4), 0))
# coffee cup
draw.ellipse([280, 150, 520, 220], fill="#4a2800")   # top rim
draw.polygon([(280, 185), (520, 185), (490, 430), (310, 430)], fill="#3a1f00")  # cup body
draw.ellipse([280, 400, 520, 460], fill="#4a2800")   # bottom
draw.rectangle([510, 260, 560, 320], fill="#4a2800") # handle outer
draw.rectangle([520, 270, 550, 310], fill="#3a1f00") # handle inner
# steam
for sx, sy in [(340, 140), (400, 120), (460, 135)]:
    for s in range(4):
        draw.arc([sx-10, sy-30*s-20, sx+10, sy-30*s], start=0, end=180, fill="#ddd", width=2)
# coffee surface
draw.ellipse([295, 160, 505, 210], fill="#6b3a00")
# text
draw.text((60, 60), "VOLTA", fill="#C8860A", font=get_font(75))
draw.text((60, 145), "COFFEE", fill="white", font=get_font(45))
draw.text((60, 480), "Ethically Sourced. Perfectly Roasted.", fill="#C8860A", font=get_font(22))
draw.text((60, 520), "Single Origin — Ethiopia Yirgacheffe", fill="#888", font=get_font(18))
img.save(f"{OUT}/coffee_brand.png")
print("  Created coffee_brand.png")

# ── 3. Tech Product ───────────────────────────────────────────────────────────
img = Image.new("RGB", (W, H), "#f0f4f8")
draw = ImageDraw.Draw(img)
# subtle grid
for x in range(0, W, 40):
    draw.line([(x, 0), (x, H)], fill="#e0e8f0", width=1)
for y in range(0, H, 40):
    draw.line([(0, y), (W, y)], fill="#e0e8f0", width=1)
# laptop shape
draw.rounded_rectangle([180, 140, 620, 420], radius=12, fill="#2d3748")
draw.rounded_rectangle([195, 155, 605, 405], radius=8, fill="#1a202c")
draw.rectangle([180, 420, 620, 445], fill="#4a5568")  # base
draw.rectangle([240, 440, 560, 455], fill="#718096")  # foot
# screen content (mock UI)
draw.rectangle([215, 175, 585, 385], fill="#2b6cb0")
draw.rectangle([225, 185, 455, 220], fill="#3182ce")
draw.rectangle([225, 230, 350, 260], fill="#63b3ed")
draw.rectangle([365, 230, 575, 260], fill="#63b3ed")
draw.rectangle([225, 270, 575, 375], fill="#ebf8ff")
# decorative circles
draw.ellipse([580, 30, 750, 200], outline="#4299e1", width=3)
draw.ellipse([600, 50, 730, 180], outline="#63b3ed", width=2)
# text
draw.text((60, 60), "NEXUS", fill="#1a202c", font=get_font(65))
draw.text((60, 135), "Pro 15", fill="#4299e1", font=get_font(40))
draw.text((60, 475), "Power Without Compromise", fill="#2d3748", font=get_font(25))
draw.text((60, 518), "Intel Core Ultra · 32GB RAM · 2TB SSD", fill="#718096", font=get_font(18))
img.save(f"{OUT}/tech_product.png")
print("  Created tech_product.png")

# ── 4. Travel Campaign ────────────────────────────────────────────────────────
img = Image.new("RGB", (W, H), "#87CEEB")
draw = ImageDraw.Draw(img)
# sky gradient
for i in range(H // 2):
    b = int(200 - i * 1.2)
    g = int(180 - i * 0.8)
    draw.line([(0, i), (W, i)], fill=(100, g, b))
# sun
draw.ellipse([580, 40, 680, 140], fill="#FFD700")
for angle_offset in range(0, 360, 30):
    import math
    ax = 630 + 70 * math.cos(math.radians(angle_offset))
    ay = 90 + 70 * math.sin(math.radians(angle_offset))
    draw.line([(630, 90), (int(ax), int(ay))], fill="#FFD700", width=3)
# ocean
for i in range(H // 2, H):
    depth = (i - H // 2) / (H // 2)
    r = int(0 + depth * 10)
    g = int(80 + depth * 60)
    b = int(180 - depth * 40)
    draw.line([(0, i), (W, i)], fill=(r, g, b))
# waves
for wx in range(0, W, 60):
    draw.arc([wx, H//2 - 10, wx + 60, H//2 + 10], start=0, end=180, fill="white", width=2)
# island/beach
draw.ellipse([220, 330, 580, 460], fill="#F4D03F")
draw.ellipse([250, 280, 400, 380], fill="#2d8a3e")  # palm tree top
draw.rectangle([315, 340, 335, 430], fill="#8B6914")  # trunk
# text
draw.text((50, 60), "DISCOVER", fill="white", font=get_font(65))
draw.text((50, 140), "PARADISE", fill="#FFD700", font=get_font(55))
draw.text((50, 480), "Maldives · Bali · Santorini", fill="white", font=get_font(26))
draw.text((50, 530), "Book your escape — from $899", fill="#FFD700", font=get_font(20))
img.save(f"{OUT}/travel_campaign.png")
print("  Created travel_campaign.png")

# ── 5. Beauty Product ─────────────────────────────────────────────────────────
img = Image.new("RGB", (W, H), "#fdf2f8")
draw = ImageDraw.Draw(img)
# soft pink gradient
for i in range(H):
    r = int(253 - i * 0.05)
    g = int(242 - i * 0.15)
    b = int(248 - i * 0.05)
    draw.line([(0, i), (W, i)], fill=(max(r,200), max(g,180), max(b,220)))
# decorative petals
petal_colors = ["#f9a8d4", "#f472b6", "#ec4899", "#fce7f3"]
import math
for p in range(8):
    angle = p * 45
    px = 650 + 80 * math.cos(math.radians(angle))
    py = 120 + 80 * math.sin(math.radians(angle))
    draw.ellipse([px-25, py-40, px+25, py+40], fill=petal_colors[p % 4])
draw.ellipse([620, 85, 685, 155], fill="#fbbf24")  # flower center
# perfume bottle
draw.rounded_rectangle([310, 160, 490, 460], radius=20, fill="#d4a8c7")
draw.rounded_rectangle([325, 175, 475, 445], radius=15, fill="#e8c5df")
draw.rectangle([360, 130, 440, 170], fill="#b084a8")   # neck
draw.rounded_rectangle([345, 110, 455, 140], radius=5, fill="#9b6b8f")  # cap
# bottle highlight
draw.rounded_rectangle([340, 185, 380, 430], radius=8, fill="#f0d9ea", outline=None)
# label on bottle
draw.rectangle([340, 260, 460, 360], fill="white")
draw.text((355, 270), "LUMIÈRE", fill="#9b6b8f", font=get_font(18))
draw.text((355, 300), "Parfum", fill="#b084a8", font=get_font(14))
draw.text((355, 320), "de Nuit", fill="#b084a8", font=get_font(14))
# text
draw.text((50, 70), "LUMIÈRE", fill="#9b6b8f", font=get_font(65))
draw.text((50, 155), "by Élise", fill="#ec4899", font=get_font(35))
draw.text((50, 480), "The scent of confidence.", fill="#9b6b8f", font=get_font(26))
draw.text((50, 525), "New — Eau de Parfum 50ml", fill="#c084a8", font=get_font(18))
img.save(f"{OUT}/beauty_product.png")
print("  Created beauty_product.png")

print(f"\nAll 5 test images created in '{OUT}/'")
