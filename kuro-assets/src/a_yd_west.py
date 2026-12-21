"""West Yeouido (서여의도) rebuilt on the GPT file's OSM footprints, for merge_gpt.py.

The GPT file had West Yeouido as plain blue boxes. Every building footprint there (yd_west_parts.json, extracted from
the GPT meshes, convex outlines in GPT metres) is rebuilt here at its real place and height:
  - National Assembly Library (국회도서관): granite block with a colonnade of square granite piers and a deep cornice,
    to the right of the main hall as the Assembly faces the city
  - Members' Office Building (국회의원회관): the grey granite wings left of the main hall
  - Sarangjae (사랑재): the hanok guest house by the river, tiled hip roof with lifted eaves
  - KBS: the main building (본관, 7 floors, light stone, KBS letters and a mast on the roof), the new building
    (신관, 9 floors) and the curved glass KBS Hall, the media lab blocks along the west road
  - Yoido Full Gospel Church (여의도순복음교회): white round sanctuary with ribs and a low dome, a cross tower
    with the red neon cross Korean churches light at night, and its annexes
  - the office and officetel grid between the Assembly and Yeouido Park: kit towers in stone and glass, lobbies,
    rooftops, signs
  - Yunjung-ro (윤중로): the cherry trees that line the river road round the Assembly, with lamps
Positions come from the GPT/OSM footprints; the identification of the big ones was checked against published
coordinates (Assembly 37.53200 126.91407, Assembly Library 37.53117 126.91717, KBS 37.5248 126.9169, 63 Building and
FKI Tower for the fit) and the Encyclopedia of Korean Culture layout (library right of the hall, members' offices left).
"""
import os, json, math, random
import bpy
from mathutils import Vector
from kit import text
from a_yd_kit import *
import a_yd_kit

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = os.path.join(HERE, 'yd_west_parts.json')

LIB = {8}; MEMBERS = {10, 12, 13}; MEMBERS_LINK = {11}
KBS_MAIN = {28}; KBS_HALL = {107}; KBS_NEW = {20, 21, 22}; KBS_PLAZA = {23, 24}; KBS_LAB = {0, 2, 25, 26, 108}
CHURCH = {37}; CHURCH_TOWER = {36}; CHURCH_ANNEX = {30, 31, 32, 33, 34, 35, 38, 39}
SARANG = {4}; COMPOUND = {1, 3, 5, 6, 7, 9, 14}
TITLES = ['대하빌딩', '금산빌딩', '극동VIP빌딩', '맨하탄빌딩', '정우빌딩', '여의도빌딩', '한서빌딩', '태흥빌딩', '용산빌딩',
          '삼보빌딩', '중앙빌딩', '아시아빌딩', '진미파라곤', '렉싱턴', '에이스빌딩', '시티플라자', '하나빌딩', '여의도파크센터']
BRANDS = ['국민일보', 'KBS미디어', '한국방송회관', '대한변호사협회', '한국경제인협회', '세무법인', '한국노동연구원', '여의도한의원',
          '방송회관', '대한의사협회', '한국건설기술인협회', '한국기자협회', '서울보증', '대한적십자', '']

GRANITE = lambda: M('WGranite', 0xb2aea6, 0, .58)
GRANITE_D = lambda: M('WGraniteDark', 0x7e7b76, 0, .55)
WHITE = lambda: M('WChurchWhite', 0xe9e6de, 0, .5)
TILEROOF = lambda: M('WGiwa', 0x3a3d40, 0, .7)
WOOD = lambda: M('WDancheong', 0x6b3a28, 0, .6)
PLASTER = lambda: M('WHanokWall', 0xefe9dc, 0, .8)
NEON_RED = lambda: M('WNeonCross', 0xff2a2a, 0, .4, emit=0xff2020, emit_s=28)
KBS_BLUE = lambda: M('WKbsBlue', 0x1f4fbf, 0, .4, emit=0x3a6cff, emit_s=6)
GLASS = lambda: M('WHallGlass', 0x4f6a7a, .8, .1)

def _c(poly): return Vector((sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly)))
def _main_edge(poly):
    best = None
    for i in range(len(poly)):
        a, c = Vector(poly[i]), Vector(poly[(i + 1) % len(poly)])
        if best is None or (c - a).length > (best[1] - best[0]).length: best = (a, c)
    return best
def _ccw(poly):
    s = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
    return poly if s > 0 else poly[::-1]
