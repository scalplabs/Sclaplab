"""Sets: a college band club room, and a red lighthouse on a breakwater.
ka_set_club_room: KURO 밴드 동아리방 (6 x 5 m): a drum kit, two guitar amps, electric and bass guitars on stands, a
  keyboard, a mic stand, a worn sofa, posters, egg-crate foam, a whiteboard rehearsal schedule, a snack table with cup
  noodles and string lights.  Clips: 'illuminate', 'drum' (sticks hit, cymbals wobble, kick pedal), 'amp' (speaker
  cones pulse, amp lamps glow).
ka_set_lighthouse: KURO 항 red lighthouse at the end of a breakwater: a 10 m red tower with a white lantern room,
  gallery and railing, a long concrete breakwater with railings, benches and lamp posts, piles of tetrapods on both
  sides, and an animated sea.  Clips: 'illuminate' (lantern and lamp posts on), 'beam' (twin beams rotate),
  'waves' (sea surface moves, spray on the tetrapods).
All names fictional (KURO).  run: python3 a_set_clubroom_lighthouse.py [name ...]"""
import sys, os, math, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import ImageFont
from kit import *
from kit import uv_box
from a_props_hd1 import node, stick, rbox, M_chrome, M_satin, M_blackgloss, M_blackmatte, M_walnut
from a_props_hd3 import _tex
from a_props_hd36 import plane_uv
from a_set_aptunit import wall
from a_set_platform_board import sign, glow, FK
from a_set_beach_summit import grid_mesh

PI = math.pi
OFF = (.001, .001, .001)
OFF2 = (.0012, .0012, .0012)

def poster_tex(title, sub, bg, fg):
    def fn(im, d):
        W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=bg); r = random.Random(title)
        for _ in range(8):
            x, y, s = r.randint(0, W), r.randint(0, H_), r.randint(30, 140)
            d.ellipse([x - s, y - s, x + s, y + s], outline=fg, width=6)
        d.text((W / 2, H_ * .72), title, font=ImageFont.truetype(FK, int(W * .14)), fill=fg, anchor='mm')
        d.text((W / 2, H_ * .86), sub, font=ImageFont.truetype(FK, int(W * .06)), fill=fg, anchor='mm')
    return fn

def board_tex(im, d):
    W, H_ = im.size; d.rectangle([0, 0, W, H_], fill=(246, 248, 248))
    f = ImageFont.truetype(FK, 34); fs = ImageFont.truetype(FK, 28)
    d.text((30, 20), '12월 합주 일정', font=f, fill=(30, 60, 160))
    for i, t in enumerate(('월 19:00  1팀 합주', '수 20:00  2팀 합주', '금 18:00  정기공연 리허설', '토 15:00  KURO홀 공연!!')):
        d.text((40, 90 + i * 55), t, font=fs, fill=(200, 40, 40) if '공연!!' in t else (40, 40, 50))
    d.line([(30, 330), (W - 30, 330)], fill=(60, 60, 70), width=2)
    d.text((40, 345), '앰프 끄고 퇴실하기', font=fs, fill=(40, 120, 60))

def guitar(name, parent, loc, rz, col, bass=False):
    g = node(name, parent, loc, (0, 0, rz))
    stick(f'{name}_st1', (-.15, 0, 0), (0, .05, .5), .01, M_blackmatte(), g, 4); stick(f'{name}_st2', (.15, 0, 0), (0, .05, .5), .01, M_blackmatte(), g, 4)
    body = node(f'{name}_bodyn', g, (0, 0, .3), (-.2, 0, 0))
    bm = mat(f'CR_Guitar{col:06x}', col, .2, .2, coat=1)
    sphere(f'{name}_lower', .19, (0, 0, .08), bm, body, 20, 8, scale=(1, .22, 1))
    sphere(f'{name}_upper', .15, (0, 0, .3), bm, body, 20, 8, scale=(1, .22, 1))
    box(f'{name}_pick', (.12, .02, .2), (.03, -.04, .15), mat('CR_Pickguard', 0xf0f0ea, 0, .3), body)
    nl = .75 if bass else .6
    box(f'{name}_neck', (.05, .03, nl), (0, 0, .4 + nl / 2), M_walnut(), body)
    box(f'{name}_head', (.07, .02, .16), (0, 0, .42 + nl), M_blackgloss(), body)
    for q in range(4 if bass else 6): stick(f'{name}_str{q}', ((q - 2.5) * .006, -.025, .02), ((q - 2.5) * .004, -.02, .4 + nl), .0008, M_chrome(), body, 3)
    return g

