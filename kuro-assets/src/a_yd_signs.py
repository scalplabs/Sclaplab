"""Yeouido signage pass: the signs that hang on every building, in Korean, in a GLB of its own
(ka_set_yeouido_signs, same origin as the island). It reads yd_buildings.json, which island() writes while it builds.

  office towers   lit company name near the top on two faces (securities firms, banks, media), a stone name plinth
                  with the building name and road address at the entrance, lit shop fascias round the podium shops,
                  and on the smaller office blocks the tenants' window lettering and a stacked vertical sign
  low-rise strips a lit fascia over every shop bay, window lettering on the upper floors (academies, clinics,
                  accountants, gyms...), and a tall stacked vertical sign at a corner, the classic Korean street look
  apartments      the complex name in big Korean letters on both end walls (Sibeom, Samik, Hanyang...)
Text uses WenQuanYi Zen Hei (GPL with font exception) for Hangul; identical strings share one mesh."""
import sys, os, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from a_yd_kit import *
from a_yd_kit import _edges
from lm_common import run
from mathutils import Vector

FONT_PATHS = ['/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc', '/System/Library/Fonts/AppleSDGothicNeo.ttc']
BLDG_JSON = os.environ.get('SIGNS_JSON') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yd_buildings.json')

FIRMS = ['한국투자증권', '미래에셋증권', 'NH투자증권', 'KB증권', '신한투자증권', '하나증권', '삼성증권', '키움증권', '교보증권',
         '메리츠증권', '대신증권', '유안타증권', 'IBK투자증권', '현대차증권', 'DB금융투자', '한화투자증권', 'SK증권', '우리은행',
         '하나은행', 'KB국민은행', 'IBK기업은행', '금융투자협회', '코스콤', '한국경제', '매일경제', '산업은행']
BNAME = ['대한', '동양', '삼덕', '유화', '금산', '신송', '중앙', '태양', '한성', '선진', '동화', '명지', '대영', '신동', '정우', '남중', '화재', '극동', '여의']
BSUF = ['빌딩', '타워', '센터', '빌딩', '빌딩', '플라자']
ROADS = ['여의대로', '국제금융로', '의사당대로', '여의나루로', '여의공원로', '여의동로', '은행로', '63로']
SHOPS = ['김밥나라', '한우마을', '전주국밥', '편의점 24', '온누리약국', '커피', '베이커리', '밝은안경', '휴대폰', '여의도부동산', '꽃집',
         '네일', '헤어살롱', '분식', '치킨', '중화요리', '순대국', '칼국수', '돈까스', '초밥', '샐러드', '세탁소', '문구', '설렁탕',
         '감자탕', '삼겹살', '횟집', '떡볶이', '서점', '은행 ATM', '수제버거', '쌀국수', '카페', '빵집']
UPPER = ['영어학원', '수학학원', '연세치과', '피부과', '내과', '한의원', '정형외과', '안과', '세무회계', '법무사', '변호사사무소',
         '공인중개사', '필라테스', '헬스클럽', '스터디카페', '노래연습장', '당구장', 'PC방', '태권도', '요가', '이비인후과', '소아과',
         '보험', '여행사', '어학원', '미술학원', '골프연습장']
BLADE = ['치과', '한의원', '노래방', '학원', '약국', '내과', 'PC방', '당구장', '피부과', '헬스', '안과', '모텔']
APT_KO = {'SIBEOM': '시범', 'SAMIK': '삼익', 'SAMBU': '삼부', 'DAEKYO': '대교', 'GONGJAK': '공작', 'MOKHWA': '목화',
          'HANYANG': '한양', 'EUNHA': '은하', 'GWANGJANG': '광장', 'MISEONG': '미성', 'JANGMI': '장미'}
PANEL = [0xc8231e, 0x1d4fa3, 0x1d7d4e, 0xe28a12, 0x1f2a44, 0x6a2b8c, 0x0f6f7a, 0xb5121b]

_FONT = [None]
def font():
    if _FONT[0] is None:
        for p in FONT_PATHS:
            if os.path.exists(p): _FONT[0] = bpy.data.fonts.load(p); break
    return _FONT[0]

