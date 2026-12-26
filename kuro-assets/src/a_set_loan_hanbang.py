"""Walk-in sets: a loan-shark office, and a Korean herbal medicine clinic.
ka_set_loan_office: KURO 캐피탈 사무실 (about 7 x 6 m): dark wood panelling, a heavy desk with a leather executive chair,
  a walk-in steel safe with a dial and stacks of fictional KURO banknotes, a leather sofa set with a low glass table and
  an ashtray, a glowing fish tank, venetian blinds over a night skyline, a putter and golf balls, a framed calligraphy
  scroll, a ceiling fan.  Clips: 'illuminate', 'safe' (safe door swings open), 'fan'.
ka_set_hanbang: KURO 한의원 (about 8 x 6 m): a wall of 120 small herbal drawers with labels, a reception counter with
  herbal packets and a brass scale, a doctor's desk with a pulse cushion, two treatment beds with sliding curtains,
  decoction pouches, a clay herb pot, hanji lantern lights, a wooden lattice screen.
  Clips: 'illuminate', 'drawer' (one herb drawer slides out), 'curtain' (bed curtain slides open).
All names and banknotes are fictional (KURO).  run: python3 a_set_loan_hanbang.py [name ...]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import ImageFont
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall, plant
from a_set_platform_board import sign, glow, exec_chair
from a_set_river_alley import skyline_png

PI = math.pi
OFF = (.001, .001, .001)
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FK = '/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf' if os.path.exists('/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf') else FB

def note_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(196, 170, 110))
    d.rectangle([8, 8, W - 8, H_ - 8], outline=(120, 90, 40), width=6)
    d.ellipse([W * .62, H_ * .18, W * .9, H_ * .82], outline=(120, 90, 40), width=5)
    d.text((W * .3, H_ * .5), '50000', font=ImageFont.truetype(FB, 64), fill=(90, 60, 20), anchor='mm')
    d.text((W * .3, H_ * .2), 'KURO BANK', font=ImageFont.truetype(FB, 30), fill=(90, 60, 20), anchor='mm')

def loan_office(rt):
    X0, X1, Y0, Y1, H = -3.5, 3.5, -3, 3, 3.0
    box('floor', (7, 6, .04), (0, 0, -.02), mat('LO_Floor', 0xffffff, 0, .4, tex='wood_dark_col.jpg', coat=.4), rt)
    box('rug', (3.2, 2.2, .01), (-1.2, -1.0, .005), mat('LO_Rug', 0x4a1a1a, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1.0), rt)
    box('ceiling', (7, 6, .04), (0, 0, H + .02), mat('LO_Ceil', 0x2a2420, 0, .8), rt)
    pan = mat('LO_Panel', 0xffffff, 0, .55, tex='wood_walnut_col.jpg' if os.path.exists(os.path.join(TEX, 'wood_walnut_col.jpg')) else 'wood_dark_col.jpg', coat=.3)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), [(.8, 3.4, .9, 2.5)]), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(5.6, 6.6, 0, 2.2)])):
        wall(nm, a, b, rt, op, z1=H, m=pan, t=.12)
    for o in list(rt.children):
        if o.type == 'MESH' and o.name.startswith('w_'): uv_box(o, 1.2)
    # window with blinds + skyline (window spans x -2.7..-0.1 on back wall)
    skyline_png(os.path.join(TEX, 'ra_skyline.png'))
    plane_uv('skyline', 6, 3, (-1.4, Y1 + 2.5, 1.7), mat('LO_Sky', 0xffffff, 0, 1, emit_tex='ra_skyline.png', emit_s=5, tex='ra_skyline.png'), rt)
    for q in range(28): box(f'blind{q}', (2.6, .02, .045), (-1.4, Y1 - .02, .95 + q * .056), mat('LO_Blind', 0xd8d0c0, .3, .5), rt, rot=(1.25, 0, 0))
    # desk + chair (chair behind desk at +y, faces -y)
    dk = node('desk', rt, (1.2, 1.4, 0))
    box('dk_top', (2.0, .9, .07), (0, 0, .76), M_walnut(), dk)
    box('dk_front', (2.0, .05, .7), (0, -.42, .38), M_walnut(), dk)
    for sx in (-1, 1): box(f'dk_ped{sx}', (.5, .8, .72), (sx * .72, 0, .37), M_walnut(), dk)
    box('dk_blotter', (.7, .45, .006), (0, -.05, .8), mat('LO_Blotter', 0x1a2a1a, 0, .6), dk)
    box('dk_nameplate', (.4, .06, .08), (0, -.32, .84), mat('LO_Brass', 0xc8a050, 1, .25), dk)
    sign('lo_nameplate', ['대표 강만수'], .36, .06, (0, -.352, .84), (200, 160, 80), (30, 20, 10), dk, res=(400, 66), emit=0)
    for q in range(4): box(f'dk_cash{q}', (.16, .07, .03 + q * .01), (-.6 + q * .05, .15 - q * .02, .8 + .01 * q), mat('LO_Note', 0xffffff, 0, .7, tex=_tex('lo_note.jpg', (400, 180), note_tex)), dk, rot=(0, 0, .2 * q))
    cyl('dk_phone', .09, .05, (.65, .1, .82), M_blackgloss(), dk, 16)
    exec_chair('boss_chair', rt, (1.2, 2.2, 0), 0, 0x2a1810, 1.35)
    # safe in right-back corner, facing -x
    sf = node('safe', rt, (X1 - .5, 2.1, 0), (0, 0, -PI / 2))
    steel = mat('LO_Safe', 0x6a6e72, .8, .3, coat=.3)
    box('sf_body_back', (1.0, .08, 1.5), (0, .4, .75), steel, sf)
    for sx in (-1, 1): box(f'sf_side{sx}', (.08, .8, 1.5), (sx * .46, 0, .75), steel, sf)
    box('sf_top', (1.0, .8, .08), (0, 0, 1.46), steel, sf); box('sf_bot', (1.0, .8, .08), (0, 0, .04), steel, sf)
    box('sf_shelf', (.84, .7, .03), (0, .02, .75), steel, sf)
    for q in range(10):
        box(f'sf_stack{q}', (.16, .07, .1), (-.3 + (q % 5) * .15, .1, .82 + (q // 5) * .45 if q < 5 else .13), mat('LO_Note', 0xffffff, 0, .7, tex=_tex('lo_note.jpg', (400, 180), note_tex)), sf)
    for q in range(4): box(f'sf_gold{q}', (.14, .06, .05), (-.25 + q * .16, .15, .1 + .06 * (q % 2)), mat('LO_Gold', 0xe0b040, 1, .2), sf)
    door = node('sf_door', sf, (-.5, -.42, 0))
    box('sf_doorplate', (1.0, .1, 1.48), (.5, 0, .75), steel, door)
    cyl('sf_dial', .1, .04, (.5, -.07, 1.0), M_chrome(), door, 24, rot=(PI / 2, 0, 0))
    for a in (0, PI / 3, 2 * PI / 3): stick(f'sf_spoke{a}', (.5 - .15 * math.cos(a), -.07, .65 - .15 * math.sin(a)), (.5 + .15 * math.cos(a), -.07, .65 + .15 * math.sin(a)), .012, M_chrome(), door, 6)
    sign('lo_safe_brand', ['KURO STEEL'], .3, .06, (.5, -.052, 1.3), (60, 62, 66), (220, 200, 140), door, res=(300, 60), emit=0)
    # sofas facing each other around low table
    sofa_m = mat('PB_Leather1a1410', 0xffffff, 0, .35, tex='leather_black_col.jpg', ntex='leather_black_nrm.jpg', nstr=.5, coat=.3)
    for k, (y, rz) in enumerate(((-.1, PI), (-1.9, 0))):
        so = node(f'sofa{k}', rt, (-1.2, y, 0), (0, 0, rz))
        rbox(f'so{k}_seat', (2.0, .8, .42), (0, 0, .21), sofa_m, so, .06)
        rbox(f'so{k}_back', (2.0, .22, .5), (0, -.32, .62), sofa_m, so, .06)
        for sx in (-1, 1): rbox(f'so{k}_arm{sx}', (.2, .8, .58), (sx * 1.0, 0, .3), sofa_m, so, .06)
    tb = node('lowtable', rt, (-1.2, -1.0, 0))
    box('tb_glass', (1.4, .7, .02), (0, 0, .42), mat('LO_TGlass', 0xffffff, 0, .02, transm=1, alpha=.3), tb)
    box('tb_base', (1.2, .5, .4), (0, 0, .2), M_blackgloss(), tb)
    lathe('ashtray', [(0, 0), (.1, 0), (.11, .04), (.08, .04), (.07, .015), (0, .015)], (.3, .1, .43), mat('LO_Crystal', 0xffffff, 0, .02, transm=1), tb, 20)
    for q in range(3): stick(f'butt{q}', (.27 + q * .02, .08 + q * .02, .455), (.31 + q * .02, .16, .45), .006, mat('LO_Butt', 0xe0c8a0, 0, .7), tb, 6)
    box('tb_contract', (.21, .3, .003), (-.2, 0, .432), mat('LO_Paper', 0xf4f2ec, 0, .8), tb, rot=(0, 0, .2))
    # fish tank on left wall
    ft = node('fishtank', rt, (X0 + .4, .5, 0), (0, 0, PI / 2))
    box('ft_cab', (1.6, .5, .8), (0, 0, .4), M_blackgloss(), ft)
    box('ft_water', (1.5, .4, .6), (0, 0, 1.12), mat('LO_Water', 0x60c0e0, 0, .05, transm=.9, emit=0x1a5a70, emit_s=2), ft)
    box('ft_lid', (1.6, .5, .05), (0, 0, 1.45), M_blackgloss(), ft)
    for q in range(5):
        r = random.Random(q)
        sphere(f'fish{q}', .04, (-.6 + q * .28, r.uniform(-.1, .1), 1.0 + r.uniform(0, .3)), mat(f'LO_Fish{q}', (0xff7020, 0xffd030, 0xff3040)[q % 3], 0, .3, emit=0x401808, emit_s=1), ft, 8, 6, scale=(1.8, .5, .8))
    box('scroll', (1.2, .02, 1.6), (X0 + .07, -1.6, 1.7), mat('LO_Scroll', 0xf0e8d4, 0, .8), rt, rot=(0, 0, PI / 2))
    sign('lo_scroll', ['一', '攫', '千', '金'], 1.4, .9, (X0 + .085, -1.6, 1.7), (240, 232, 212), (20, 15, 10), rt, rot=(0, 0, PI / 2), res=(800, 500), emit=0)
    sign('lo_company', ['KURO 캐피탈'], 1.6, .3, (2.0, Y1 - .07, 2.6), (40, 28, 20), (220, 180, 90), rt, res=(800, 150), emit=1.2)
    stick('putter', (2.6, -2.2, 0), (2.7, -2.0, .9), .008, M_chrome(), rt, 6)
    for q in range(3): sphere(f'golfball{q}', .021, (2.2 + q * .1, -2.4, .021), mat('LO_Ball', 0xf4f4f0, 0, .3), rt, 10, 8)
    fan = node('fan', rt, (-1.2, -1.0, H - .35))
    stick('fan_rod', (-1.2, -1.0, H), (-1.2, -1.0, H - .3), .015, mat('LO_FanBrass', 0xa88040, 1, .3), rt, 6)
    cyl('fan_hub', .1, .12, (0, 0, 0), mat('LO_FanBrass', 0xa88040, 1, .3), fan, 16)
    for q in range(5):
        a = q * 2 * PI / 5
        box(f'fan_blade{q}', (.6, .12, .01), (.38 * math.cos(a), .38 * math.sin(a), -.02), M_walnut(), fan, rot=(0, 0, a))
    lights = node('lights', rt)
    for x, y in ((1.2, 1.4), (-1.2, -1.0), (2.5, -1.8), (-2.6, 1.6)):
        cyl(f'dl{x}{y}', .08, .02, (x, y, H - .01), glow('LO_Down', 0xffd8a0, 220), lights, 16)
    sphere('desklamp', .08, (.4, 1.6, 1.15), glow('LO_DeskLamp', 0xffc070, 90), lights, 10, 6)
    stick('desklamp_pole', (.4, 1.6, .8), (.4, 1.6, 1.1), .01, mat('LO_Brass', 0xc8a050, 1, .25), rt, 6)
    lathe('desklamp_shade', [(0, .12), (.06, .12), (.14, 0), (.13, -.01), (.05, .11), (0, .11)], (.4, 1.6, 1.08), mat('LO_Green', 0x1a5a2a, .3, .2, double=True, coat=.8), rt, 20)
    for x in (X0 + .09, X1 - .09): box(f'wwash{x}', (.03, 5.6, .04), (x, 0, H - .08), glow('LO_Wash', 0xffb070, 14), lights)
    box('wwash_b', (6.6, .03, .04), (0, Y1 - .09, H - .08), glow('LO_Wash', 0xffb070, 14), lights)
    cyl('safe_spot', .08, .02, (X1 - .8, 1.5, H - .01), glow('LO_Down', 0xffd8a0, 220), lights, 16)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(door, 'safe', 'rotation_euler', [(0, (0, 0, 0)), (.5, (0, 0, 0)), (2.5, (0, 0, -1.9)), (D_, (0, 0, -1.9))])
    clip(fan, 'fan', 'rotation_euler', [(0, (0, 0, 0)), (2.0, (0, 0, 2 * PI * 3)), (4.0, (0, 0, 2 * PI * 6))], linear=True)
    return rt

HERBS = ['당귀', '천궁', '감초', '황기', '인삼', '숙지황', '백출', '복령', '진피', '반하', '계지', '작약', '생강', '대추', '맥문동', '오미자', '산약', '구기자', '두충', '우슬']

def drawer_label(name):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(236, 226, 200)); d.rectangle([3, 3, W - 3, H_ - 3], outline=(110, 70, 40), width=3)
        d.text((W / 2, H_ / 2), name, font=ImageFont.truetype(FK, 40), fill=(40, 25, 15), anchor='mm')
    return fn

def hanbang(rt):
    X0, X1, Y0, Y1, H = -4, 4, -3, 3, 3.0
    box('floor', (8, 6, .04), (0, 0, -.02), mat('HB_Floor', 0xffffff, 0, .5, tex='wood_pine_col.jpg', coat=.3), rt)
    box('ceiling', (8, 6, .04), (0, 0, H + .02), mat('HB_Ceil', 0xf0e8d8, 0, .8), rt)
    wm = mat('HB_Wall', 0xece2cc, 0, .85)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), []), ('w_front', (X0, Y0), (X1, Y0), [(.5, 1.6, 0, 2.2)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    for x in (X0 + .07, X1 - .07): box(f'beam_w{x}', (.12, 6, .2), (x, 0, H - .1), M_walnut(), rt)
    for y in (-1.5, 1.5): box(f'beam_c{y}', (8, .16, .16), (0, y, H - .08), M_walnut(), rt)
    # herb drawer wall on back wall (faces -y)
    cab = node('herbcab', rt, (-1.5, Y1 - .3, 0))
    wood = mat('HB_Wood', 0xffffff, 0, .55, tex='wood_walnut_col.jpg' if os.path.exists(os.path.join(TEX, 'wood_walnut_col.jpg')) else 'wood_dark_col.jpg', coat=.3)
    box('cab_body', (3.6, .45, 2.4), (0, .02, 1.2), wood, cab)
    drawers = []
    for r in range(10):
        for c in range(12):
            x = -1.65 + c * .3; z = .25 + r * .22
            dg = node(f'hd{r}_{c}', cab, (x, -.21, z))
            box(f'hd{r}_{c}_f', (.27, .02, .19), (0, 0, 0), mat('HB_Drawer', 0xffffff, 0, .5, tex='wood_pine_col.jpg', coat=.2), dg)
            torus(f'hd{r}_{c}_ring', .02, .004, (0, -.015, -.04), mat('HB_BrassR', 0xc8a050, 1, .3), dg, 10, 4, rot=(PI / 2, 0, 0))
            if (r * 12 + c) % 3 == 0:
                nm = HERBS[(r * 12 + c) // 3 % len(HERBS)]
                plane_uv(f'hd{r}_{c}_lab', .16, .06, (0, -.0115, .045), mat(f'HB_Lab{nm}', 0xffffff, 0, .8, tex=_tex(f'hb_lab_{(r * 12 + c) // 3 % len(HERBS)}.jpg', (200, 76), drawer_label(nm))), dg)
            if r == 4 and c == 5: drawers.append(dg)
    # reception counter
    ct = node('counter', rt, (-1.5, 1.4, 0))
    box('ct_body', (2.6, .55, 1.0), (0, 0, .5), wood, ct)
    box('ct_top', (2.7, .65, .05), (0, 0, 1.02), M_walnut(), ct)
    for q in range(6): box(f'packet{q}', (.18, .25, .03), (-1.0 + q * .2, .05, 1.06 + .03 * (q % 2)), mat('HB_Packet', 0xf4ecd8, 0, .8), ct, rot=(0, 0, .1 * q))
    sc = node('brass_scale', ct, (.8, 0, 1.045))
    stick('sc_post', (0, 0, 0), (0, 0, .3), .008, mat('HB_Brass', 0xc8a050, 1, .3), sc, 6)
    stick('sc_beam', (-.15, 0, .3), (.15, 0, .3), .005, mat('HB_Brass', 0xc8a050, 1, .3), sc, 6)
    for sx in (-1, 1): lathe(f'sc_pan{sx}', [(0, 0), (.07, .015), (.065, .02), (0, .005)], (sx * .15, 0, .15), mat('HB_Brass', 0xc8a050, 1, .3), sc, 16)
    lathe('herbpot', [(0, 0), (.12, 0), (.16, .12), (.14, .28), (.1, .32), (.11, .34), (0, .34)], (-.9, .1, 1.045), mat('HB_Clay', 0x6a3a20, 0, .7), ct, 20)
    sign('hb_name', ['KURO 한의원'], 2.0, .4, (2.0, Y1 - .07, 2.5), (60, 36, 20), (240, 220, 170), rt, res=(900, 180), emit=.8)
    # doctor desk
    dd = node('docdesk', rt, (2.2, 1.4, 0), (0, 0, PI))
    box('dd_top', (1.5, .75, .05), (0, 0, .75), M_walnut(), dd)
    for sx in (-1, 1): box(f'dd_leg{sx}', (.06, .7, .72), (sx * .7, 0, .36), M_walnut(), dd)
    rbox('pulse_pillow', (.2, .12, .07), (.2, .1, .8), mat('HB_Silk', 0x8a1a2a, 0, .4, coat=.3), dd, .03)
    box('dd_chart', (.21, .3, .004), (-.3, 0, .78), mat('HB_Paper', 0xf4f2ec, 0, .8), dd)
    exec_chair('doc_chair', rt, (2.2, 2.0, 0), 0, 0x6a4020, 1.1)
    # treatment beds with curtains along front-right
    curtains = []
    for k, x in enumerate((-2.2, .8)):
        bd = node(f'bed{k}', rt, (x, -1.8, 0))
        box(f'bd{k}_frame', (.8, 1.9, .5), (0, 0, .25), wood, bd)
        rbox(f'bd{k}_mat', (.75, 1.85, .12), (0, 0, .56), mat('HB_Mattress', 0xe8dcc0, 0, .8, ntex='fabric_gray_nrm.jpg', nstr=.6), bd, .04)
        rbox(f'bd{k}_pillow', (.45, .25, .1), (0, .75, .66), mat('HB_Pillow', 0xf4f0e4, 0, .8), bd, .04)
        box(f'bd{k}_towel', (.7, .5, .02), (0, -.3, .63), mat('HB_Towel', 0xc8d8c0, 0, .9), bd)
        if k == 0:
            for q in range(5): stick(f'needle{q}', (-.05 + q * .03, .1, .64), (-.05 + q * .03, .1, .7), .0015, M_chrome(), bd, 3)
        stick(f'rail{k}', (x - .7, -.6, 2.5), (x + .7, -.6, 2.5), .012, M_satin(), rt, 6)
        cn = node(f'curtain{k}', rt, (x, -.6, 0))
        for q in range(8): box(f'ct{k}_{q}', (.18, .03, 2.0), (-.63 + q * .18, .012 * (q % 2), 1.48), mat('HB_Curtain', 0xd8e4d0, 0, .9, double=True), cn, rot=(0, 0, .3 * (1 if q % 2 else -1)))
        curtains.append(cn)
    # lattice screen + lanterns
    ls = node('lattice', rt, (X0 + .5, .2, 0), (0, 0, PI / 2))
    for q in range(9): stick(f'lt_v{q}', (-1.0 + q * .25, 0, .1), (-1.0 + q * .25, 0, 2.0), .012, M_walnut(), ls, 4)
    for q in range(9): stick(f'lt_h{q}', (-1.0, 0, .1 + q * .2375), (1.0, 0, .1 + q * .2375), .012, M_walnut(), ls, 4)
    box('lt_hanji', (2.0, .005, 1.9), (0, .02, 1.05), mat('HB_Hanji', 0xf4ecd8, 0, .9, transm=.4), ls)
    plant('hb_plant', rt, (X1 - .4, -2.6, 0))
    lights = node('lights', rt)
    for x in (-2.5, 0, 2.5):
        for y in (-1.5, 1.2):
            stick(f'lan_cord{x}{y}', (x, y, H), (x, y, 2.5), .004, M_blackmatte(), rt, 4)
            box(f'lantern{x}{y}', (.3, .3, .35), (x, y, 2.32), glow('HB_Lantern', 0xffd8a0, 18), lights)
            for sx in (-1, 1):
                for sy in (-1, 1): stick(f'lan_post{x}{y}{sx}{sy}', (x + sx * .155, y + sy * .155, 2.14), (x + sx * .155, y + sy * .155, 2.5), .008, M_walnut(), rt, 4)
    box('cab_wash', (3.6, .05, .03), (-1.5, Y1 - .6, H - .2), glow('HB_Wash', 0xffd0a0, 12), lights)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    dg = drawers[0]; p = tuple(dg.location)
    clip(dg, 'drawer', 'location', [(0, p), (.4, p), (1.6, (p[0], p[1] - .3, p[2])), (D_, (p[0], p[1] - .3, p[2]))])
    dg.location = p
    cn = curtains[0]; p = tuple(cn.location)
    clip(cn, 'curtain', 'location', [(0, p), (.3, p), (2.0, (p[0] + 1.2, p[1], p[2])), (D_, (p[0] + 1.2, p[1], p[2]))])
    clip(cn, 'curtain', 'scale', [(0, (1, 1, 1)), (.3, (1, 1, 1)), (2.0, (.35, 1, 1)), (D_, (.35, 1, 1))])
    cn.location = p
    return rt

for f in (loan_office, hanbang): f.keep_origin = True
ASSETS = {'ka_set_loan_office': loan_office, 'ka_set_hanbang': hanbang}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
