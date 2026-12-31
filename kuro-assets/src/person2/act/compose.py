"""frames of every shot -> one video for phones"""
import sys, os, glob, subprocess; sys.path.insert(0, 'act'); from shots import S; from PIL import Image, ImageDraw, ImageFont
FT = 'font/package/dist/public/static/alternative/Pretendard-Bold.ttf'; W, H = 1080, 1344; OUT = sys.argv[1]; want = sys.argv[2].split(',') if len(sys.argv) > 2 else [s[0] for s in S]; f1 = ImageFont.truetype(FT, 46); f2 = ImageFont.truetype(FT, 30); WHO = dict(suit_act='정장 남자', ajeossi='아저씨', security_guard_act='경비원', science_teacher='과학 선생님', kid_boy='꼬마')
p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-vf', 'hqdn3d=1:1:3:3', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE); n = 0; t = {}
for k, pf, c, a, b, cap, cams in S:
    if k not in want: continue
    t[k] = round(n / 24, 1)
    for f in sorted(glob.glob(f'o/V/{k}/body/*.jpg')):
        im = Image.new('RGB', (868, 1080), 'white'); B = Image.open(f); im.paste(B, (0, 0)); wd = B.width > 800
        for q, y in (('hand', 0), ('face', 542)):
            g = f.replace('/body/', f'/{q}/')
            if os.path.exists(g): z = (868, 456) if wd else (496, 540 if os.path.exists(f.replace('/body/', '/face/')) else 1080); im.paste(Image.open(g).resize(z, Image.LANCZOS), (0, 624) if wd else (372, y))
        im = im.resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(im, 'RGBA'); w = max(d.textlength(cap, font=f1), d.textlength(WHO[pf], font=f2)); y0 = (640 if wd else 1212); d.rounded_rectangle((26, y0, 26 + w + 40, y0 + 116), 14, fill=(12, 14, 18, 165)); d.text((46, y0 + 10), cap, font=f1, fill='white'); d.text((46, y0 + 70), WHO[pf], font=f2, fill=(190, 200, 212)); p.stdin.write(im.tobytes()); n += 1
p.stdin.close(); p.wait(); print(OUT, n, 'frames', n / 24, 's', t, os.path.getsize(OUT) // 1024, 'KB')