_TXT = {}
def text_mesh(s, size, m):
    """flat text as a mesh, shared by every copy of the same string, size and material"""
    key = (s, round(size, 3), m.name)
    if key in _TXT: return _TXT[key]
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.resolution_u = 2; cu.extrude = 0.0; f = font()
    if f: cu.font = f
    # convert in a scratch scene of its own: evaluating the main scene once per string is very slow in a big city
    sc = bpy.data.scenes.get('_textbake') or bpy.data.scenes.new('_textbake')
    ob = bpy.data.objects.new('t', cu); sc.collection.objects.link(ob)
    with bpy.context.temp_override(scene=sc, view_layer=sc.view_layers[0]):
        dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob, do_unlink=True); bpy.data.curves.remove(cu)
    me.materials.clear(); me.materials.append(m); me.name = 'sign_' + s[:12]
    _TXT[key] = me
    return me

def put(rt, s, size, m, loc, face, name='sign'):
    """text standing on a wall whose outward normal is face (2D), centred on loc"""
    me = text_mesh(s, size, m); o = bpy.data.objects.new(name, me); link(o, rt)
    o.location = loc; o.rotation_euler = (math.pi / 2, 0, math.atan2(face[1], face[0]) + math.pi / 2)
    return o

def emit(col, s=3.0, name=None):
    return M(name or f'SignLit{col:06x}', col, 0, .35, emit=col, emit_s=s)

WHITE_LIT = lambda: M('SignLetterWhite', 0xffffff, 0, .35, emit=0xfff8ee, emit_s=4.5)
GOLD = lambda: M('PlaqueGold', 0xc9a55a, 1, .3)
GRANITE = lambda: M('PlaqueGranite', 0x2a2a2c, 0, .25, coat=.5)

def vertical(s): return '\n'.join(list(s.replace(' ', '')))

def signs(rt, records=None):
    reset_protos(); rnd = random.Random(1220)
    B_ = records if records is not None else json.load(open(BLDG_JSON))
    pan = B()       # every sign backing panel goes into one mesh
    n_txt = 0
    for bd in B_:
        r = random.Random(bd['name'])
        if bd['k'] == 'office':
            poly = [Vector(p) for p in bd['poly']]; top = [Vector(p) for p in bd['top']]; z = bd['z']
            edges = sorted(_edges(top), key=lambda e: -e[4])
            assembly = bd['name'].startswith('assembly')
            # company name near the top, on the two longest faces
            if not bd['sign'] and not assembly and z > 36 and bd.get('brand', 1):
                firm = bd.get('brand') or r.choice(FIRMS); col = r.choice([0xffffff, 0xffffff, 0x2f7bff, 0xff8a1a, 0x23c06b])
                m = WHITE_LIT() if col == 0xffffff else emit(col, 5)
                for a, c, eh, nrm, L in edges[:2]:
                    sz = min(3.2, L * .065); mid = (a + c) / 2 + nrm * .4
                    put(rt, firm, sz, m, (mid.x, mid.y, z - 3.4), nrm); n_txt += 1
            # stone name plinth in front of the main face
            a, c, eh, nrm, L = sorted(_edges(poly), key=lambda e: -e[4])[0]
            off = 10.0 if bd['podium'] else 4.5
            mid = (a + c) / 2 + nrm * off + eh * (L * .28)
            nm = bd.get('title') or {'assembly_members_office': '국회의원회관', 'assembly_library': '국회도서관', 'assembly_hall2': '국회 의정관'}.get(bd['name'], r.choice(BNAME) + r.choice(BSUF))
            rz = math.atan2(eh.y, eh.x)
            pan.box((mid.x, mid.y, .75), (max(3.2, len(nm) * .62), .55, 1.5), GRANITE(), rz=rz)
            put(rt, nm, .48, GOLD(), (mid.x + nrm.x * .29, mid.y + nrm.y * .29, 1.05), nrm)
            put(rt, f'{r.choice(ROADS)} {r.randint(2, 140)}', .22, GOLD(), (mid.x + nrm.x * .29, mid.y + nrm.y * .29, .55), nrm); n_txt += 2
            # podium shops: a lit fascia per bay
            if bd['podium']:
                for a, c, eh, nrm, L in _edges([Vector(p) for p in bd['podium']]):
                    nb = max(1, int(L / 7.5)); bw = L / nb; rz = math.atan2(eh.y, eh.x)
                    for k in range(nb):
                        if r.random() < .25: continue
                        p = a + eh * (bw * (k + .5)) + nrm * .22; col = r.choice(PANEL)
                        pan.box((p.x, p.y, 4.65), (bw * .82, .16, 1.0), emit(col, .9, f'SignPanel{col:06x}'), rz=rz)
                        put(rt, r.choice(SHOPS), .66, WHITE_LIT(), (p.x + nrm.x * .1, p.y + nrm.y * .1, 4.62), nrm); n_txt += 1
            # smaller office blocks: tenants' window lettering and one stacked vertical sign
            elif z <= 56 and not assembly:
                n_txt += upper_floors(rt, pan, poly, 8.0, 4.0, z, r)
        elif bd['k'] == 'low':
            poly = [Vector(p) for p in bd['poly']]; z = bd['z']
            for a, c, eh, nrm, L in _edges(poly):
                nb = max(1, int(round(L / 7.5))); bw = L / nb; rz = math.atan2(eh.y, eh.x)
                for k in range(nb):
                    p = a + eh * (bw * (k + .5)) + nrm * .2; col = r.choice(PANEL)
                    pan.box((p.x, p.y, 3.95), (bw * .86, .16, .9), emit(col, .9, f'SignPanel{col:06x}'), rz=rz)
                    put(rt, r.choice(SHOPS), .62, WHITE_LIT(), (p.x + nrm.x * .1, p.y + nrm.y * .1, 3.93), nrm); n_txt += 1
            n_txt += upper_floors(rt, pan, poly, 8.4, 3.6, z, r)
        elif bd['k'] == 'apt':
            ko = APT_KO.get(bd['brand'])
            if not ko: continue
            cr, sr = math.cos(bd['rz']), math.sin(bd['rz'])
            for sx in (-1, 1):
                lx, ly = sx * (bd['L'] / 2 + .08), -1.0
                x, y = bd['cx'] + lx * cr - ly * sr, bd['cy'] + lx * sr + ly * cr
                face = (sx * cr, sx * sr)
                put(rt, ko, 2.6, M('AptNameKo', 0x2b4f73, 0, .5), (x, y, bd['H'] - 15.0), face); n_txt += 1
    pan.done('yd_sign_panels', rt)
    if bpy.data.scenes.get('_textbake'): bpy.data.scenes.remove(bpy.data.scenes['_textbake'])
    print('SIGN TEXTS', n_txt, 'UNIQUE MESHES', len(_TXT))
    rest(0)