def club_room(rt):
    X0, X1, Y0, Y1, H = -3, 3, -2.5, 2.5, 2.6
    box('floor', (6, 5, .04), (0, 0, -.02), mat('CR_Floor', 0x5a5048, 0, .7, ntex='concrete_nrm.jpg', nstr=.6), rt)
    box('ceiling', (6, 5, .04), (0, 0, H + .02), mat('CR_Ceil', 0xd8d4cc, 0, .8), rt)
    wm = mat('CR_Wall', 0xc8c2b4, 0, .9, ntex='concrete_nrm.jpg', nstr=.4)
    for nm, a, b, op in (('w_back', (X0, Y1), (X1, Y1), []), ('w_left', (X0, Y0), (X0, Y1), []), ('w_right', (X1, Y0), (X1, Y1), [(1.4, 2.8, 1.1, 2.1)]), ('w_front', (X0, Y0), (X1, Y0), [(.3, 1.2, 0, 2.1)])):
        wall(nm, a, b, rt, op, z1=H, m=wm, t=.12)
    box('rug', (2.4, 1.8, .01), (-.8, 1.2, .005), mat('CR_Rug', 0x6a2a2a, 0, .95, ntex='fabric_gray_nrm.jpg', nstr=1), rt)
    foam = mat('CR_Foam', 0x2a2a34, 0, .95)
    for i in range(8):
        for j in range(3): box(f'foam{i}{j}', (.3, .05, .3), (-2.2 + i * .32, Y1 - .085, 1.2 + j * .32), foam, rt, rot=(0, (i + j) % 2 * PI / 2, 0))
    # drum kit (faces -y)
    dk = node('drums', rt, (-.8, 1.5, 0))
    shell = mat('CR_Shell', 0x2a3a8a, .4, .2, coat=1); head = mat('CR_Head', 0xf0ece4, 0, .6); brass = mat('CR_Cymbal', 0xd8b050, 1, .25)
    cyl('kick', .28, .4, (0, 0, .3), shell, dk, 28, rot=(PI / 2, 0, 0))
    cyl('kick_head', .27, .01, (0, -.205, .3), head, dk, 28, rot=(PI / 2, 0, 0))
    sign('cr_kick_logo', ['KURO BOYS'], .3, .08, (0, -.212, .3), (240, 236, 228), (40, 60, 160), dk, res=(300, 80), emit=0)
    cyl('snare', .18, .14, (.42, -.25, .62), shell, dk, 24); cyl('snare_top', .175, .005, (.42, -.25, .69), head, dk, 24)
    for q, (x, z) in enumerate(((-.18, .78), (.18, .78))): cyl(f'tom{q}', .13, .16, (x, -.05, z), shell, dk, 20, rot=(.3, 0, 0))
    cyl('floor_tom', .2, .38, (-.5, -.2, .4), shell, dk, 24)
    cyms = []
    for q, (x, y, z, r) in enumerate(((.6, -.05, 1.2, .2), (-.55, .1, 1.35, .24), (.55, -.4, .95, .17))):
        stick(f'cymstand{q}', (x, y, 0), (x, y, z), .01, M_satin(), dk, 6)
        cm = node(f'cymbal{q}', dk, (x, y, z))
        cyl(f'cym{q}', r, .006, (0, 0, 0), brass, cm, 28, r2=r * .9); cyms.append(cm)
    box('throne', (.35, .35, .08), (0, .55, .5), M_blackmatte(), dk); stick('throne_post', (0, .55, 0), (0, .55, .46), .02, M_satin(), dk, 6)
    sticks = []
    for sx in (-1, 1):
        sn = node(f'stick{sx}', dk, (sx * .15 + .25, .2, .85))
        stick(f'drumstick{sx}', (0, 0, 0), (.08, -.35, -.12), .008, mat('CR_Stick', 0xe0c890, 0, .5), sn, 6); sticks.append(sn)
    pedal = node('pedal', dk, (0, -.3, .05)); box('pedal_beater', (.03, .03, .2), (0, 0, .1), M_satin(), pedal)
    # amps
    amps = []
    for q, (x, col) in enumerate(((1.4, 0x1a1a1c), (2.3, 0x2a2a2c))):
        am = node(f'amp{q}', rt, (x, 1.8, 0), (0, 0, -.3 * (q - .5)))
        rbox(f'amp{q}_box', (.7, .35, .65), (0, 0, .33), mat(f'CR_Amp{q}', col, 0, .7), am, .03)
        box(f'amp{q}_grille', (.62, .01, .42), (0, -.178, .26), mat('CR_Grille', 0x3a3a38, 0, .9), am)
        cone = node(f'amp{q}_cone', am, (0, -.185, .26)); cyl(f'amp{q}_spk', .17, .01, (0, 0, 0), mat('CR_Cone', 0x1a1a1a, 0, .6), cone, 20, rot=(PI / 2, 0, 0))
        box(f'amp{q}_panel', (.62, .01, .1), (0, -.178, .58), mat('CR_Panel', 0xc8a040, .8, .3), am)
        lamp = node(f'amp{q}_lamp', am, (.25, -.19, .58)); sphere(f'amp{q}_led', .012, (0, 0, 0), glow('CR_AmpLED', 0xff3020, 8), lamp, 8, 6)
        amps.append((cone, lamp))
        stick(f'cable{q}', (x, 1.6, .05), (x - .4, .6, .02), .008, M_blackmatte(), rt, 4)
    guitar('guitar_red', rt, (1.0, .8, 0), -.4, 0xc81e24)
    guitar('guitar_sun', rt, (2.5, .6, 0), .3, 0xd88a30)
    guitar('bass_black', rt, (-2.6, .2, 0), PI / 2 - .4, 0x1a1a1c, bass=True)
    # keyboard on stand
    kb = node('keyboard', rt, (-2.3, 1.6, 0), (0, 0, -.4))
    for sx in (-1, 1): stick(f'kb_x{sx}', (-.35 * sx, -.2, 0), (.35 * sx, .2, .8), .015, M_blackmatte(), kb, 4)
    rbox('kb_body', (1.1, .3, .1), (0, 0, .85), M_blackgloss(), kb, .02)
    box('kb_keys', (1.0, .14, .02), (0, -.07, .9), mat('CR_Keys', 0xf4f4f2, 0, .3), kb)
    stick('mic_stand', (.4, .2, 0), (.4, .2, 1.5), .012, M_satin(), rt, 6)
    for a in range(3): stick(f'mic_leg{a}', (.4, .2, .1), (.4 + .25 * math.cos(a * 2.1), .2 + .25 * math.sin(a * 2.1), 0), .01, M_satin(), rt, 4)
    cyl('mic_head', .025, .12, (.4, .17, 1.55), mat('CR_Mic', 0x3a3a3a, .7, .3), rt, 12, rot=(.4, 0, 0))
    # sofa, snack table
    sm = mat('CR_Sofa', 0x6a5a3a, 0, .9, ntex='fabric_gray_nrm.jpg', nstr=1)
    sofa = node('sofa', rt, (X0 + .5, -1.2, 0), (0, 0, -PI / 2))
    rbox('sofa_seat', (1.9, .8, .4), (0, 0, .25), sm, sofa, .08); rbox('sofa_back', (1.9, .2, .5), (0, .32, .6), sm, sofa, .08)
    for sx in (-1, 1): rbox(f'sofa_arm{sx}', (.2, .8, .5), (sx * .85, 0, .35), sm, sofa, .08)
    rbox('sofa_blanket', (.8, .7, .06), (.4, -.05, .48), mat('CR_Blanket', 0x3a6a8a, 0, .95), sofa, .03)
    box('snack_table', (.8, .5, .45), (-1.6, -1.3, .225), mat('CR_Table', 0x8a6a48, 0, .6), rt)
    for q in range(3): cyl(f'cupnoodle{q}', .05, .1, (-1.85 + q * .22, -1.3, .5), mat(f'CR_Cup{q}', (0xd83a2a, 0xf0c040, 0xf4f4f0)[q], 0, .5), rt, 14, r2=.04)
    for q in range(4): cyl(f'can{q}', .033, .12, (-1.5 + q * .09, -1.15, .51), mat(f'CR_Can{q % 2}', (0x2a8ad8, 0xd8d8d8)[q % 2], .8, .3), rt, 12)
    # posters, whiteboard
    for q, (y, t, s_, bg, fg) in enumerate(((-.8, 'KURO BOYS', '정기공연 2026', (20, 20, 30), (255, 200, 60)), (.6, '봄 버스킹', 'KURO 대학교 광장', (230, 90, 120), (255, 255, 255)))):
        plane_uv(f'poster{q}', .6, .85, (X0 + .07, y, 1.55), mat(f'CR_Poster{q}', 0xffffff, 0, .6, tex=_tex(f'cr_poster{q}.jpg', (420, 600), poster_tex(t, s_, bg, fg))), rt, rot=(0, 0, PI / 2))
    plane_uv('whiteboard', 1.4, .9, (1.2, Y0 + .07, 1.5), mat('CR_Board', 0xffffff, 0, .3, tex=_tex('cr_board.jpg', (700, 450), board_tex)), rt, rot=(0, 0, PI))
    sign('cr_door', ['KURO 대학교 밴드 동아리'], .8, .15, (-2.25, Y0 - .07, 2.25), (40, 40, 50), (255, 255, 255), rt, res=(600, 110), emit=0)
    lights = node('lights', rt)
    box('tube_light', (1.4, .15, .04), (0, 0, H - .03), glow('CR_Tube', 0xfff6e8, 9), lights)
    for k in range(14):
        x = X0 + .3 + k * .4; z = H - .15 - .12 * math.sin(k / 13 * PI)
        sphere(f'sbulb{k}', .025, (x, Y1 - .2, z), glow('CR_Bulb', 0xffc060, 12), lights, 8, 6)
    lights.scale = OFF
    D_ = 4.0
    clip(lights, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    for k, sn in enumerate(sticks):
        clip(sn, 'drum', 'rotation_euler', [(t, (-.5 * abs(math.sin(t * PI * 2 + k * PI / 2)), 0, 0)) for t in [i / 16 for i in range(65)]])
    for k, cm in enumerate(cyms):
        clip(cm, 'drum', 'rotation_euler', [(t, (.08 * math.sin(t * 9 + k) * math.exp(-((t * 2 + k) % 2)), .06 * math.cos(t * 8 + k), 0)) for t in [i / 16 for i in range(65)]])
    clip(pedal, 'drum', 'rotation_euler', [(t, (-.6 * max(0, math.sin(t * PI * 2)), 0, 0)) for t in [i / 16 for i in range(65)]])
    for k, (cone, lamp) in enumerate(amps):
        clip(cone, 'amp', 'location', [(t, (0, -.185 - .012 * abs(math.sin(t * 14 + k)), .26)) for t in [i / 24 for i in range(97)]])
        clip(lamp, 'amp', 'scale', [(t, tuple([.8 + .6 * abs(math.sin(t * 5 + k))] * 3)) for t in [i / 8 for i in range(33)]])
    return rt

def tetrapod(name, parent, loc, rot, m, s=1.0):
    g = node(name, parent, loc, rot)
    dirs = [(0, 0, 1), (.943, 0, -.333), (-.471, .816, -.333), (-.471, -.816, -.333)]
    for k, (dx, dy, dz) in enumerate(dirs):
        stick(f'{name}_leg{k}', (0, 0, 0), (dx * .9 * s, dy * .9 * s, dz * .9 * s), .28 * s, m, g, 10)
        sphere(f'{name}_tip{k}', .2 * s, (dx * .9 * s, dy * .9 * s, dz * .9 * s), m, g, 10, 6)
    sphere(f'{name}_core', .38 * s, (0, 0, 0), m, g, 12, 8)
    return g

def lighthouse(rt):
    sea_m = mat('LH_Sea', 0x123a50, 0, .22, coat=.3, ntex='concrete_nrm.jpg', nstr=1.6)
    seas = []
    for v in range(2):
        sx = np.linspace(-150, 150, 101); sy = np.linspace(-150, 150, 101)
        SZ = np.zeros((len(sy), len(sx)))
        for j, y in enumerate(sy): SZ[j] = .25 * np.sin(sx * .3 + y * .2 + v * PI) + .12 * np.sin(sx * .8 - y * .5 + v * 1.7)
        o = grid_mesh(f'sea{v}', sx, sy, SZ, sea_m, rt)
        if v: o.scale = OFF
        seas.append(o)
    conc = mat('LH_Concrete', 0xffffff, 0, .85, tex='concrete_col.jpg', ntex='concrete_nrm.jpg', nstr=.8)
    bw = node('breakwater', rt)
    box('bw_body', (5, 60, 4.0), (0, -28, 0), conc, bw); uv_box(bw.children[-1], 3.0)
    box('bw_parapet', (.6, 60, 1.0), (2.2, -28, 2.5), conc, bw); uv_box(bw.children[-1], 3.0)
    box('bw_end', (9, 9, 4.0), (0, 4, 0), conc, bw); uv_box(bw.children[-1], 3.0)
    rail = mat('LH_Rail', 0xf0f0ee, .4, .4)
    for k in range(30):
        y = -56 + k * 2
        stick(f'post{k}', (-2.4, y, 2.0), (-2.4, y, 3.0), .03, rail, bw, 6)
    for z in (2.5, 2.95): stick(f'rail{z}', (-2.4, -56, z), (-2.4, 2, z), .025, rail, bw, 6)
    tm = mat('LH_Tetra', 0x9a968e, 0, .9, ntex='concrete_nrm.jpg', nstr=1)
    rr = random.Random(31)
    for k in range(46):
        side = -1 if k % 2 else 1; y = -54 + (k // 2) * 2.4 + rr.uniform(-.5, .5)
        x = side * (3.6 + rr.uniform(0, 1.8))
        tetrapod(f'tetra{k}', bw, (x, y, rr.uniform(-.6, .6)), (rr.uniform(0, 3), rr.uniform(0, 3), rr.uniform(0, 3)), tm, rr.uniform(.9, 1.2))
    for k in range(10):
        a = k / 10 * 2 * PI; tetrapod(f'tetra_end{k}', bw, (6.0 * math.cos(a), 4 + 6.0 * math.sin(a), rr.uniform(-.6, .4)), (rr.uniform(0, 3), rr.uniform(0, 3), 0), tm, 1.1) if math.sin(a) > -.5 else None
    for q, y in enumerate((-40, -25, -10)):
        bn = node(f'bench{q}', bw, (-1.6, y, 2.0), (0, 0, -PI / 2))
        box(f'bn{q}_seat', (1.6, .4, .05), (0, 0, .45), M_walnut(), bn); box(f'bn{q}_back', (1.6, .05, .4), (0, .2, .7), M_walnut(), bn)
        for sx in (-1, 1): box(f'bn{q}_leg{sx}', (.05, .4, .45), (sx * .7, 0, .225), M_satin(), bn)
    lamps = node('lamps', rt)
    for q, y in enumerate((-50, -35, -20, -5)):
        stick(f'lp_pole{q}', (1.6, y, 2.0), (1.6, y, 6.0), .06, mat('LH_Pole', 0x3a4a5a, .5, .4), bw, 8)
        sphere(f'lp_lamp{q}', .2, (1.6, y, 6.1), glow('LH_Lamp', 0xffe0b0, 14), lamps, 12, 8)
    lamps.scale = OFF
    # the red lighthouse
    lh = node('tower', rt, (0, 4, 2.0))
    red = mat('LH_Red', 0xc81e24, 0, .35, coat=.4); white = mat('LH_White', 0xf4f4f0, 0, .4)
    lathe('lh_base', [(0, 0), (2.2, 0), (2.2, .8), (0, .8)], (0, 0, 0), conc, lh, n=32)
    lathe('lh_shaft', [(0, 0), (1.5, 0), (1.15, 9.0), (0, 9.0)], (0, 0, .8), red, lh, n=40)
    for q in range(3): box(f'lh_window{q}', (.25, .06, .5), (0, -1.45 + q * .12 * 0 + .02 * q * 8, 2.5 + q * 2.5), M_blackgloss(), lh)
    box('lh_door', (.9, .08, 1.8), (0, -1.48, 1.7), mat('LH_Door', 0xf4f4f0, .2, .4), lh)
    cyl('lh_gallery', 1.75, .15, (0, 0, 9.9), white, lh, 40)
    for k in range(20):
        a = k / 20 * 2 * PI; stick(f'lh_gpost{k}', (1.68 * math.cos(a), 1.68 * math.sin(a), 9.95), (1.68 * math.cos(a), 1.68 * math.sin(a), 10.9), .02, white, lh, 4)
    torus('lh_grail', 1.68, .025, (0, 0, 10.9), white, lh, 40, 6)
    cyl('lh_lantern_base', .95, .6, (0, 0, 10.3), white, lh, 32)
    cyl('lh_lantern_glass', .85, 1.3, (0, 0, 11.25), mat('LH_LGlass', 0xf0f8ff, 0, .02, transm=.9, alpha=.3, double=True), lh, 32)
    for k in range(8):
        a = k / 8 * 2 * PI; stick(f'lh_mullion{k}', (.86 * math.cos(a), .86 * math.sin(a), 10.6), (.86 * math.cos(a), .86 * math.sin(a), 11.9), .02, white, lh, 4)
    lathe('lh_dome', [(0, 0), (1.0, 0), (.9, .25), (.5, .6), (.1, .8), (0, .82)], (0, 0, 11.9), red, lh, n=32)
    stick('lh_vent', (0, 0, 12.7), (0, 0, 13.2), .05, white, lh, 8); sphere('lh_vent_ball', .1, (0, 0, 13.25), white, lh, 10, 6)
    lit = node('lantern_lit', lh, (0, 0, 11.2)); sphere('lh_light', .35, (0, 0, 0), glow('LH_Light', 0xfff2c0, 40), lit, 16, 10)
    lit.scale = OFF
    beam = node('beam', lh, (0, 0, 11.2))
    for sx in (-1, 1): cyl(f'lh_beam{sx}', .25, 30, (sx * 15.3, 0, 0), mat('LH_Beam', 0xfff6d0, 0, .3, emit=0xfff6d0, emit_s=.7, alpha=.3, double=True), beam, 20, r2=1.4 if sx > 0 else .25, rot=(0, PI / 2 * sx, 0))
    beam.scale = OFF
    sign('lh_name', ['KURO 항 방파제 등대'], 3, .5, (1.88, -12, 2.6), (240, 240, 236), (30, 50, 90), bw, rot=(0, 0, -PI / 2), res=(900, 150), emit=0)
    spray = node('spray', rt); puffs = []
    for q in range(6):
        p = sphere(f'spray{q}', .6, (4.5 * (-1) ** q, -48 + q * 9, .6), mat('LH_Spray', 0xffffff, 0, .9, alpha=.12), spray, 12, 8)
        puffs.append(p)
    spray.scale = OFF
    D_ = 4.0
    clip(lamps, 'illuminate', 'scale', [(0, OFF), (.3, OFF), (.35, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(lit, 'illuminate', 'scale', [(0, OFF), (.6, OFF), (.65, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(beam, 'beam', 'scale', [(0, OFF), (.05, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(beam, 'beam', 'rotation_euler', [(0, (0, 0, 0)), (D_, (0, 0, 2 * PI))], linear=True)
    clip(lit, 'beam', 'scale', [(0, OFF), (.05, (1, 1, 1)), (D_, (1, 1, 1))])
    clip(seas[0], 'waves', 'scale', [(t, (1, 1, 1) if int(t * 3) % 2 == 0 else OFF) for t in [i / 6 for i in range(24)]] + [(D_, (1, 1, 1))])
    clip(seas[1], 'waves', 'scale', [(0, OFF)] + [(t, OFF if int(t * 3) % 2 == 0 else (1, 1, 1)) for t in [i / 6 for i in range(1, 24)]] + [(D_, OFF2)])
    clip(spray, 'waves', 'scale', [(0, OFF), (.05, (1, 1, 1)), (D_, (1, 1, 1))])
    for q, p in enumerate(puffs):
        l0 = tuple(p.location); ph = q * .6
        clip(p, 'waves', 'scale', [(t, tuple([.2 + 1.4 * (((t + ph) % 2) / 2)] * 3)) for t in [i / 8 for i in range(33)]])
        clip(p, 'waves', 'location', [(t, (l0[0], l0[1], l0[2] + 2.5 * (((t + ph) % 2) / 2))) for t in [i / 8 for i in range(33)]])
    return rt

for f in (club_room, lighthouse): f.keep_origin = True
ASSETS = {'ka_set_club_room': club_room, 'ka_set_lighthouse': lighthouse}

if __name__ == '__main__':
    import traceback
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    for n in (args or ASSETS):
        try: build(n, ASSETS[n])
        except Exception: traceback.print_exc()
