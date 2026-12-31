"""cuff.py who clip,clip : sleeve ends that bunched up into spikes are laid smooth again (only the folds are smoothed, the cut of the sleeve stays)"""
import sys, os; sys.path[:0]=['/home/user/sclaplab/kuro-assets/src/person2']; from build import *
who, names = sys.argv[1], sys.argv[2].split(','); cfg, V, fl, rig, G, W, b, g, sh, s = setup(who); slv = s['lab'][:, 1] > .5; ax = np.abs(s['P'][:, 0]); hx, ex = rig.P['hand.L'][0], rig.P['forearm.L'][0]; w = slv * smooth01(ex + .02, ex + .02 + .55 * (hx - ex), ax); i = np.where(w > .01)[0]; A = s['Sm'][i]; print('cuff points', len(i))
for n in names:
    f = f'{WK}{who}_{n}.npz'; d = np.load(f); r = d['r'].copy()
    if not os.path.exists(f + '.raw'): import shutil; shutil.copy(f, f + '.raw')
    else: r = np.load(open(f + '.raw', 'rb'))['r'].copy()
    a = np.linalg.norm(r[:, i], axis=2).max()
    for k in range(len(r)):
        x = r[k].copy()
        for _ in range(60): x[i] += .8 * w[i, None] * (A @ x - x[i])
        r[k] = x
    r[:, i] *= (1 - .35 * w[i])[None, :, None]; np.savez(f, t=d['t'], r=r); print(n, 'largest fold cm', round(a * 100, 1), '->', round(np.linalg.norm(r[:, i], axis=2).max() * 100, 1))
