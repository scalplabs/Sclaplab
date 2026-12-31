"""Things worn on the head or chest, fitted to the finished head: glasses, peaked cap, open-face helmet, badges."""
import numpy as np
from scipy.spatial import cKDTree
nz = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def grid(P, close=False):
    """(a,b,3) points -> verts, quads"""
    a, b = P.shape[:2]; I = np.arange(a * b).reshape(a, b); J = np.roll(I, -1, 1) if close else I[:, 1:]; K = I if close else I[:, :-1]; return P.reshape(-1, 3), np.stack([K[:-1], J[:-1], J[1:], K[1:]], -1).reshape(-1, 4)
def tube(C, r, n=10, closed=False, up=None):
    C = np.asarray(C, float); T = nz(np.roll(C, -1, 0) - np.roll(C, 1, 0)) if closed else nz(np.gradient(C, axis=0)); u = np.array([0, 1., 0]) if up is None else np.array(up, float); S = []
    r = np.broadcast_to(np.asarray(r, float), (len(C),) + ((2,) if np.ndim(r) == 1 and np.size(r) == 2 else ())) if np.ndim(r) else np.full(len(C), r)
    for c, t, q in zip(C, T, r): a = nz(np.cross(t, u)) if abs(t @ u) < .95 else nz(np.cross(t, [1., 0, 0])); b = np.cross(a, t); an = np.arange(n) / n * 2 * np.pi; ra, rb_ = (q if np.ndim(q) else (q, q)); S.append(c + np.outer(np.cos(an) * ra, a) + np.outer(np.sin(an) * rb_, b))
    S = np.array(S)
    if closed: S = np.concatenate([S, S[:1]])
    return grid(S, True)
class HeadFit:
    def __init__(s, hd): s.hd = hd; s.c = hd.c + [0, .035, -.004]; d = hd.sp - s.c; s.dir = nz(d); s.r = np.linalg.norm(d, axis=1); s.kd = cKDTree(s.dir)
    def rad(s, D, k=60): e, j = s.kd.query(nz(D), k=k); return s.r[j].mean(-1)
    def slice(s, y, n=72, pad=.0):
        """outline of the head at height y (absolute)"""
        P = s.hd.sp[np.abs(s.hd.sp[:, 1] - y) < .006]; az = np.arctan2(P[:, 0], P[:, 2] - s.c[2]); r = np.hypot(P[:, 0], P[:, 2] - s.c[2]); a = np.linspace(-np.pi, np.pi, n, endpoint=False); q = np.array([np.percentile(r[np.abs(np.angle(np.exp(1j * (az - x)))) < .16], 80) for x in a]); q = np.array([np.roll(q, k) for k in range(-3, 4)]).mean(0) + pad; return a, q
def glasses(fit, eL, eR, color=(.02, .02, .022), w=.0265, h=.0195, front=None):
    out = []; z = front if front else max(eL[2], eR[2]) + .021; an = np.linspace(0, 2 * np.pi, 40, endpoint=False); sq = lambda t: np.sign(t) * np.abs(t) ** .62; rims = []
    for e, sg in ((eL, 1), (eR, -1)):
        cx = sg * max(abs(e[0]), .031); C = np.stack([cx + sq(np.cos(an)) * w, e[1] - .004 + sq(np.sin(an)) * h, z - .12 * (np.abs(cx + sq(np.cos(an)) * w) - .02).clip(0) - .02 * (sq(np.sin(an)) * -1) * h], 1); rims.append(tube(C, .0015, 8, True, up=(0, 0, 1))); lens = np.concatenate([C.mean(0)[None], C]); out.append(('lens', lens, np.array([[0, 1 + i, 1 + (i + 1) % 40, -1] for i in range(40)]), dict(color=(.9, .95, 1.), rough=.03, alpha=.05)))
    inn = .031 - w; b = np.linspace(-1, 1, 9); y = eL[1] + .002; rims.append(tube(np.stack([b * (max(abs(eL[0]), .031) - w), y + .004 * (1 - b ** 2), z + .002 * (1 - b ** 2) + 0 * b], 1), .0013, 8, up=(0, 0, 1)))
    for sg in (1, -1):
        x0 = max(abs(eL[0]), .031) + w; ear = np.percentile(np.abs(fit.hd.sp[:, 0]), 97) + .001; zs = np.linspace(z - .12 * (x0 - .02), fit.c[2] - .012, 14); t = np.linspace(0, 1, 14); X = x0 + (ear - x0) * np.minimum(t * 2.2, 1) + .001; Y = y + .003 - .016 * np.clip((t - .82) / .18, 0, 1) ** 2; rims.append(tube(np.stack([sg * X, Y, zs], 1), .0014, 8))
    V = []; F = []; o = 0
    for v, f in rims: V.append(v); F.append(f + o); o += len(v)
    return [('glasses', np.concatenate(V), np.concatenate(F), dict(color=color, rough=.25))] + out
