"""Batch 1 of the 2026-12-22 modelling push, for merge_gpt.py: four Yeouido buildings the set did not have yet, plus a
fix for the east-tip apartment blocks.

  - Seoul Hall TP Tower (Teachers' Pension, 2024, HAEAHN): 42 floors, 220 m, at the Yeouido Station crossing.
    Clear curtain wall, building-integrated solar panels in the spandrels, vertical and horizontal louvres built into
    the structure, a podium split into separate masses round a public plaza, and the 'Sky Beacon' crown: an aluminium
    louvre screen over the plant floors that glows at night (Seoul Eco-Building energy report, Skyscraper Center).
    GPT/OSM has this footprint as 하나증권빌딩 (232 m); TP Tower is the 220 m building on that corner.
  - Post Tower Yeouido (2020, Kunwon): 33 floors (157 m roof per SkyscraperPage), on the 1975 post office site;
    shops B1-2F, meeting rooms on 3F, offices 4-33F (Weekly Kyunghyang). Fin-walled glass tower, the post office in
    the podium with the Korea Post sign.
  - Kumho Richensia (2003): twin residential towers, 40 floors, roof 151 m, spire 167 m; lobby 1F, officetels 2-7F
    in the base (wiki.onul.works). Curved twin plans from OSM, balcony bands, spires.
  - Yeouido St. Mary's Hospital (Catholic University), 63-ro 10: the main ward block and the low wing, with the
    hospital name, a cross and the emergency entrance.
  - the apartment slabs on the east tip were GPT blocks draped over a terrain bump that the merge flattened, so they
    floated up to 8 m; they are rebuilt as KURO apartment slabs on the ground. Four broken OSM triangles by the 63
    Building are dropped.
Positions: published coordinates (Post Tower 37.522335 126.926262, Richensia 37.518483 126.939558, St. Mary's
37.518383 126.936485) mapped into the GPT frame with the same fit as the west side; each lands on its OSM footprint.
"""
import os, json, math, random
import bpy
from mathutils import Vector
from kit import text
from a_yd_kit import *
import a_yd_kit, a_yd_named

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = os.path.join(HERE, 'yd_batch1_parts.json')
RICH_A, RICH_B, RICH_LINK = 21, 20, 7
MARY_MAIN, MARY_WING = 31, 28
APTS = [9, 10, 12, 13, 15, 16, 17]
LOWFIX = [4, 6, 14]
DROP = [2, 3, 18, 19]

ALU = lambda: M('B1AluFin', 0x9fa6ac, .85, .35)
BEACON = lambda: M('B1SkyBeacon', 0xdfe4e8, .6, .35, emit=0xd6e6ff, emit_s=2.2)
PV = lambda: M('B1SolarPV', 0x10182a, .6, .2)
FIN = lambda: M('B1FinGrey', 0x5d6266, .8, .35)
POSTRED = lambda: M('B1PostRed', 0xe2231a, 0, .4, emit=0xff3a20, emit_s=4.0)
WHITE_LIT = lambda: M('B1WhiteLit', 0xffffff, 0, .4, emit=0xffffff, emit_s=4.0)
CROSS_LIT = lambda: M('B1HospitalCross', 0xffffff, 0, .4, emit=0xfff4e8, emit_s=6.0)
ER_RED = lambda: M('B1ErRed', 0xd81e1e, 0, .4, emit=0xff2a2a, emit_s=5.0)
SPIRE = lambda: M('B1Spire', 0xc8ccd0, .9, .25)

def _c(poly): return Vector((sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly)))
def _ccw(poly):
    s = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
    return list(poly) if s > 0 else list(poly)[::-1]
def _long(poly):
    best = None
    for i in range(len(poly)):
        a, c = Vector(poly[i]), Vector(poly[(i + 1) % len(poly)])
        if best is None or (c - a).length > (best[1] - best[0]).length: best = (a, c)
    return best
