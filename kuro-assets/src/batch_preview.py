"""Render previews for a batch: python3 batch_preview.py OUTDIR name[:az:el[:t]] ...  (also writes kuro-assets/preview/<name>.jpg and a sheet)"""
import sys, os, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import preview as P
out = sys.argv[1]; os.makedirs(out, exist_ok=True); names = []
for a in sys.argv[2:]:
    p = a.split(':'); n = p[0]; names.append(n)
    if len(p) >= 3: P.PREVIEW_VIEW[n] = (float(p[1]), float(p[2]))
    if len(p) >= 4: P.PREVIEW_T[n] = float(p[3])
    P.render(n, res=int(os.environ.get('PV_RES', 720)), samples=int(os.environ.get('PV_SAMPLES', 32)))
    shutil.copy(os.path.join(P.PV, n + '.jpg'), os.path.join(out, n + '.jpg'))
P.sheet(names, os.path.join(out, 'sheet_' + os.path.basename(out.rstrip('/')) + '.jpg'))
