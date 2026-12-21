import cv2, numpy as np, json, sys, glob, os, subprocess
V = '/tmp/claude-0/-home-user/7c5aa7b2-f42c-5f17-afca-0327ff231b30/scratchpad/ref/v/joodo_videos'
TR = '/home/user/Sclaplab/joodo_lib/data/transcripts'
OUT = '/tmp/claude-0/-home-user/7c5aa7b2-f42c-5f17-afca-0327ff231b30/scratchpad/lmw/an'
os.makedirs(OUT, exist_ok=True)
n = sys.argv[1]
path = glob.glob(f'{V}/{n}_*.mp4')[0]
cap = cv2.VideoCapture(path); fps = cap.get(cv2.CAP_PROP_FPS)
frames = []
while True:
    ok, f = cap.read()
    if not ok: break
    frames.append(cv2.resize(f, (320, 240)))
N = len(frames); G = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in frames]
# cut detection: histogram distance + pixel diff, per frame
def hist(f):
    h = cv2.calcHist([cv2.cvtColor(f, cv2.COLOR_BGR2HSV)], [0, 1], None, [16, 16], [0, 180, 0, 256]); return cv2.normalize(h, h).flatten()
H = [hist(f) for f in frames]
d = [0] + [cv2.compareHist(H[i-1], H[i], cv2.HISTCMP_BHATTACHARYYA) for i in range(1, N)]
px = [0] + [float(np.mean(cv2.absdiff(G[i-1], G[i]))) for i in range(1, N)]
cuts = [0]
for i in range(1, N):
    if (d[i] > .35 or px[i] > 38) and i - cuts[-1] > 6: cuts.append(i)
cuts.append(N)
# camera motion per frame pair (step 3) via ORB + partial affine
orb = cv2.ORB_create(600)
def motion(a, b):
    k1, d1 = orb.detectAndCompute(a, None); k2, d2 = orb.detectAndCompute(b, None)
    if d1 is None or d2 is None or len(k1) < 20 or len(k2) < 20: return None
    m = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(d1, d2)
    if len(m) < 15: return None
    p1 = np.float32([k1[x.queryIdx].pt for x in m]); p2 = np.float32([k2[x.trainIdx].pt for x in m])
    M, inl = cv2.estimateAffinePartial2D(p1, p2, method=cv2.RANSAC, ransacReprojThreshold=2.5)
    if M is None or inl.sum() < 12: return None
    s = float(np.hypot(M[0, 0], M[1, 0])); r = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
    # residual: content change after warping
    w = cv2.warpAffine(a, M, (320, 240)); mask = cv2.warpAffine(np.ones_like(a) * 255, M, (320, 240)) > 0
    res = float(np.mean(cv2.absdiff(w, b)[mask])) if mask.any() else 0
    return s, r, float(M[0, 2]), float(M[1, 2]), res
tr = json.load(open(f'{TR}/{n}.json'))
def words(t0, t1):
    return ''.join(w[2] for s in tr for w in s['w'] if w[0] < t1 and w[1] > t0).strip()
shots = []
for a, b in zip(cuts[:-1], cuts[1:]):
    zs, rs, tx, ty, res, ok = 1.0, 0, 0, 0, [], 0
    for i in range(a, b - 3, 3):
        m = motion(G[i], G[i + 3])
        if m: zs *= m[0]; rs += m[1]; tx += m[2]; ty += m[3]; res.append(m[4]); ok += 1
    t0, t1 = a / fps, b / fps
    lum = float(np.mean(G[a])); sat = float(np.mean(cv2.cvtColor(frames[(a + b) // 2], cv2.COLOR_BGR2HSV)[..., 1]))
    shots.append(dict(t0=round(t0, 2), t1=round(t1, 2), dur=round(t1 - t0, 2), zoom=round((zs - 1) * 100, 1),
                      rot=round(rs, 1), panx=round(tx / 320 * 100, 1), pany=round(ty / 240 * 100, 1),
                      change=round(float(np.mean(res)) if res else -1, 1), tracked=ok, lum=round(lum), sat=round(sat),
                      cutdiff=round(px[a], 1), text=words(t0, t1)))
json.dump(dict(fps=fps, n=N, shots=shots), open(f'{OUT}/{n}.json', 'w'), ensure_ascii=False, indent=0)
# shot sheet: rows = shots, cols = start/mid/end
from PIL import Image, ImageDraw, ImageFont
F = ImageFont.truetype('/home/user/kuro2/ep18/../../Sclaplab/kuro2_ep17/build/tools/../../../joodo_lib/../kuro2_ep17/build/tools/../../../kuro2_ep06/build/pipeline/px/Pretendard-Bold.otf', 15) if False else None
fp = glob.glob('/tmp/claude-0/-home-user/7c5aa7b2-f42c-5f17-afca-0327ff231b30/scratchpad/t10/kuro_video/pipeline/px/Pretendard-SemiBold.otf')
F = ImageFont.truetype(fp[0], 15) if fp else ImageFont.load_default()
rows = []
for k, (s, a, b) in enumerate(zip(shots, cuts[:-1], cuts[1:])):
    idx = [a + 1, (a + b) // 2, max(a + 1, b - 2)]
    row = Image.new('RGB', (3 * 240 + 520, 180), 'black'); dr = ImageDraw.Draw(row)
    for j, i in enumerate(idx):
        row.paste(Image.fromarray(cv2.cvtColor(cv2.resize(frames[min(i, N - 1)], (240, 180)), cv2.COLOR_BGR2RGB)), (j * 240, 0))
    info = f"#{k+1} {s['t0']:.1f}-{s['t1']:.1f}s ({s['dur']:.1f}s)\nzoom {s['zoom']:+.0f}%  pan {s['panx']:+.0f}/{s['pany']:+.0f}%  rot {s['rot']:+.0f}°\nchange {s['change']}  lum {s['lum']} sat {s['sat']}"
    dr.multiline_text((730, 6), info, fill='yellow', font=F, spacing=4)
    t = s['text']; lines = [t[i:i + 30] for i in range(0, min(len(t), 150), 30)]
    dr.multiline_text((730, 72), '\n'.join(lines), fill='white', font=F, spacing=4)
    rows.append(row)
for p in range(0, len(rows), 12):
    sh = Image.new('RGB', (rows[0].width, 180 * len(rows[p:p + 12])))
    for i, r in enumerate(rows[p:p + 12]): sh.paste(r, (0, 180 * i))
    sh.save(f'{OUT}/{n}_shots_{p // 12 + 1}.jpg', quality=80)
print(n, 'shots', len(shots), 'sheets', (len(rows) + 11) // 12)