def _simplify(poly, tol=1.5):
    """drop near-collinear points of a convex hull so the kit gets clean walls"""
    out = list(poly); changed = True
    while changed and len(out) > 4:
        changed = False
        for i in range(len(out)):
            a, b, c = Vector(out[i - 1]), Vector(out[i]), Vector(out[(i + 1) % len(out)])
            e = c - a
            if e.length < 1e-6: continue
            d = abs(e.x * (b.y - a.y) - e.y * (b.x - a.x)) / e.length
            if d < tol or (b - a).length < 2.0: out.pop(i); changed = True; break
    return out

def sign_on(parent, s, size, poly, z, m, out=.6):
    """letters on the longest wall, facing out"""
    a, c = _main_edge(poly); e = c - a; nrm = Vector((e.y, -e.x)).normalized()
    if (a - _c(poly)).dot(nrm) < 0: nrm = -nrm
    mid = (a + c) / 2 + nrm * out
    t = text('wsign_' + s, s, size, (mid.x, mid.y, z), m, parent, .25)
    t.rotation_euler = (math.pi / 2, 0, math.atan2(nrm.y, nrm.x) + math.pi / 2)
    return t

def library(rt, poly, H=30.0):
    """국회도서관: a granite block behind a ring of square piers carrying a deep cornice"""
    rnd = random.Random('lib')
    ob, z = office(rt, 'assembly_library', inset(poly, 4.0), 6, 'stone_grey', rnd, fh=3.7, lobby_h=7.5)
    b = B(); G = GRANITE()
    ring = inset(poly, .5)
    for i in range(len(ring)):
        a, c = Vector(ring[i]), Vector(ring[(i + 1) % len(ring)]); L = (c - a).length
        n = max(2, int(L / 6.2))
        for k in range(n + 1):
            p = a + (c - a) * (k / n)
            b.box((p.x, p.y, (z + 1.2) / 2), (1.3, 1.3, z + 1.2), G, rz=math.atan2((c - a).y, (c - a).x))
    b.prism(inset(poly, -1.2), z + 1.2, z + 3.4, (G, (8, 2)), cap=GRANITE_D())
    b.prism(inset(poly, -.2), 0, .9, (GRANITE_D(), (8, 1)), cap=G)          # stylobate
    b.done('assembly_library_colonnade', rt)
    sign_on(rt, '국회도서관', 2.2, inset(poly, -1.3), z + 2.3, M('WGoldLetters', 0xd7b46a, .9, .3, emit=0xffd890, emit_s=2.5))

def hanok(rt, poly, name):
    """사랑재: stone platform, timber posts, white walls, a grey-tiled hip roof with lifted eave corners"""
    b = B(); pl = inset(poly, 2.0)
    b.prism(inset(poly, .5), 0, 1.4, (GRANITE(), (6, 1)), cap=GRANITE())
    b.prism(pl, 1.4, 4.8, (PLASTER(), (6, 2)))
    for (x, y) in pl: b.box((x, y, 3.1), (.45, .45, 3.4), WOOD())
    for i in range(len(pl)):         # posts along the walls and a beam under the eaves
        a, c = Vector(pl[i]), Vector(pl[(i + 1) % len(pl)])
        n = max(1, int((c - a).length / 3.2))
        for k in range(1, n): p = a + (c - a) * (k / n); b.box((p.x, p.y, 3.1), (.32, .32, 3.4), WOOD())
    b.prism(inset(pl, -.15), 4.6, 5.0, (WOOD(), (6, 1)))
    eave = inset(pl, -2.6); ctr = _c(pl); ridge_h = 9.2
    a, c = _main_edge(pl); ax = (c - a).normalized(); half = (c - a).length * .32
    r0, r1 = ctr - ax * half, ctr + ax * half
    T = TILEROOF()
    for i in range(len(eave)):        # each roof slope runs from an eave edge up to the ridge, corners lifted
        p, q = Vector(eave[i]), Vector(eave[(i + 1) % len(eave)])
        rp = r0 if (p - r0).length < (p - r1).length else r1
        rq = r0 if (q - r0).length < (q - r1).length else r1
        P = (p.x, p.y, 5.6); Q = (q.x, q.y, 5.6)
        if rp == rq: b.face([P, Q, (rp.x, rp.y, ridge_h)], [(0, 0), (1, 0), (.5, 1)], T)
        else: b.face([P, Q, (rq.x, rq.y, ridge_h), (rp.x, rp.y, ridge_h)], [(0, 0), (1, 0), (1, 1), (0, 1)], T)
        b.box((p.x, p.y, 5.9), (.6, .6, .6), T)        # lifted corner
    b.beam((r0.x, r0.y, ridge_h), (r1.x, r1.y, ridge_h), (0, 0, 1), .6, .6, T)
    b.done(name, rt)