def cap(fit, eye_y, color=(.018, .024, .045), badge=(.75, .56, .2)):
    y0 = eye_y + .058; a, q = fit.slice(y0 + .012, pad=.009); tilt = lambda y, z: y - .16 * (z - fit.c[2]) * -.55
    def ring(r, y): return np.stack([np.sin(a) * r, np.full(len(a), y) + .10 * (r * np.cos(a)), fit.c[2] + np.cos(a) * r], 1)
    band = [ring(q - .002, y0), ring(q, y0 + .001), ring(q + .001, y0 + .036), ring(q - .001, y0 + .037)]; fr = np.clip(np.cos(a), 0, 1)
    crown = [ring(q - .001, y0 + .036), ring(q + .010, y0 + .046 + .004), ring(q + .024, y0 + .058), ring(q + .029, y0 + .066), ring(q + .024, y0 + .073 + .012 * 1)]; top = crown[-1]
    for k in (.85, .6, .3, .02): crown.append(ring((q + .024) * k, y0 + .085 + .010 * (1 - k)) + np.outer(fr * k * .016, [0, 1, 0]))
    crown = [c + np.outer(fr * w, [0, .018, 0]) for c, w in zip(crown, [0, .3, .7, .9, 1, 1, .7, .3, 0])]
    m = np.linspace(-1.02, 1.02, 41); qa = np.interp(m, a, q); t = np.linspace(0, 1, 9)[:, None]; ex = .055 * np.cos(m / 1.02 * np.pi / 2) ** .7; r = qa + ex * t; y = y0 + .10 * (qa * np.cos(m)) + .004 - .030 * (t ** 1.3) * np.cos(m / 1.02 * np.pi / 2) ** .5; pk = np.stack([np.sin(m) * r, y, fit.c[2] + np.cos(m) * r], -1); pv, pf = grid(pk); pv2 = pv - [0, .0025, 0]
    n = 24; an = np.arange(n) / n * 2 * np.pi; f0 = ring(q + .013, y0 + .056)[np.argmin(np.abs(a))] + [0, .010, .012]; star = np.where(np.arange(n) % 4 < 2, 1., .72); bd = np.concatenate([[f0 + [0, 0, .004]], f0 + np.stack([np.cos(an) * .015 * star, np.sin(an) * .019 * star, 0 * an], 1)])
    B, Bf = grid(np.array(band), True); Cw, Cf = grid(np.array(crown), True); strap = tube(np.stack([np.sin(m) * (qa + .004), y0 + .10 * (qa * np.cos(m)) + .008, fit.c[2] + np.cos(m) * (qa + .004)], 1), .0032, 8)
    return [('cap_band', B, Bf, dict(color=tuple(.5 * c for c in color), rough=.75)), ('cap_crown', Cw, Cf, dict(color=color, rough=.8, two=True)), ('cap_peak', np.concatenate([pv, pv2]), np.concatenate([pf, pf[:, ::-1] + len(pv)]), dict(color=(.006, .006, .007), rough=.12)), ('cap_strap', *strap, dict(color=badge, rough=.3, metal=1.)), ('cap_badge', bd, np.array([[0, 1 + i, 1 + (i + 1) % n, -1] for i in range(n)]), dict(color=badge, rough=.28, metal=1.))]
