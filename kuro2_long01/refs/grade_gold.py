"""참고 이미지를 썸네일과 같은 '고대 금빛' 톤으로 통일한다.
사용: python3 grade_gold.py 입력폴더 출력폴더
- 흑백 → 세피아(어두운 갈색 ~ 밝은 금색) 매핑
- 1920x1080 캔버스에 맞춰 크롭(cover), 비네트 + 필름 그레인
"""
import sys, os, numpy as np
from PIL import Image, ImageOps, ImageFilter
Image.MAX_IMAGE_PIXELS = None
SH, LI = np.array([0x2a, 0x1b, 0x06], float), np.array([0xf6, 0xe0, 0x9e], float)
W, H = 1920, 1080
yy, xx = np.mgrid[0:H, 0:W]
vig = 1 - .55 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.2 / 2 ** 1.2
vig = np.clip(vig, 0, 1)[..., None]
def grade(src, dst):
    im = Image.open(src).convert('RGB')
    if im.width / im.height >= 1.45:  # 가로로 긴 그림: 화면 꽉 채우기
        im = ImageOps.fit(im, (W, H), Image.LANCZOS, centering=(.5, .4))
        L = np.asarray(ImageOps.autocontrast(im.convert('L'), cutoff=1), float) / 255
    else:  # 세로/정사각 그림: 잘리지 않게 가운데 두고, 뒤는 같은 그림을 흐리게
        g = ImageOps.autocontrast(im.convert('L'), cutoff=1)
        bg = ImageOps.fit(g, (W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40)).point(lambda v: v * .45)
        fg = g.copy(); fg.thumbnail((int(W * .86), int(H * .9)), Image.LANCZOS)
        bg.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
        L = np.asarray(bg, float) / 255
    L = L ** .9
    out = SH + (LI - SH) * L[..., None]
    out = out * (.35 + .65 * vig)
    out += np.random.default_rng(0).normal(0, 6, (H, W, 1))
    Image.fromarray(np.clip(out, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(.4)).save(dst, quality=92)
if __name__ == '__main__':
    a, b = sys.argv[1:3]; os.makedirs(b, exist_ok=True)
    for f in sorted(os.listdir(a)):
        if f.lower().endswith(('.jpg', '.png', '.webp')):
            grade(os.path.join(a, f), os.path.join(b, os.path.splitext(f)[0] + '_gold.jpg')); print(f)
