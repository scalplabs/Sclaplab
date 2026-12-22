"""Batch 2 of the 2026-12-22 push, for merge_gpt.py: East Yeouido's remaining GPT boxes rebuilt.

The GPT file left most of East Yeouido (the securities district and the apartment blocks between Yeoui-daero and
the river) as plain blue boxes. Each of those footprints (yd_batch2_parts.json, convex outlines and heights from the
GPT/OSM meshes) is rebuilt here with the KURO kit at its real place and height:
  - long thin blocks under 70 m become Korean apartment slabs (balcony fronts, corridor backs, piloti, dong numbers)
  - towers become curtain-wall or stone offices with lobbies, podium shops on the big ones, rooftop plant, signs
  - small blocks become shop-front low-rises with fascias and window lettering
Apartment complex names are left off: the sources give the complexes but not which footprint is which.
"""
import os, json, math, random
from mathutils import Vector
from a_yd_kit import *
import a_yd_kit

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = os.path.join(HERE, 'yd_batch2_parts.json')
TITLES = ['여의도빌딩', '증권빌딩', '한국화재보험협회', '여의도파이낸스타워', '삼덕빌딩', '동화빌딩', '대한빌딩', '나라키움', '하나대투증권',
          '미래에셋증권', '유진투자증권', '키움파이낸스스퀘어', '한국투자증권', 'NH투자증권', '교보증권', '대신증권', '현대차증권', '여의도우성빌딩']
GLASS = {'skyglass': ['cw_blue', 'cw_silver', 'cw_dark', 'cw_green', 'cw_bronze'], 'azure': ['cw_blue', 'cw_silver', 'stone_grey', 'stone_beige']}

def _ccw(poly):
    s = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
    return list(poly) if s > 0 else list(poly)[::-1]
def _simplify(poly, tol=1.5):
    out = list(poly); changed = True
    while changed and len(out) > 4:
        changed = False
        for i in range(len(out)):
            a, b, c = Vector(out[i - 1]), Vector(out[i]), Vector(out[(i + 1) % len(out)])
            e = c - a
            if e.length < 1e-6: continue
            if abs(e.x * (b.y - a.y) - e.y * (b.x - a.x)) / e.length < tol or (b - a).length < 2.0: out.pop(i); changed = True; break
    return out
def _rect_of(poly):
    best = None
    for i in range(len(poly)):
        a, c = Vector(poly[i]), Vector(poly[(i + 1) % len(poly)])
        if best is None or (c - a).length > (best[1] - best[0]).length: best = (a, c)
    a, c = best; ang = math.atan2((c - a).y, (c - a).x); ca, sa = math.cos(ang), math.sin(ang)
    mx = sum(p[0] for p in poly) / len(poly); my = sum(p[1] for p in poly) / len(poly)
    us = [(x - mx) * ca + (y - my) * sa for x, y in poly]; vs = [-(x - mx) * sa + (y - my) * ca for x, y in poly]
    uc, vc = (max(us) + min(us)) / 2, (max(vs) + min(vs)) / 2
    return max(us) - min(us), max(vs) - min(vs), ang, Vector((mx + uc * ca - vc * sa, my + uc * sa + vc * ca))

def build(rt):
    P = json.load(open(PARTS)); feet = []; n = {'apt': 0, 'office': 0, 'low': 0}; dong = 0
    for p in P:
        poly = _simplify(_ccw([tuple(v) for v in p['hull']])); feet.append(poly)
        H = p['z1'] - 12.0; rnd = random.Random(f'b2_{p["id"]}'); i = p['id']
        if p['kind'] == 'apt':
            L, W, ang, m = _rect_of(poly); dong += 1
            apartment(rt, f'b2_apt_{i}', m.x, m.y, ang, L, max(8, int(H / 2.8) - 1), rnd=rnd, D=max(10.0, min(W, 16.0)),
                      dong=str(100 + dong), brand='YEOUIDO', front=rnd.choice(['apt_white', 'apt_cream', 'apt_white']))
        elif p['kind'] == 'low':
            lowrise(rt, f'b2_low_{i}', poly, max(2, int(H / 3.6)), rnd.choice(['stone_beige', 'stone_grey', 'stone_red', 'cw_dark']), rnd)
        else:
            style = rnd.choice(GLASS.get(p['mat'], ['stone_beige']))
            floors = max(4, int(round((H - 8) / 3.9)))
            pod = ('cw_dark', 1) if p['area'] > 1400 and H > 50 and rnd.random() < .5 else None
            office(rt, f'b2_off_{i}', poly, floors, style, rnd, fh=3.9, podium=pod, crown='frame' if H > 110 and rnd.random() < .5 else None)
        n[p['kind']] += 1
        if a_yd_kit.BLDG and a_yd_kit.BLDG[-1]['name'].endswith(f'_{i}') and a_yd_kit.BLDG[-1]['name'].startswith(('b2_off_', 'b2_low_')):
            r2 = random.Random(f'b2t{i}'); a_yd_kit.BLDG[-1]['title'] = r2.choice(TITLES); a_yd_kit.BLDG[-1]['brand'] = r2.choice(TITLES + [''])
    print('BATCH2', n)
    return feet