def helmet(fit, eye_y, color=(.85, .85, .84), stripe=(.75, .05, .04)):
    """open-face scooter helmet: shell, rubber edge, clear visor, chin strap"""
    az = np.linspace(-np.pi, np.pi, 97); el = np.linspace(1.5, -1.0, 40); A, E = np.meshgrid(az, el); D = np.stack([np.sin(A) * np.cos(E), np.sin(E), np.cos(A) * np.cos(E)], -1); r = fit.rad(D.reshape(-1, 3), 400).reshape(A.shape)
    top_ = np.max([fit.r[j] for j in [fit.kd.query(nz(D.reshape(-1, 3)), k=120)[1]]], axis=2)[0].reshape(A.shape) if False else fit.r[fit.kd.query(nz(D.reshape(-1, 3)), k=160)[1]].max(1).reshape(A.shape); ear_ = np.abs(D[..., 0]) > .93; top_ = np.where(ear_, np.minimum(top_, .115), top_); r = np.where(E > -.75, np.maximum(r, top_ - .006), r); r = np.minimum(r, .165)
    for _ in range(6): r = (r + np.roll(r[:, :-1], 1, 1)[:, list(range(96)) + [0]] + np.roll(r[:, :-1], -1, 1)[:, list(range(96)) + [0]]) / 3; r[1:-1] = (r[:-2] + r[1:-1] + r[2:]) / 3
    r = np.maximum(r, .35 * r + .65 * np.median(r)); S = fit.c + D * (r + .030)[..., None] * [1.04, 1.0, 1.05]
    aa = np.abs(az); lowy = np.interp(np.degrees(aa), [0, 34, 48, 64, 95, 130, 180], [eye_y + .045, eye_y + .044, eye_y + .020, eye_y - .055, eye_y - .062, eye_y - .055, eye_y - .050]); lowy = np.convolve(np.pad(lowy[:-1], 5, 'wrap'), np.hanning(11) / np.hanning(11).sum(), 'valid'); lowy = np.r_[lowy, lowy[0]]
    rows = []                                                          # re-space every meridian so its last row is exactly the rim
    for j in range(len(az)):
        c = S[:, j]; y = c[:, 1]; k = np.argmax(y < lowy[j]) or len(y) - 1; t = (y[k - 1] - lowy[j]) / max(y[k - 1] - y[k], 1e-6); pts = np.concatenate([c[:k], [c[k - 1] + (c[k] - c[k - 1]) * np.clip(t, 0, 1)]]); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; q = np.linspace(0, s_[-1], 30); rows.append(np.stack([np.interp(q, s_, pts[:, i]) for i in range(3)], 1))
    G = np.array(rows).transpose(1, 0, 2)[:, :-1]; V, F = grid(G, True); inner = fit.c + (G - fit.c) * .90; V2, F2 = grid(inner[::-1], True); rim = G[-1]; T = tube(rim * .97 + inner[-1] * .03, .0055, 10, True)
    m = np.linspace(-1.15, 1.15, 41); c = fit.c; rr = np.interp(m, az, np.linalg.norm((S - c)[np.argmin(np.abs(el - .1))] * [1, 0, 1], axis=1)) + .006; h = np.linspace(eye_y + .060, eye_y - .062, 14)[:, None]; bulge = .006 * np.sin(np.linspace(0, np.pi, 14))[:, None] - .010 * np.linspace(0, 1, 14)[:, None] ** 2; vz = np.stack([np.sin(m) * (rr + bulge), np.broadcast_to(h, (14, 41)), c[2] + np.cos(m) * (rr + bulge)], -1)
    ch = fit.hd.V[np.unique(fit.hd.T)]; low = ch[(ch[:, 1] < eye_y - .085) & (ch[:, 2] > c[2] + .02)]; cy = eye_y - .108; t = np.linspace(-1, 1, 25); strap = tube(np.stack([t * .082, cy + .058 * np.abs(t) ** 2.2 - .012, np.full(25, c[2] + .035) + .02 * (1 - t ** 2)], 1), .0035, 8)
    st = np.abs(np.sin(az[:-1]) * 1) ; sV = G[2:-1][:, :]; mid = np.r_[np.arange(45, 52)]; bV, bF = grid(c + (G[1:-1][:, mid] - c) * 1.006)
    return [('helmet', V, F, dict(color=color, rough=.16)), ('helmet_liner', V2, F2, dict(color=(.02, .02, .022), rough=.95, two=True)), ('helmet_edge', *T, dict(color=(.015, .015, .015), rough=.5)), ('helmet_stripe', bV, bF, dict(color=stripe, rough=.18, two=True)), ('visor', *grid(vz), dict(color=(.55, .62, .68), rough=.03, alpha=.16)), ('chin_strap', *strap, dict(color=(.02, .02, .022), rough=.8))]
