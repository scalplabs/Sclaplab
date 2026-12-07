"""Per-shot camera motion classification for reference videos.
usage: python3 -I cam_motion.py video.mp4 out.json
Reads at 10 fps, 320px wide. Cuts by grayscale histogram distance.
Between frames: ORB + estimateAffinePartial2D -> dx, dy, scale, rot; plus
residual spread of flow (parallax) to separate zoom from dolly/orbit.
"""
import sys, json, cv2, numpy as np

src, out = sys.argv[1], sys.argv[2]
cap = cv2.VideoCapture(src)
fps = cap.get(cv2.CAP_PROP_FPS) or 30
step = max(1, round(fps / 10))
orb = cv2.ORB_create(800)
bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
frames = []
i = 0
prev = None
while True:
    ok, f = cap.read()
    if not ok:
        break
    if i % step == 0:
        h, w = f.shape[:2]
        g = cv2.cvtColor(cv2.resize(f, (320, int(320 * h / w))), cv2.COLOR_BGR2GRAY)
        t = i / fps
        hist = cv2.calcHist([g], [0], None, [32], [0, 256]); hist = cv2.normalize(hist, None).flatten()
        rec = {"t": round(t, 2), "cut": False, "m": None}
        if prev is not None:
            d = cv2.compareHist(prev["hist"], hist, cv2.HISTCMP_BHATTACHARYYA)
            diff = float(np.mean(cv2.absdiff(prev["g"], g)))
            rec["d"] = round(d, 3); rec["diff"] = round(diff, 1)
            k1, d1 = orb.detectAndCompute(prev["g"], None)
            k2, d2 = orb.detectAndCompute(g, None)
            M = None; inl = 0; par = None
            if d1 is not None and d2 is not None and len(k1) > 20 and len(k2) > 20:
                ms = bf.match(d1, d2)
                if len(ms) > 15:
                    p1 = np.float32([k1[m.queryIdx].pt for m in ms]); p2 = np.float32([k2[m.trainIdx].pt for m in ms])
                    M, mask = cv2.estimateAffinePartial2D(p1, p2, ransacReprojThreshold=2.0)
                    if M is not None:
                        inl = int(mask.sum()) / len(ms)
                        pred = (np.c_[p1, np.ones(len(p1))] @ M.T)
                        res = np.linalg.norm(pred - p2, axis=1)
                        good = res < 8
                        par = float(np.median(res[good])) if good.sum() > 5 else None
            if M is not None and inl > .25:
                s = float(np.hypot(M[0, 0], M[1, 0])); r = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
                rec["m"] = [round(float(M[0, 2]), 2), round(float(M[1, 2]), 2), round(s, 4), round(r, 3), round(inl, 2), round(par or 0, 2)]
            rec["cut"] = bool(d > .45 or (diff > 40 and (M is None or inl < .25)))
        prev = {"g": g, "hist": hist}
        frames.append(rec)
    i += 1
json.dump({"fps": fps, "frames": frames}, open(out, "w"))
