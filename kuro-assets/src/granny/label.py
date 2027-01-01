"""label.py out.jpg height "img|label" ...   labelled contact strip"""
import sys; from PIL import Image, ImageDraw, ImageFont
out, H = sys.argv[1], int(sys.argv[2]); I = []
for a in sys.argv[3:]:
    p, t = a.split('|'); im = Image.open(p).convert('RGB'); im = im.resize((int(im.width * H / im.height), H), Image.LANCZOS); d = ImageDraw.Draw(im, 'RGBA'); f = ImageFont.truetype('/home/user/work/font/package/dist/public/static/Pretendard-SemiBold.otf', int(H * .036)); b = d.textbbox((0, 0), t, font=f); q = int(H * .016); d.rounded_rectangle([q, H - q * 3 - b[3], q * 3 + b[2], H - q], q * .6, fill=(20, 20, 24, 200)); d.text((q * 2, H - q * 2 - b[3]), t, font=f, fill='white'); I.append(im)
s = Image.new('RGB', (sum(i.width for i in I) + 8 * (len(I) - 1), H), 'white'); x = 0
for i in I: s.paste(i, (x, 0)); x += i.width + 8
s.save(out, quality=92)