def upper_floors(rt, pan, poly, z0, fh, ztop, r):
    """window lettering on the floors above the shops, and a stacked vertical sign on one corner"""
    n = 0
    for a, c, eh, nrm, L in _edges(poly):
        if L < 10: continue
        f = 0
        while z0 + (f + 1) * fh <= ztop - .5 and f < 6:
            if r.random() < .55:
                col = r.choice([0xffd34a, 0x6fd3ff, 0xff6b6b, 0x8bff9a, 0xffffff])
                p = a + eh * (L * r.uniform(.3, .7)) + nrm * .55      # stands proud of the piers and fins
                put(rt, r.choice(UPPER), min(1.1, L * .05), emit(col, 3.0, f'WindowLetter{col:06x}'), (p.x, p.y, z0 + f * fh + fh * .55), nrm); n += 1
            f += 1
    # stacked vertical sign standing out from the first long face, one coloured box per floor
    edges = sorted(_edges(poly), key=lambda e: -e[4])
    a, c, eh, nrm, L = edges[0]
    base = a + eh * 1.2 + nrm * .7; rz = math.atan2(eh.y, eh.x)
    f = 0
    while z0 + (f + 1) * fh <= ztop - .3 and f < 6:
        col = r.choice(PANEL); zc = z0 + f * fh + fh / 2
        pan.box((base.x, base.y, zc), (.26, 1.0, fh - .25), emit(col, 1.1, f'SignPanel{col:06x}'), rz=rz)
        word = vertical(r.choice(BLADE))
        for sd in (-1, 1):   # lettering on both broad faces (they face along the wall)
            p = base + eh * sd * .14
            put(rt, word, .5 if len(word) < 6 else .42, WHITE_LIT(), (p.x, p.y, zc), (eh.x * sd, eh.y * sd)); n += 1
        f += 1
    return n

signs.keep_origin = True
ASSETS = {'ka_set_yeouido_signs': signs}
if __name__ == '__main__': run(ASSETS)