def _face_out(poly, a, c):
    e = c - a; n = Vector((e.y, -e.x)).normalized()
    return n if (a - _c(poly)).dot(n) > 0 else -n
def letters(parent, s, size, poly, z, m, out=.5, edge=None):
    a, c = edge or _long(poly); n = _face_out(poly, a, c); mid = (a + c) / 2 + n * out
    t = text('b1sign_' + s[:10], s, size, (mid.x, mid.y, z), m, parent, .25)
    t.rotation_euler = (math.pi / 2, 0, math.atan2(n.y, n.x) + math.pi / 2)
    return t
def _rect_of(poly):
    """long side length, short side, angle of the longest edge, centre"""
    a, c = _long(poly); ang = math.atan2((c - a).y, (c - a).x); ca, sa = math.cos(ang), math.sin(ang); m = _c(poly)
    us = [(x - m.x) * ca + (y - m.y) * sa for x, y in poly]; vs = [-(x - m.x) * sa + (y - m.y) * ca for x, y in poly]
    uc, vc = (max(us) + min(us)) / 2, (max(vs) + min(vs)) / 2
    return max(us) - min(us), max(vs) - min(vs), ang, Vector((m.x + uc * ca - vc * sa, m.y + uc * sa + vc * ca))

def louvred_tower(b, poly, z0, floors, fh, style, rnd, fin_every=3.0, band_every=2, band_mat=None, fin_mat=None, fin_d=.55):
    """glass shaft with structural vertical fins and a horizontal louvre (or PV) band every few floors"""
    H = floors * fh
    b.prism(poly, z0, z0 + H, (fmat(style), TILE[style]), uoff=rnd.uniform(0, 40))
    fm = fin_mat or FIN(); bm = band_mat or fm
    for i in range(len(poly)):
        a, c = Vector(poly[i]), Vector(poly[(i + 1) % len(poly)]); L = (c - a).length
        n = _face_out(poly, a, c); n3 = Vector((n.x, n.y, 0))
        k = max(1, int(L / fin_every))
        for j in range(k + 1):
            p = a + (c - a) * (j / k) + n * (fin_d / 2)
            b.beam((p.x, p.y, z0), (p.x, p.y, z0 + H), n3, .18, fin_d, fm)
    for f in range(0, floors + 1, band_every):
        z = z0 + f * fh
        b.prism(inset(poly, -fin_d), z - .45, z + .25, (bm, (8, 1)), cap=bm)
    return z0 + H

def tp_tower(rt, poly):
    rnd = random.Random('tp'); b = B()
    poly = _ccw(poly); L, W, ang, m = _rect_of(poly)
    # podium: separate masses round a plaza, glazed shops along the street
    ca, sa = math.cos(ang), math.sin(ang)
    def R(u, v, w, d): return rect(m.x + u * ca - v * sa, m.y + u * sa + v * ca, w, d, ang)
    pa, pb = R(-L * .18, 0, L * .7, W + 14), R(L * .42, W * .15, L * .38, W * .75)
    for pp, h in ((pa, 13.5), (pb, 21.0)):
        b.prism(pp, 0, 4.2, (fmat('shop'), TILE['shop'])); storefront(b, pp, 4.2, rnd, lite=True)
        b.prism(pp, 4.2, h, (fmat('cw_silver'), TILE['cw_silver']), cap=fmat('roof'))
        b.prism(inset(pp, -.4), h, h + .9, (ALU(), (8, 1)))
    lobby(b, poly, 0, 10.0, rnd)
    top = louvred_tower(b, poly, 10.0, 41, 4.6, 'cw_silver', rnd, fin_every=2.8, band_every=1, band_mat=PV(), fin_mat=ALU())
    # Sky Beacon: an aluminium louvre crown over the plant floors, lit from inside at night
    crown = inset(poly, -.6)
    b.prism(crown, top, top + 1.2, (BEACON(), (8, 1)))
    for i in range(len(crown)):
        a, c = Vector(crown[i]), Vector(crown[(i + 1) % len(crown)]); n = _face_out(crown, a, c); n3 = Vector((n.x, n.y, 0))
        k = max(1, int((c - a).length / 1.1))
        for j in range(k + 1):
            p = a + (c - a) * (j / k)
            b.beam((p.x, p.y, top + 1.2), (p.x, p.y, top + 20.0), n3, .12, .9, BEACON())
    b.prism(inset(poly, 3.0), top, top + 18.0, (M('B1PlantCore', 0x2a2d31, .5, .5), (8, 4)), cap=fmat('roof'))
    b.done('tp_tower', rt)
    a, c = _long(poly)
    letters(rt, 'TP TOWER', 2.6, poly, 14.0, WHITE_LIT(), out=8.0)
    return top + 20.0