def church(rt, poly, tower_poly):
    """여의도순복음교회: a white round sanctuary, ribbed, under a low dome; a cross tower with a red neon cross"""
    b = B(); W = WHITE(); ctr = _c(poly)
    H = 24.0
    b.prism(poly, 0, H, (W, (10, 6)), cap=None)
    for (x, y) in poly:                                  # vertical ribs round the drum
        n = Vector((x - ctr.x, y - ctr.y, 0)).normalized()
        b.beam((x + n.x * .5, y + n.y * .5, 0), (x + n.x * .5, y + n.y * .5, H + 1.0), n, 1.1, .9, W)
    b.prism(inset(poly, -1.0), H, H + 1.4, (W, (10, 1)))
    rings = [(1.0, H + 1.4), (.92, H + 4.0), (.78, H + 6.6), (.58, H + 8.6), (.32, H + 9.8), (.0, H + 10.3)]
    D = M('WDomeRoof', 0xc8cbc6, 0, .62)
    for (s0, z0), (s1, z1) in zip(rings[:-1], rings[1:]):
        P0 = [(ctr.x + (x - ctr.x) * s0, ctr.y + (y - ctr.y) * s0, z0) for x, y in poly]
        P1 = [(ctr.x + (x - ctr.x) * s1, ctr.y + (y - ctr.y) * s1, z1) for x, y in poly]
        for i in range(len(poly)):
            j = (i + 1) % len(poly)
            b.face([P0[i], P0[j], P1[j], P1[i]], [(0, 0), (1, 0), (1, 1), (0, 1)], D)
    lobby(b, inset(poly, -.1), 0, 5.0, random.Random('church'))
    b.done('church_sanctuary', rt)
    t = _c(tower_poly); tb = B()
    tb.box((t.x, t.y, 21), (6, 6, 42), W)
    tb.box((t.x, t.y, 44.5), (1.0, 1.0, 9), NEON_RED())
    tb.box((t.x, t.y, 46.2), (5.2, 1.0, 1.0), NEON_RED())
    tb.done('church_cross_tower', rt)
    sign_on(rt, '여의도순복음교회', 2.4, poly, H - 3.0, M('WChurchLetters', 0x2a3c8c, 0, .4, emit=0xe8f0ff, emit_s=3))

def kbs_main(rt, poly):
    rnd = random.Random('kbs')
    ob, z = office(rt, 'kbs_main', poly, 7, 'stone_beige', rnd, fh=4.4, lobby_h=6.5)
    sign_on(rt, 'KBS', 7.0, poly, z + 4.2, KBS_BLUE(), out=-6)
    a, c = _main_edge(poly); m = (a + c) / 2 * .5 + _c(poly) * .5
    b = B(); S = M('WMastSteel', 0xd8d8d8, .8, .35); R = M('WMastRed', 0xd02020, 0, .5)
    for k in range(4):                                   # a lattice broadcast mast on the roof
        z0, z1 = z + k * 9, z + (k + 1) * 9; w0, w1 = 3.0 - k * .6, 3.0 - (k + 1) * .6
        for sx, sy in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
            b.beam((m.x + sx * w0, m.y + sy * w0, z0), (m.x + sx * w1, m.y + sy * w1, z1), (sx, sy, 0), .25, .25, S if k % 2 else R)
    b.cyl((m.x, m.y, z + 36), .25, 10, S, 6)
    b.done('kbs_mast', rt)

def kbs_hall(rt, poly):
    b = B(); G = GLASS()
    b.prism(poly, 0, 22.0, (fmat('cw_blue'), TILE['cw_blue']), cap=fmat('roof'))
    b.prism(inset(poly, -2.0), 22.0, 23.2, (M('WHallFascia', 0xd6d8da, .6, .3), (12, 1)), cap=M('WHallFascia', 0xd6d8da, .6, .3))
    lobby(b, poly, 0, 6.0, random.Random('kbshall'))
    b.done('kbs_hall', rt)
    sign_on(rt, 'KBS홀', 3.0, poly, 18.0, KBS_BLUE(), out=-1.5)

