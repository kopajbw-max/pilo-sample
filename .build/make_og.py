from PIL import Image, ImageDraw, ImageFont
import pathlib
root = pathlib.Path(__file__).resolve().parent.parent
W, H = 1200, 630
SOFT = "#F2F5F9"
INK = "#14203A"
SUB = "#4C5870"
MUTE = "#677287"
LINE = "#DCE2EC"
ACCENT = "#1E2A44"
TINT = "#E9EEF5"
OAK = "#B07A3F"

im = Image.new("RGB", (W, H), SOFT)
d = ImageDraw.Draw(im)
ttf = root / ".build" / "ttf"
f_label = ImageFont.truetype(str(ttf / "Pretendard-Bold.otf"), 23)
f_h = ImageFont.truetype(str(ttf / "GothicA1-ExtraBold.ttf"), 48)
f_lead = ImageFont.truetype(str(ttf / "Pretendard-Medium.otf"), 24)
f_small = ImageFont.truetype(str(ttf / "Pretendard-Regular.otf"), 19)
f_score = ImageFont.truetype(str(ttf / "Pretendard-Bold.otf"), 21)
f_logo = ImageFont.truetype(str(ttf / "GothicA1-ExtraBold.ttf"), 30)

d.text((56, 46), "필로", font=f_logo, fill=ACCENT)
d.text((124, 56), "PILO", font=ImageFont.truetype(str(ttf / "GothicA1-Bold.ttf"), 17), fill=OAK)

label = "김포·검단·인천·경기 · 맞춤가구·싱크대"
lw = d.textlength(label, font=f_label)
d.rectangle([56, 112, 56 + lw + 28, 156], fill=TINT)
d.text((70, 120), label, font=f_label, fill=ACCENT)

d.text((54, 184), "싱크대부터 붙박이장까지,", font=f_h, fill=INK)
d.text((54, 248), "공간에 맞춰 만듭니다", font=f_h, fill=INK)

d.text((56, 328), "한솔·LX E0 자재, 김포 본사 직접 제작", font=f_lead, fill=SUB)
d.text((56, 366), "서울·인천·경기 시공 · 설계 후 5~10일", font=f_lead, fill=SUB)

d.line([(56, 438), (640, 438)], fill=LINE, width=2)
d.text((56, 462), "E0 등급 · 본사 제작 · 초기 점검·하자 보수", font=f_score, fill=ACCENT)
d.text((56, 504), "김포 북변동 대림아파트 · 검단 구축 24평 · 김포 통진읍", font=f_small, fill=MUTE)
d.text((56, 560), "필로 PILO · 010-5733-5335 · 09:00~18:00", font=f_small, fill=MUTE)

photo = Image.open(root / "img" / "hero.jpg").convert("RGB")
tw, th = 470, 520
r = max(tw / photo.width, th / photo.height)
photo = photo.resize((round(photo.width * r), round(photo.height * r)), Image.LANCZOS)
left = (photo.width - tw) // 2
top = (photo.height - th) // 2
photo = photo.crop((left, top, left + tw, top + th))
px, py = 680, 52
mask = Image.new("L", (tw, th), 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, tw - 1, th - 1], radius=6, fill=255)
im.paste(photo, (px, py), mask)
d.rounded_rectangle([px, py, px + tw - 1, py + th - 1], radius=6, outline=LINE, width=2)
d.text((px + 2, py + th + 10), "김포 북변동 대림아파트 · 포그그레이 무광 주방", font=f_small, fill=MUTE)

im.save(root / "img" / "og.jpg", quality=93)
print("og saved", im.size)