def post_tower(rt, poly):
    rnd = random.Random('post'); b = B(); poly = _ccw(poly)
    pod = inset(poly, -5)
    b.prism(pod, 0, 4.5, (fmat('shop'), TILE['shop'])); storefront(b, pod, 4.5, rnd, lite=True)
    b.prism(pod, 4.5, 13.0, (fmat('cw_dark'), TILE['cw_dark']), cap=fmat('roof'))
    rooftop_small(b, pod, 13.0, rnd)
    lobby(b, poly, 13.0, 4.5, rnd)
    top = louvred_tower(b, poly, 17.5, 30, 4.4, 'cw_blue', rnd, fin_every=1.5, band_every=3, fin_mat=FIN(), fin_d=.7)
    b.prism(inset(poly, -.7), top, top + 7.0, (FIN(), (8, 2)))         # fin screen over the roof plant
    rooftop(b, inset(poly, 2.0), top, rnd, tall=True)
    b.done('post_tower', rt)
    letters(rt, '우체국', 2.2, pod, 9.5, POSTRED(), out=.4)
    letters(rt, 'POST TOWER', 2.4, poly, top + 3.5, WHITE_LIT(), out=1.0)
    return top + 7.0

def richensia(rt, pa, pb, plink):
    rnd = random.Random('rich')
    for nm, poly in (('richensia_a', pa), ('richensia_b', pb)):
        poly = _ccw(poly); b = B()
        lobby(b, poly, 0, 6.0, rnd)
        b.prism(poly, 6.0, 30.0, (fmat('stone_beige'), TILE['stone_beige']))        # officetel base, 2-7F
        top = 30.0 + 33 * 3.65
        b.prism(poly, 30.0, top, (fmat('cw_silver'), TILE['cw_silver']), uoff=rnd.uniform(0, 30))
        a_yd_named.balconies(b, poly, 30.0 + 3.65, 32, 3.65, 1.2, rnd)
        b.prism(inset(poly, -.3), top, top + 3.0, (M('B1RichCrown', 0xe8e6e0, 0, .45), (8, 1)), cap=fmat('roof'))
        cx = _c(poly)
        b.cyl((cx.x, cx.y, top + 3.0), 2.4, 5.0, M('B1RichCrown', 0xe8e6e0, 0, .45), 12, r2=1.6)
        b.cyl((cx.x, cx.y, top + 8.0), .5, 167.0 - top - 8.0, SPIRE(), 8, r2=.08)
        b.box((cx.x, cx.y, 166.6), (.6, .6, .6), RED())
        for (x, y) in poly[::2]: b.box((x, y, top + 3.3), (.4, .4, .4), RED())
        b.done(nm, rt)
    lowrise(rt, 'richensia_link', _ccw(plink), 7, 'stone_beige', rnd)
    letters(rt, 'RICHENSIA', 2.8, _ccw(pa), 30.0 + 33 * 3.65 - 4, WHITE_LIT(), out=1.6)