def west(rt, parts=None, trees=True):
    """build West Yeouido under rt; returns the footprints (convex outlines) that replace GPT geometry"""
    P = {p['id']: p for p in (parts or json.load(open(PARTS)))}
    feet = []
    def poly_of(i): return _simplify(_ccw([tuple(v) for v in P[i]['hull']]))
    def height(i): return max(6.0, P[i]['z1'] - 12.0)
    for i, p in P.items():
        poly = poly_of(i); feet.append(poly)
        h = height(i); rnd = random.Random(f'w{i}')
        if i in LIB: library(rt, poly)
        elif i in MEMBERS:
            office(rt, f'assembly_members_office_{i}', poly, 9, 'stone_grey', rnd, fh=4.0, lobby_h=6.0)
            if i == 13: sign_on(rt, '국회의원회관', 2.0, poly, 7.0, M('WGoldLetters', 0xd7b46a, .9, .3, emit=0xffd890, emit_s=2.5))
        elif i in MEMBERS_LINK: lowrise(rt, f'assembly_members_link_{i}', poly, 3, 'stone_grey', rnd)
        elif i in SARANG: hanok(rt, poly, 'sarangjae')
        elif i in KBS_MAIN: kbs_main(rt, poly)
        elif i in KBS_HALL: kbs_hall(rt, poly)
        elif i in KBS_NEW: office(rt, f'kbs_new_{i}', poly, 8, 'cw_silver', rnd, fh=4.2, lobby_h=6.0)
        elif i in KBS_PLAZA: lowrise(rt, f'kbs_studio_{i}', poly, 2, 'stone_beige', rnd)
        elif i in KBS_LAB:
            office(rt, f'kbs_lab_{i}', poly, max(2, int((h - 6) / 4)), 'stone_beige', rnd, fh=4.0, lobby_h=5.0) if h > 12 else lowrise(rt, f'kbs_lab_{i}', poly, 3, 'stone_beige', rnd)
        elif i in CHURCH: church(rt, poly, poly_of(next(iter(CHURCH_TOWER))))
        elif i in CHURCH_TOWER: pass
        elif i in CHURCH_ANNEX:
            if h > 14: office(rt, f'church_annex_{i}', poly, max(3, int((h - 6) / 3.8)), 'stone_beige', rnd, fh=3.8, lobby_h=6.0)
            else: lowrise(rt, f'church_annex_{i}', poly, 3, 'stone_beige', rnd)
        elif i in COMPOUND:
            if h > 14: office(rt, f'assembly_annex_{i}', poly, max(3, int((h - 6) / 4)), 'stone_grey', rnd, fh=4.0, lobby_h=6.0)
            else: lowrise(rt, f'assembly_annex_{i}', poly, 2, 'stone_grey', rnd)
        elif h < 13 or p['area'] < 160:
            lowrise(rt, f'west_low_{i}', poly, max(2, int(h / 3.6)), rnd.choice(['stone_beige', 'stone_grey', 'stone_red', 'cw_dark']), rnd)
        else:
            style = rnd.choice(['stone_beige', 'stone_grey', 'stone_red', 'stone_amber', 'cw_blue', 'cw_silver', 'cw_dark', 'cw_bronze'])
            floors = max(4, int(round((h - 8) / 3.8)))
            pod = ('cw_dark', 1) if p['area'] > 1200 and rnd.random() < .4 else None
            office(rt, f'west_{i}', poly, floors, style, rnd, fh=3.8, lobby_h=8.0 if not pod else 8.0, podium=pod)
        if a_yd_kit.BLDG and a_yd_kit.BLDG[-1]['name'].endswith(f'_{i}') and a_yd_kit.BLDG[-1]['name'].startswith(('west_', 'church_annex_', 'kbs_')):
            r2 = random.Random(f't{i}')
            a_yd_kit.BLDG[-1]['title'] = r2.choice(TITLES) if a_yd_kit.BLDG[-1]['name'].startswith('west_') else ('여의도순복음교회 교육관' if 'church' in a_yd_kit.BLDG[-1]['name'] else 'KBS')
            a_yd_kit.BLDG[-1]['brand'] = r2.choice(BRANDS) if a_yd_kit.BLDG[-1]['name'].startswith('west_') else ''
    return feet