def st_marys(rt, main, wing):
    rnd = random.Random('mary'); main = _ccw(main); wing = _ccw(wing)
    ob, z = office(rt, 'st_marys_main', main, 13, 'stone_beige', rnd, fh=3.9, lobby_h=6.5)
    lowrise(rt, 'st_marys_wing', wing, 3, 'stone_beige', rnd)
    letters(rt, '가톨릭대학교 여의도성모병원', 2.0, main, z - 3.0, WHITE_LIT(), out=.6)
    a, c = _long(main); n = _face_out(main, a, c); p = (a + c) / 2 * .2 + Vector(main[0]) * .8 + n * .6
    b = B(); X = CROSS_LIT()
    b.box((p.x, p.y, z + 6.0), (.8, .8, 9.0), X); e = (c - a).normalized()
    b.beam((p.x - e.x * 2.4, p.y - e.y * 2.4, z + 7.6), (p.x + e.x * 2.4, p.y + e.y * 2.4, z + 7.6), (0, 0, 1), .8, .8, X)
    # emergency entrance: canopy over the drive and the red sign
    wa, wc = _long(wing); wn = _face_out(wing, wa, wc); q = (wa + wc) / 2 + wn * 5.0
    b.box((q.x, q.y, 4.6), ((wc - wa).length * .5, 9.0, .5), M('B1Canopy', 0xe8e8e8, .3, .4), rz=math.atan2((wc - wa).y, (wc - wa).x))
    for s in (-1, 1):
        pp = q + (wc - wa).normalized() * s * (wc - wa).length * .22 + wn * 4.0
        b.cyl((pp.x, pp.y, 0), .25, 4.4, M('B1Canopy', 0xe8e8e8, .3, .4), 8)
    b.done('st_marys_details', rt)
    letters(rt, '응급의료센터', 1.4, wing, 5.6, ER_RED(), out=9.6)

def east_apartments(rt, P):
    for i in APTS:
        p = P[i]; poly = _ccw([tuple(v) for v in p['hull']])
        L, W, ang, m = _rect_of(poly)
        H = p['z1'] - p['z0']; floors = max(10, int(H / 2.8) - 1)
        apartment(rt, f'east_apt_{i}', m.x, m.y, ang, L, floors, rnd=random.Random(f'ea{i}'), D=max(10.0, min(W, 15.0)),
                  dong=str(1 + APTS.index(i)), brand='YEOUIDO', front=random.Random(i).choice(['apt_white', 'apt_cream']))
    for i in LOWFIX:
        p = P[i]; poly = _ccw([tuple(v) for v in p['hull']]); H = p['z1'] - p['z0']; rnd = random.Random(f'lf{i}')
        if H > 20: office(rt, f'east_low_{i}', poly, max(4, int((H - 6) / 3.8)), 'stone_beige', rnd, fh=3.8, lobby_h=6.0)
        else: lowrise(rt, f'east_low_{i}', poly, max(2, int(H / 3.6)), 'stone_grey', rnd)

def build(rt, F):
    """F: GPT facade records by name. Returns the footprints that replace GPT geometry."""
    P = {p['id']: p for p in json.load(open(PARTS))}
    feet = []
    tp = [tuple(v) for v in F['하나증권빌딩']['hull']]; tp_tower(rt, tp); feet.append(tp)
    po = [tuple(v) for v in F['여의도우체국']['hull']]; post_tower(rt, po); feet.append(po)
    richensia(rt, P[RICH_A]['hull'], P[RICH_B]['hull'], P[RICH_LINK]['hull'])
    st_marys(rt, P[MARY_MAIN]['hull'], P[MARY_WING]['hull'])
    east_apartments(rt, P)
    for i in (RICH_A, RICH_B, RICH_LINK, MARY_MAIN, MARY_WING, *APTS, *LOWFIX, *DROP): feet.append([tuple(v) for v in P[i]['hull']])
    for rec in a_yd_kit.BLDG or []:
        if rec['name'] == 'st_marys_main': rec['sign'] = '성모병원'
        if rec['name'].startswith('east_low_'): rec['title'] = random.Random(rec['name']).choice(['여의도빌딩', '한강빌딩'])
    print('BATCH1 footprints', len(feet))
    return feet