# Yunjung-ro (윤중로): the river road round the Assembly, from the west tip past the Seogang Bridge landing
YUNJUNG = [(-3340, 1518), (-3233, 1456), (-3138, 1467), (-2991, 1464), (-2823, 1444), (-2699, 1405), (-2575, 1366),
           (-2508, 1354), (-2463, 1354), (-2238, 1259), (-2013, 1135)]
CHERRY = lambda: M('WCherryAutumn', 0x9a4630, 0, .85, tex='grass_col.jpg', ntex='grass_nrm.jpg', nstr=1.0)
CHERRY2 = lambda: M('WCherryAutumn2', 0xb07a3c, 0, .85, tex='grass_col.jpg', ntex='grass_nrm.jpg', nstr=1.0)
CHERRY3 = lambda: M('WCherryAutumn3', 0x7f8046, 0, .85, tex='grass_col.jpg', ntex='grass_nrm.jpg', nstr=1.0)

def cherry_fn(seed, leaf):
    def f(b):
        rnd = random.Random(seed)
        b.cyl((0, 0, 0), .26, 2.6, BARK(), 7, top=False, r2=.2)
        for k in range(4):                                  # the low, wide spread of an old Yoshino cherry
            a = k * 1.57 + rnd.uniform(-.3, .3)
            b.beam((0, 0, 2.4), (math.cos(a) * 2.2, math.sin(a) * 2.2, 4.4), (0, 0, 1), .22, .22, BARK())
        a_yd_kit._blob(b, (0, 0, 5.0), 3.6, leaf, rnd, sq=.6)
        for k in range(6):
            a = rnd.uniform(0, 6.28); d = 2.6
            a_yd_kit._blob(b, (math.cos(a) * d, math.sin(a) * d, 4.6 + rnd.uniform(-.4, .6)), rnd.uniform(1.8, 2.5), leaf, rnd, 8, 5)
    return f

def yunjung(rt, scene, depsgraph):
    """cherry trees on both sides of the river road, found by casting rays across it"""
    import a_yd_kit as K
    K.reset_protos()
    road = ('asphalt', 'white', 'yellow', 'kerb', 'median', 'tactile')
    n_tree = n_lamp = 0; rnd = random.Random('yunjung'); placed = []
    for (ax, ay), (bx, by) in zip(YUNJUNG[:-1], YUNJUNG[1:]):
        a, c = Vector((ax, ay)), Vector((bx, by)); L = (c - a).length; u = (c - a) / L; nrm = Vector((-u.y, u.x))
        s = 0.0
        while s < L:
            p = a + u * s; s += 8.5
            hits = []
            for k in range(-45, 46):
                q = p + nrm * k
                zz = 200.0
                for _ in range(4):        # look through GPT's trees and shrubs to the ground under them
                    ok, loc, _, _, ob, _ = scene.ray_cast(depsgraph, Vector((q.x, q.y, zz)), Vector((0, 0, -1)))
                    if not ok or not ob.name.startswith(('공원 수목', '관목', '가로수')): break
                    zz = loc.z - .05
                hits.append((k, ob.name if ok else '', loc.z if ok else 0))
            onroad = [k for k, nm, z in hits if nm.startswith(road)]
            if not onroad: continue
            # the road span nearest the polyline
            lo = hi = min(onroad, key=abs)
            while lo - 1 in onroad: lo -= 1
            while hi + 1 in onroad: hi += 1
            for side, edge in ((-1, lo), (1, hi)):
                k = edge + side * 4
                nm, z = next(((n, zz) for kk, n, zz in hits if kk == k), ('', 0))
                if not nm.startswith(('Seoul • terrain', 'lawn', 'walk', '잔디')) or not 10.5 < z < 18: continue
                q = p + nrm * k
                if any((q - o).length < 6.5 for o in placed): continue
                placed.append(q)
                key = f'cherry{rnd.randint(0, 3)}'
                inst(key, cherry_fn(key, (CHERRY, CHERRY2, CHERRY3, CHERRY)[int(key[-1])]()), rt, (q.x, q.y, z - rt.location.z), rnd.uniform(0, 6.28), rnd.uniform(1.05, 1.35), name=f'yunjung_{key}')
                n_tree += 1
                if n_tree % 4 == 0:
                    lo_ = inst('lamp', lamp_fn, rt, (q.x - nrm.x * side * 2.0, q.y - nrm.y * side * 2.0, z - rt.location.z), math.atan2(-nrm.y * side, -nrm.x * side), name='yunjung_lamp')
                    n_lamp += 1
    print('YUNJUNG trees', n_tree, 'lamps', n_lamp)
